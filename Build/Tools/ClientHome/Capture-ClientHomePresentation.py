"""Drive the existing PIE pawn and HUD for a reproducible, collision-aware take.

No level or asset is saved. Set CH_TAKE='rehearsal' in the bridge for a quick run.
"""
import unreal as u,time,json,math,traceback
from pathlib import Path
root=Path(u.Paths.project_dir())
out=root/'Outputs/ClientHomePresentation'
out.mkdir(parents=True,exist_ok=True)
take=globals().get('CH_TAKE','recording')
rehearsal=take=='rehearsal'
external=take=='external'
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p=u.GameplayStatics.get_player_pawn(w,0)
h=u.GameplayStatics.get_player_controller(w,0).get_hud()
perf=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
u.SystemLibrary.execute_console_command(w,'t.MaxFPS 60')
actions=[]
def hold(seconds,label):actions.append(('hold',1 if rehearsal else seconds,label))
def move(x,y):actions.append(('move',x,y))
def clue(key,expected,seconds):actions.extend([('interact',key,expected)]);hold(seconds,key);actions.append(('confirm',))
hold(8,'01_Introduction');actions.append(('confirm',))
move(-1130,130);hold(2,'02_SnackFocus')
clue('03_Snack',5,9)
clue('04_SnackRepeat',5,4)
move(-1130,80);move(-240,80);move(-240,290);hold(2,'05_FurFocus');clue('06_Fur',2,9)
move(-240,80);move(530,80);move(530,425);hold(2,'07_PawsFocus');clue('08_Paws',6,9)
move(530,80);move(1270,80);move(1270,350);move(1240,365);hold(2,'09_PotFocus');clue('10_Pot',1,9)
move(1270,350);move(1280,240);hold(2,'11_WindowFocus');clue('12_Window',3,9)
hold(12,'13_Deduction');actions.append(('confirm',))
move(1270,0);move(-1530,0);move(-1590,140);hold(3,'14_ReturnDoor')
actions.append(('interact','15_Exit',4));hold(3,'16_DoorOpen');move(-1660,140);hold(8,'17_Complete')
frames=out/'Frames'
if not rehearsal and not external:frames.mkdir(exist_ok=True)
s={'take':take,'i':0,'start':time.monotonic(),'wall_start':time.time(),'phase_start':time.monotonic(),'events':[],'samples':[],'last_sample':0,'shot':False,'frames':[],'last_frame':-1}
def finish(error=None):
 p.character_movement.stop_movement_immediately()
 perf.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
 u.SystemLibrary.execute_console_command(w,'t.MaxFPS 0')
 u.unregister_slate_post_tick_callback(handle)
 s['error']=error;s['duration']=time.monotonic()-s['start'];s['count']=h.get_editor_property('Count')
 (out/(take+'_result.json')).write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
def advance():
 s['i']+=1;s['phase_start']=time.monotonic();s['shot']=False
 (out/(take+'_progress.json')).write_text(json.dumps({'i':s['i'],'total':len(actions),'t':time.monotonic()-s['start'],'xyz':str(p.get_actor_location())}),encoding='utf-8')
def tick(dt):
 try:
  t=time.monotonic()-s['start'];elapsed=time.monotonic()-s['phase_start']
  if s['i']>=len(actions):finish();return
  if not rehearsal and not external and t-s['last_frame']>=1/24:
   filename='Frame_%06d.png'%len(s['frames'])
   u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename='+(frames/filename).as_posix())
   s['frames'].append({'t':t,'file':filename});s['last_frame']=t
  a=actions[s['i']];loc=p.get_actor_location()
  if t-s['last_sample']>.3:
   s['samples'].append({'t':t,'action':s['i'],'xyz':[loc.x,loc.y,loc.z],'count':h.get_editor_property('Count')});s['last_sample']=t
  if a[0]=='move':
   dx,dy=a[1]-loc.x,a[2]-loc.y;d=math.hypot(dx,dy)
   if d<18:p.character_movement.stop_movement_immediately();advance()
   elif elapsed>20:finish('Movement blocked at '+str(a)+' '+str(loc))
   else:p.add_movement_input(u.Vector(dx/d,dy/d,0),min(1.,d/55.),False)
  elif a[0]=='hold':
   if elapsed>.5 and not s['shot']:
    s['events'].append({'t':t,'shot':a[2],'title':str(h.get_editor_property('Title')),'message':str(h.get_editor_property('Message')),'count':h.get_editor_property('Count')})
    s['shot']=True
   if elapsed>=a[1]:advance()
  elif a[0]=='confirm':h.call_method('Confirm');advance()
  elif a[0]=='interact':
   if elapsed<.3:return
   nearby=h.get_editor_property('Nearby')
   if a[2] is not None and nearby!=a[2]:finish('Wrong clue '+str((a,nearby)));return
   before=h.get_editor_property('Count');h.call_method('Interact')
   s['events'].append({'t':t,'interact':a[1],'nearby':nearby,'before':before,'after':h.get_editor_property('Count')});advance()
 except:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
