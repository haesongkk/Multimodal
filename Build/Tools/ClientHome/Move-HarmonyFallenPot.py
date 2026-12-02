"""UE editor: move the fallen plant grouping slightly toward the back wall."""
import unreal as u,json
from pathlib import Path
out=Path('D:/Multimodal/Outputs/ClientHomeHarmony')
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='LV_ClientHome_Harmony'
names=['SM_FlowerPot_02_119','SM_FlowersPlant_02_155','StaticMeshActor_0','StaticMeshActor_1','StaticMeshActor_2','StaticMeshActor_3']
actors={a.get_name():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
baseline={a['name']:a['loc'] for a in json.loads((out/'fallen_pot_inspect.json').read_text())}
rows=[]
for name in names:
 a=actors[name];loc=a.get_actor_location()
 assert abs(loc.y-baseline[name][1])<.1,'Already moved: '+name
 rows.append({'name':name,'before':[loc.x,loc.y,loc.z],'after':[loc.x,loc.y+50,loc.z]})
with u.ScopedEditorTransaction('Reveal fallen plant behind lounge chair'):
 for row in rows:
  a=actors[row['name']];a.modify();assert a.set_actor_location(u.Vector(*row['after']),False,True)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
(out/'fallen_pot_changes.json').write_text(json.dumps({'delta':[0,50,0],'actors':rows},indent=2))
