"""Inspect the imported map without changing project defaults."""
import unreal as u,json
from pathlib import Path
out=Path('D:/Multimodal/Outputs/DetectiveOfficeImport')
level='/Game/ExternalAssets/DetectiveOffice/Maps/Team_eun_DetectiveOffice'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(level)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
rows=[]
for a in actors:
 cls=a.get_class().get_name()
 if any(s in cls for s in ['Camera','PlayerStart','LevelSequence','Light','PostProcess','WorldSettings']):
  rows.append({'name':a.get_actor_label(),'class':cls,'location':str(a.get_actor_location()),'rotation':str(a.get_actor_rotation())})
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
(out/'map_inspection.json').write_text(json.dumps({'level':level,'actors':len(actors),'special_actors':rows,'game_mode':str(world.get_world_settings().get_editor_property('default_game_mode'))},indent=2))
