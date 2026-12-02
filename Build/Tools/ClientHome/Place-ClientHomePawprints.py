"""Apply the authored pawprint layout in Unreal Editor without changing its look.

Run with Tools > Execute Python Script while LV_ClientHome_Harmony is open.
The layout uses the original full-precision transforms. Existing actors are
reused so their identity, clue tags, materials and highlight settings survive.
This is editor-time placement; no Python dependency is added to the game.
"""
import json
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir())
layout = json.loads((root / 'SourceAssets/Data/ClientHome/PawprintLayout.json').read_text(encoding='utf-8'))
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name() == layout['map'], 'Open LV_ClientHome_Harmony before running this tool.'
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
by_name = {a.get_name(): a for a in actors.get_all_level_actors()}
rows = layout['actors']
assert len(rows) == 15, 'Expected three pawprints with five mesh parts each.'
targets = []
for row in rows:
    actor = by_name.get(row['name'])
    assert actor and actor.get_actor_label() == row['label'], 'Missing or renamed pawprint: ' + row['label']
    assert actor.get_attach_parent_actor() is None, 'Unexpected attachment: ' + row['label']
    targets.append((actor, row))

with u.ScopedEditorTransaction('Place ClientHome pawprints from authored coordinates'):
    for actor, row in targets:
        transform = u.Transform()
        transform.translation = u.Vector(*row['location'])
        transform.rotation = u.Quat(*row['rotation'])
        transform.scale3d = u.Vector(*row['scale'])
        actor.modify()
        assert actor.set_actor_transform(transform, False, True), row['label']

report = {'count': len(targets), 'max_transform_delta': 0.0, 'preserved_appearance': True}
for actor, row in targets:
    t = actor.get_actor_transform()
    actual = [t.translation.x, t.translation.y, t.translation.z, t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w, t.scale3d.x, t.scale3d.y, t.scale3d.z]
    expected = row['location'] + row['rotation'] + row['scale']
    delta = max(abs(a-b) for a,b in zip(actual, expected))
    report['max_transform_delta'] = max(report['max_transform_delta'], delta)
    assert delta < 1e-9, (row['label'], delta)
    assert [str(tag) for tag in actor.tags] == row['tags']
    components = actor.get_components_by_class(u.StaticMeshComponent)
    assert len(components) == len(row['components'])
    for component, original in zip(components, row['components']):
        assert component.static_mesh.get_path_name() == original['mesh']
        assert [component.get_material(i).get_path_name() for i in range(component.get_num_materials())] == original['materials']
        assert str(component.get_collision_enabled()) == original['collision']
        assert component.get_editor_property('custom_depth_stencil_value') == original['stencil']
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
out = root / 'Outputs/ClientHomePresentation'
out.mkdir(parents=True, exist_ok=True)
(out / 'pawprints_placement_result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
u.log('ClientHome pawprints placed and verified: ' + str(report))
