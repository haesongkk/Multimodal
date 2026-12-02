"""Close entry-door cutaway gaps and keep the right camera edge inside the room."""
import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
output_dir = Path(u.Paths.project_dir()).resolve() / 'Outputs/ClientHomeDoorFix'
output_dir.mkdir(parents=True, exist_ok=True)
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='LV_ClientHome_Harmony'
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
actors={a.get_actor_label():a for a in sub.get_all_level_actors()}
cube=u.load_asset('/Engine/BasicShapes/Cube')
base='/Game/Multimodal/03_Graphics/Materials/Buildings/ClientHome/Harmony/'
def block(label,loc,size,material):
 a=actors.get(label) or sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*loc))
 a.set_actor_label(label);a.set_actor_location(u.Vector(*loc),False,True);a.set_actor_scale3d(u.Vector(*(v/100 for v in size)))
 c=a.get_component_by_class(u.StaticMeshComponent);c.set_static_mesh(cube);c.set_material(0,u.load_asset(base+material));a.set_actor_enable_collision(False)
 return a
# Match the existing end wall plane, cover the full door opening above its frame.
block('CH_Entry_DoorHeader',(-1743,152,385),(12,170,194),'MI_CH_Harmony_Kitchen_Wall')
block('CH_Entry_DoorFrameBacking',(-1750,152,152),(8,170,264),'MI_CH_Harmony_Door')
block('CH_Entry_DoorThreshold',(-1742,152,20),(30,170,6),'MI_CH_Harmony_Wood_Floor')
bp=u.load_asset('/Game/Multimodal/02_Blueprints/Characters/Player/ClientHome/BP_CH_Player_Harmony')
changed=[]
for n in B.find_nodes(B.get_graph(bp,'EventGraph')):
 if n.get_name() in ['K2Node_CallFunction_'+str(i) for i in [877,882,898,903]]:
  pin=n.find_input_pin('Value');changed.append({'node':n.get_name(),'before':pin.get_pin_value(),'after':-1390})
  assert pin.set_pin_value('-1390.0')
assert len(changed)==4
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp,False)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
(output_dir / 'applied.json').write_text(json.dumps({'camera':changed,'blocks':['CH_Entry_DoorHeader','CH_Entry_DoorFrameBacking','CH_Entry_DoorThreshold']},indent=2), encoding='utf-8')
