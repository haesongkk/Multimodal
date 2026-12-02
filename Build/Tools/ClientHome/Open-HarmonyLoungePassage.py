"""UE editor: shift the lounge grouping 60 cm inward, keeping its arrangement."""
import unreal as u,json
from pathlib import Path
root=Path('D:/Multimodal/Outputs/ClientHomeHarmony')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='LV_ClientHome_Harmony',world.get_name()
names=['Assets_Proxy_LR_Chair_Proxy_109','Assets_Proxy_LR_Chair_Proxy2',
 'SM_SmallTable_01_96','SM_Carpet_01_12','Wood_Bowl_A10',
 'SM_Food_SM_Apple_7','SM_Food_SM_Apple_9','SM_Food_SM_Apple_10',
 'SM_Food_SM_Apple_11','SM_Food_SM_Apple_12','SM_Food_SM_Apple_13',
 'SM_FlowerPot_12','SM_FlowersPlant_16','SM_FlowerPot_16',
 'SM_FlowerPot_18','SM_FlowersPlant_22','SM_FlowersPlant_24']
actors={a.get_name():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
baseline={a['name']:a for a in json.loads((root/'lounge_inspect.json').read_text())}
changes=[]
for name in names:
 a=actors[name];loc=a.get_actor_location();original=baseline[name]['comps'][0]['loc']
 assert abs(loc.x-original[0])<.1,'Already moved: '+name
 changes.append({'name':name,'before':[loc.x,loc.y,loc.z],'after':[loc.x-60,loc.y,loc.z]})
with u.ScopedEditorTransaction('Open passage beside lounge chairs'):
 for row in changes:
  a=actors[row['name']];a.modify();assert a.set_actor_location(u.Vector(*row['after']),False,True)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
(root/'lounge_passage_changes.json').write_text(json.dumps({'delta':[-60,0,0],'actors':changes},indent=2))
