"""PIE: actually walk both ways between the left wall and shifted chair."""
import unreal as u,time,json
from pathlib import Path
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p=u.GameplayStatics.get_player_pawn(w,0)
h=u.GameplayStatics.get_player_controller(w,0).get_hud()
if h.get_editor_property('Popup'):h.call_method('Confirm')
p.character_movement.stop_movement_immediately()
p.set_actor_location(u.Vector(1270,350,115),False,True)
perf=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=perf.get_editor_property('bThrottleCPUWhenNotForeground')
perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
s={'start':time.monotonic(),'phase':'out','samples':[],'shot':False}
def tick(dt):
 loc=p.get_actor_location();elapsed=time.monotonic()-s['start']
 s['samples'].append({'phase':s['phase'],'x':loc.x,'y':loc.y,'z':loc.z})
 if s['phase']=='out' and loc.y<30:
  p.character_movement.stop_movement_immediately();s['phase']='back'
 elif s['phase']=='back' and loc.y>340:
  s['phase']='done'
 if s['phase']=='done' or elapsed>6:
  p.character_movement.stop_movement_immediately()
  perf.set_editor_property('bThrottleCPUWhenNotForeground',old)
  u.unregister_slate_post_tick_callback(handle)
  s['passed']=s['phase']=='done'
  Path('D:/Multimodal/Outputs/ClientHomeHarmony/lounge_passage_runtime.json').write_text(json.dumps(s,indent=2))
  return
 if not s['shot'] and loc.y<190:
  u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename=D:/Multimodal/Outputs/ClientHomeHarmony/Lounge_Passage.png');s['shot']=True
 p.add_movement_input(u.Vector(0,-1 if s['phase']=='out' else 1,0),1.,False)
handle=u.register_slate_post_tick_callback(tick)
