"""PIE: inspect five real clue popups and the resulting deduction text."""
import unreal as u,time,json
from pathlib import Path
out=Path('D:/Multimodal/Outputs/ClientHomeHarmony')
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p=u.GameplayStatics.get_player_pawn(w,0);h=u.GameplayStatics.get_player_controller(w,0).get_hud()
if h.get_editor_property('Popup'):h.call_method('Confirm')
points=[(-1130,220,5,'Snack'),(-240,350,2,'Fur'),(530,500,6,'Paws'),(1090,490,1,'Pot'),(1280,240,3,'Window')]
s={'i':0,'stage':'arrive','start':time.monotonic(),'rows':[]}
p.set_actor_location(u.Vector(points[0][0],points[0][1],115),False,True)
def finish(error=None):
 if error:s['error']=error
 s['passed']=not error and len(s['rows'])==5 and h.get_editor_property('Count')==5
 (out/'clue_dialogue_runtime.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(handle)
def tick(dt):
 elapsed=time.monotonic()-s['start']
 if s['stage']=='arrive' and elapsed>=3:
  x,y,expected,name=points[s['i']]
  near=h.get_editor_property('Nearby')
  if near!=expected:finish('Wrong nearby clue: '+str((name,near,str(p.get_actor_location()))));return
  h.call_method('Interact')
  s['rows'].append({'id':expected,'name':name,'title':str(h.get_editor_property('Title')),'message':str(h.get_editor_property('Message'))})
  u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename='+(out/('Dialogue_'+name+'.png')).as_posix())
  s['stage']='confirm';s['start']=time.monotonic()
 elif s['stage']=='confirm' and elapsed>=1:
  h.call_method('Confirm');s['i']+=1
  if s['i']==len(points):s['stage']='deduction'
  else:
   x,y,_,_=points[s['i']];p.set_actor_location(u.Vector(x,y,115),False,True);s['stage']='arrive'
  s['start']=time.monotonic()
 elif s['stage']=='deduction' and elapsed>=1:
  s['deduction']={'title':str(h.get_editor_property('Title')),'message':str(h.get_editor_property('Message')),'count':h.get_editor_property('Count')}
  u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename='+(out/'Dialogue_Deduction.png').as_posix())
  finish()
handle=u.register_slate_post_tick_callback(tick)
