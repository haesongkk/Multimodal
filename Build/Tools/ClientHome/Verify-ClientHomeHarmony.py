"""PIE: walk the real route and use the existing interaction/confirm actions."""
import unreal as u,time,math,json,traceback
from pathlib import Path
out=Path('D:/Multimodal/Outputs/ClientHomeHarmony')
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
assert w and 'Harmony' in w.get_name()
p=u.GameplayStatics.get_player_pawn(w,0)
h=u.GameplayStatics.get_player_controller(w,0).get_hud()
assert 'BP_CH_Player_Harmony' in p.get_class().get_name()
movement=p.get_component_by_class(u.CharacterMovementComponent)
movement.set_editor_property('max_walk_speed',90.)
route=[(-1450,110,0),(-1058,150,5),(-750,150,0),(-240,350,2),
       (220,350,0),(530,500,6),(780,370,0),(930,300,0),
       (1050,400,0),(1190,530,1),(1280,240,3),
       (1190,530,0),(1190,530,0),(1050,400,0),(930,300,0),(820,120,0),
       (450,120,0),(-350,120,0),(-1150,120,0),(-1740,140,4)]
now=time.monotonic()
s={'index':0,'hold_until':now+3,'last':now,'start':now,'events':[],'stuck':0.,'last_pos':None,'complete':False,'poses':[],'captures':[]}

def prop(n):return h.get_editor_property(n)
def shot(name):
    path=out/(name+'.png')
    u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename='+path.as_posix())
    s['captures'].append(path.name)
def finish(error=None):
    s.update(count=prop('Count'),deduced=prop('Deduced'),door_open=prop('DoorOpen'),complete=prop('Complete'),map=w.get_name(),pawn=p.get_class().get_path_name())
    if error:s['error']=error
    shot('Harmony_Complete' if s['complete'] else 'Harmony_Check')
    (out/'play_validation.json').write_text(json.dumps(s,indent=2))
    u.unregister_slate_post_tick_callback(handle)
def tick(dt):
    try:
        now=time.monotonic();elapsed=now-s['last'];s['last']=now
        pos=p.get_actor_location()
        s['poses'].append({'time':round(now-s['start'],2),'state':p.get_editor_property('DetectiveAnimState'),'speed':p.get_velocity().length(),'animation_position':p.mesh.get_position()})
        if now<s['hold_until']:return
        if prop('Complete'):finish();return
        if now-s['start']>240:raise RuntimeError('Playthrough timeout')
        if prop('Popup'):
            h.call_method('Confirm');s['hold_until']=now+1.8;s['stuck']=0
            s['events'].append({'action':'Confirm','count':prop('Count')});return
        if s['index']>=len(route):finish();return
        x,y,clue=route[s['index']];dx=x-pos.x;dy=y-pos.y;dist=math.hypot(dx,dy)
        arrived=dist<20 or (clue and prop('Nearby')==clue and dist<110)
        if arrived:
            if s['index'] in [0,3,5,9]:shot({0:'Harmony_Kitchen',3:'Harmony_Study',5:'Harmony_Bathroom',9:'Harmony_Living'}[s['index']])
            if clue:
                if prop('Nearby')!=clue:raise RuntimeError('Wrong nearby clue '+str(prop('Nearby')))
                h.call_method('Interact');s['events'].append({'action':'Interact','clue':clue,'count':prop('Count')});s['hold_until']=now+2.
            s['index']+=1;s['stuck']=0
        else:
            p.add_movement_input(u.Vector(dx/dist,dy/dist,0),1.,False)
            if s['last_pos'] and math.hypot(pos.x-s['last_pos'][0],pos.y-s['last_pos'][1])<.05:s['stuck']+=elapsed
            else:s['stuck']=0
            if s['stuck']>5:raise RuntimeError('Blocked at waypoint '+str(s['index'])+' '+str(pos))
        s['last_pos']=[pos.x,pos.y]
        (out/'play_progress.json').write_text(json.dumps({k:v for k,v in s.items() if k!='poses'}))
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
