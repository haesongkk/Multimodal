import json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
r=json.loads((Path(u.Paths.project_dir())/'SourceAssets/Data/DetectiveOffice/PlayerStart.json').read_text(encoding='utf-8'))
s=u.get_editor_subsystem(u.EditorActorSubsystem)
a=next(a for a in s.get_all_level_actors() if isinstance(a,u.PlayerStart))
a.set_actor_location(u.Vector(*r['location']),False,False)
a.set_actor_rotation(u.Rotator(pitch=r['rotation'][0],yaw=r['rotation'][1],roll=r['rotation'][2]),False)
cam=next(a for a in s.get_all_level_actors() if a.get_actor_label()=='DetectiveOfficeFixedCamera')
bp=u.load_asset('/Game/Multimodal/02_Blueprints/Framework/DetectiveOffice/BP_DetectiveOfficeController')
u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([bp])
g=B.get_graph(bp,'EventGraph')
mode=next(n for n in B.find_nodes(g) if 'SetInputMode' in str(B.get_node_infos([n])))
ids=B.find_node_types(g,'SetControlRotation')
for old in B.find_nodes(g):
 if 'SetControlRotation' in str(B.get_node_infos([old])):B.delete_node(old)
n=B.create_node(g,next(x for x in ids if x.endswith('|SetControlRotation')),u.IntPoint(600,0))
assert n
assert mode.find_output_pin('then').try_create_connection(n.find_input_pin('execute'))
mk=B.create_node(g,next(x for x in B.find_node_types(g,'MakeRotator') if x.endswith('|MakeRotator')),u.IntPoint(300,300))
assert mk.find_input_pin('Yaw').set_pin_value(str(cam.get_actor_rotation().yaw))
assert mk.find_output_pin('ReturnValue').try_create_connection(n.find_input_pin('NewRotation'))
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp,False)
u.get_editor_subsystem(u.AssetEditorSubsystem).close_all_editors_for_asset(bp)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,False)
(out/'requested_start_saved.txt').write_text(str(a.get_actor_transform()))
