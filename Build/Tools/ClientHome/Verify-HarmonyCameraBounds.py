"""PIE camera bound regression with screenshots before changing test positions."""
import unreal as u,time,json
from pathlib import Path
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p=u.GameplayStatics.get_player_pawn(w,0);c=p.get_component_by_class(u.CameraComponent)
assert 'BP_CH_Player_Harmony' in p.get_class().get_name()
h=u.GameplayStatics.get_player_controller(w,0).get_hud()
if h.get_editor_property('Popup'):h.call_method('Confirm')
perf=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=perf.get_editor_property('bThrottleCPUWhenNotForeground')
perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
positions=[(1300,-14,'LeftFront'),(1300,450,'LeftBack'),(-1800,-14,'RightFront'),(-1800,450,'RightBack')]
s={'index':0,'start':time.monotonic(),'captured':False,'samples':[]}
p.set_actor_location(u.Vector(1300,-14,112),False,True)
def tick(dt):
 elapsed=time.monotonic()-s['start']
 if elapsed<3:return
 if not s['captured']:
  x,y,label=positions[s['index']];px=p.get_actor_location().x;cx=c.get_world_location().x
  s['samples'].append({'position':label,'player_x':px,'camera_x':cx,'camera_y':c.get_world_location().y,'camera_z':c.get_world_location().z,'fov':c.field_of_view,'rotation':str(c.get_world_rotation()),'passed':abs(cx-min(max(px,-1450),1030))<1})
  u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename=D:/Multimodal/Outputs/ClientHomeHarmony/Camera_'+label+'.png')
  s['captured']=True
 if elapsed<3.5:return
 s['index']+=1
 if s['index']==len(positions):
  perf.set_editor_property('bThrottleCPUWhenNotForeground',old)
  u.unregister_slate_post_tick_callback(handle)
  p.set_actor_location(u.Vector(-1200,110,112),False,True)
  Path('D:/Multimodal/Outputs/ClientHomeHarmony/camera_bounds_runtime.json').write_text(json.dumps(s,indent=2))
  return
 x,y,label=positions[s['index']]
 p.set_actor_location(u.Vector(x,y,112),False,True)
 s['start']=time.monotonic();s['captured']=False
handle=u.register_slate_post_tick_callback(tick)
