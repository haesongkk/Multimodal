"""PIE check: scale, gait rate, foot travel, start/stop and direction reversal."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path('D:/Multimodal/Outputs/ClientHomeHarmony')
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();p=u.GameplayStatics.get_player_pawn(w,0)
assert 'BP_CH_Player_Harmony' in p.get_class().get_name()
m=p.mesh;movement=p.character_movement;h=u.GameplayStatics.get_player_controller(w,0).get_hud()
default_speed=movement.get_editor_property('max_walk_speed')
if h.get_editor_property('Popup'):h.call_method('Confirm')
p.set_actor_location(u.Vector(-1450,110,112),False,True);p.set_actor_rotation(u.Rotator(yaw=-90),True)
perf=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old_throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
u.SystemLibrary.execute_console_command(w,'t.MaxFPS 60')
s={'start':time.monotonic(),'samples':[],'phase':None,'captures':[]}
def vec(v):return [v.x,v.y,v.z]
def tick(dt):
    try:
        t=time.monotonic()-s['start']
        if t<1.5:phase='idle'
        elif t<6:phase='walk'
        elif t<8:phase='run'
        elif t<9.5:phase='stop'
        elif t<12:phase='reverse'
        else:phase='done'
        if phase!=s['phase']:
            if phase in ['walk','reverse']:movement.set_editor_property('max_walk_speed',100.)
            elif phase=='run':movement.set_editor_property('max_walk_speed',240.)
            s['phase']=phase
        if phase in ['walk','run','reverse']:p.add_movement_input(u.Vector(-1 if phase=='reverse' else 1,0,0),1.,False)
        if phase=='done':
            movement.stop_movement_immediately();movement.set_editor_property('max_walk_speed',default_speed)
            perf.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
            u.SystemLibrary.execute_console_command(w,'t.MaxFPS 0')
            u.unregister_slate_post_tick_callback(handle)
            s['scale_xyz']=vec(m.get_editor_property('relative_scale3d'));s['map']=w.get_name()
            (out/'locomotion_runtime.json').write_text(json.dumps(s,indent=2));return
        s['samples'].append({'time':t,'phase':phase,'position':vec(p.get_actor_location()),'velocity':vec(p.get_velocity()),
            'state':p.get_editor_property('DetectiveAnimState'),'animation_position':m.get_position(),'play_rate':m.get_play_rate(),
            'left_toe':vec(m.get_socket_location('LeftToeBase')),'right_toe':vec(m.get_socket_location('RightToeBase'))})
        for name,at in [('Scale',1.),('Walk',4.),('Run',7.),('Reverse',11.)]:
            if t>=at and name not in s['captures']:
                u.SystemLibrary.execute_console_command(w,'Shot -showui -nosuffix filename='+(out/('Harmony_Locomotion_'+name+'.png')).as_posix());s['captures'].append(name)
    except Exception:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle)
        movement.stop_movement_immediately();movement.set_editor_property('max_walk_speed',default_speed)
        u.SystemLibrary.execute_console_command(w,'t.MaxFPS 0')
        u.unregister_slate_post_tick_callback(handle)
        (out/'locomotion_runtime_error.txt').write_text(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
