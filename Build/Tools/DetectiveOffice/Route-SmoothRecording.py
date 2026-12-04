"""Drive a PIE recording route, pausing for real E-key widget interactions."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path('D:/Multimodal/Outputs/DetectiveOfficeRecording')
w=u.EditorLevelLibrary.get_pie_worlds(False)[0];p=u.GameplayStatics.get_player_pawn(w,0)
pc=u.GameplayStatics.get_player_controller(w,0)
p.set_actor_location(u.Vector(1116.022817,542.654102,115.301524),False,False)
p.set_actor_rotation(u.Rotator(pitch=0,yaw=39.221561,roll=0),False)
p.character_movement.set_editor_property('max_walk_speed',145.0)
u.SystemLibrary.execute_console_command(w,'Slate.bAllowNotifications 0')
u.SystemLibrary.execute_console_command(w,'t.MaxFPS 60')
route=[('hold',2,None),('move',(1170,590),None),('open','WBP_Video_C',(1244,467)),('close','WBP_Video_C',None),('move',(1070,560),None),('move',(1070,390),None),('open','WBP_BigData_C',(992,365)),('close','WBP_BigData_C',None),('move',(1090,280),None),('move',(1280,280),None),('move',(1310,180),None),('move',(1310,80),None),('hold',3,(1225,-52))]
s={'phase':0,'start':time.time(),'phase_start':time.time(),'events':[],'ticks':[]}
u.AudioMixerLibrary.start_recording_output(w,120.0)
def visible(name):
 return any(x.get_class().get_name()==name and x.is_in_viewport() for x in u.ObjectIterator(u.UserWidget))
def tick(dt):
 try:
  now=time.time();phase=route[s['phase']];loc=p.get_actor_location();done=False;s['ticks'].append(dt)
  if now-s['start']>150:raise RuntimeError('Recording timed out')
  if phase[0]=='move':
   v=u.Vector(*phase[1],loc.z)-loc;dist=v.length()
   if dist<18:done=True
   else:p.add_movement_input(v/dist,1,False)
   if now-s['phase_start']>12:raise RuntimeError('Blocked '+str(loc))
  elif phase[0]=='hold':done=now-s['phase_start']>=phase[1]
  else:done=visible(phase[1])==(phase[0]=='open')
  if phase[2] is not None and phase[0]!='move':p.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc,u.Vector(*phase[2],loc.z)),False)
  if done:
   s['events'].append({'phase':s['phase'],'action':phase[0],'time':now-s['start'],'location':[loc.x,loc.y,loc.z]});s['phase']+=1;s['phase_start']=now
   if s['phase']==len(route):
    u.unregister_slate_post_tick_callback(h);u.AudioMixerLibrary.stop_recording_output(w,u.AudioRecordingExportType.WAV_FILE,'SmoothAudio',str(out));s['duration']=now-s['start'];(out/'smooth_route.json').write_text(json.dumps(s));(out/'smooth_status.txt').write_text('complete');p.character_movement.set_editor_property('max_walk_speed',270);return
  (out/'smooth_status.txt').write_text(str(s['phase'])+' '+str(route[s['phase']][:2]))
 except Exception:
  u.unregister_slate_post_tick_callback(h);(out/'smooth_status.txt').write_text(traceback.format_exc());u.AudioMixerLibrary.stop_recording_output(w,u.AudioRecordingExportType.WAV_FILE,'SmoothAudio',str(out))
h=u.register_slate_post_tick_callback(tick)
(out/'smooth_status.txt').write_text('started')
(out/'smooth_start.txt').write_text(str(s['start']))
