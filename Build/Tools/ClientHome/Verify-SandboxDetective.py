"""Run in PIE for each comparison map; exercise real movement and capture the pawn."""
import unreal as u, time, json, traceback
from pathlib import Path
out = Path('D:/Multimodal/Outputs/ClientHomeStyles')
w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p = u.GameplayStatics.get_player_pawn(w, 0)
style = 'Storybook' if 'Storybook' in w.get_name() else 'Original'
movement = p.get_component_by_class(u.CharacterMovementComponent)
mesh = p.get_component_by_class(u.SkeletalMeshComponent)
hud = u.GameplayStatics.get_player_controller(w, 0).get_hud()
if hud.get_editor_property('Popup'):
    hud.call_method('Confirm')
p.set_actor_location(u.Vector(-1200, 110, 110), False, True)
original_speed = movement.get_editor_property('max_walk_speed')
state = {'start': time.monotonic(), 'samples': [], 'captures': set()}
report = {'map': w.get_name(), 'pawn': p.get_class().get_path_name(), 'mesh': mesh.get_editor_property('skeletal_mesh_asset').get_path_name(), 'samples': state['samples']}

def tick(dt):
    try:
        t = time.monotonic() - state['start']
        if t > 8:
            movement.set_editor_property('max_walk_speed', original_speed)
            u.unregister_slate_post_tick_callback(handle)
            report['states_seen'] = sorted(set(x['state'] for x in state['samples']))
            report['passed'] = {0, 1, 2}.issubset(report['states_seen']) and state['samples'][-1]['state'] == 0 and 'SK_Detective' in report['mesh']
            (out / (style + '_detective_validation.json')).write_text(json.dumps(report, indent=2))
            return
        if 2 < t < 4:
            movement.set_editor_property('max_walk_speed', 180.)
            p.add_movement_input(u.Vector(1, 0, 0), 1., False)
        elif 4 < t < 6:
            movement.set_editor_property('max_walk_speed', 550.)
            p.add_movement_input(u.Vector(1, 0, 0), 1., False)
        else:
            movement.stop_movement_immediately()
        pos = p.get_actor_location()
        state['samples'].append({'time': round(t, 3), 'state': p.get_editor_property('DetectiveAnimState'), 'speed': p.get_velocity().length(), 'position': [pos.x, pos.y, pos.z], 'animation_position': mesh.get_position()})
        for label, moment in [('idle', 1.5), ('walk', 3.5), ('run', 5.5)]:
            if t >= moment and label not in state['captures']:
                u.SystemLibrary.execute_console_command(w, 'Shot -showui -nosuffix filename=' + (out / (style + '_detective_' + label + '.png')).as_posix())
                state['captures'].add(label)
    except Exception:
        u.unregister_slate_post_tick_callback(handle)
        (out / (style + '_detective_error.txt')).write_text(traceback.format_exc())

handle = u.register_slate_post_tick_callback(tick)
