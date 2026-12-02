"""Run inside UE 5.8: apply the existing detective to the shared sandbox pawn."""
import json
from pathlib import Path
import unreal as u
from editor_toolset.toolsets.blueprint import BlueprintTools as B

ROOT = Path('D:/Multimodal')
PATH = '/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Framework/BP_CH_Player_StylePreview'
ANIMS = '/Game/Multimodal/03_Graphics/Animations/Characters/Detective/'
bp = u.load_asset(PATH)
eg = B.get_graph(bp, 'EventGraph')
assert 'UpdateDetectiveAnimation' not in [str(g.get_name()) for g in B.list_graphs(bp)], 'Already applied; inspect before changing an existing setup'
B.add_variable(bp, 'DetectiveAnimState', 'int')
B.compile_blueprint(bp)
fg = B.add_function_graph(bp, 'UpdateDetectiveAnimation')
counter = 0

def node(t, graph=fg):
    global counter
    counter += 1
    if t.startswith('/Script/'):
        result = u.BlueprintGraphEditor.get_graph_editor(graph).add_call_function_node(t)
    else:
        result = B.create_node(graph, t, u.IntPoint((counter % 6) * 280, (counter // 6) * 240))
    assert result, t
    return result

def pin(n, name, output=False):
    info = B._get_node_info(n)
    return next(p.pin_id for p in (info.output_pins if output else info.input_pins) if p.name == name)

def wire(a, ap, b, bpin):
    B.connect_pins(pin(a, ap, True), pin(b, bpin))

def value(n, p, v):
    B.set_pin_value(pin(n, p), str(v))

entry = next(n for n in B.find_nodes(fg) if isinstance(n, u.K2Node_FunctionEntry))
velocity = node('트랜스포메이션|GetVelocity')
speed = node('수학|벡터|VectorLengthXY')
wire(velocity, 'ReturnValue', speed, 'A')
mesh = node('Variables|캐릭터|GetMesh')
state_get_type = next(t for t in B.find_node_types(fg, 'GetDetectiveAnimState') if t.endswith('|GetDetectiveAnimState'))
state_set_type = next(t for t in B.find_node_types(fg, 'SetDetectiveAnimState') if t.endswith('|SetDetectiveAnimState'))
state = node(state_get_type)

def speed_branch(threshold):
    test = node('/Script/Engine.KismetMathLibrary:Greater_DoubleDouble')
    wire(speed, 'ReturnValue', test, 'A'); value(test, 'B', threshold)
    branch = node('Utilities|FlowControl|Branch')
    wire(test, 'ReturnValue', branch, 'Condition')
    return branch

moving = speed_branch(5)
running = speed_branch(400)
wire(entry, 'then', moving, 'execute')
wire(moving, 'then', running, 'execute')
for source, execution, number, clip in [(moving, 'else', 0, 'Idle'), (running, 'else', 1, 'Walk'), (running, 'then', 2, 'Run')]:
    changed = node('/Script/Engine.KismetMathLibrary:NotEqual_IntInt')
    wire(state, 'DetectiveAnimState', changed, 'A'); value(changed, 'B', number)
    branch = node('Utilities|FlowControl|Branch')
    wire(source, execution, branch, 'execute'); wire(changed, 'ReturnValue', branch, 'Condition')
    play = node('컴포넌트|애니메이션|PlayAnimation')
    wire(branch, 'then', play, 'execute'); wire(mesh, 'Mesh', play, 'self')
    asset = ANIMS + 'AS_Detective_' + clip + '_Loop'
    value(play, 'NewAnimToPlay', asset + '.' + asset.rsplit('/', 1)[-1]); value(play, 'bLooping', 'true')
    set_state = node(state_set_type)
    value(set_state, 'DetectiveAnimState', number); wire(play, 'then', set_state, 'execute')
B.compile_blueprint(bp)
tick = next(n for n in B.find_nodes(eg) if isinstance(n, u.K2Node_Event) and 'Tick' in B._get_node_info(n).type_id)
tick_pin = pin(tick, 'then', True)
old_links = list(B._resolve_pin(tick_pin).list_connected_pins())
sequence = node('Utilities|FlowControl|시퀀스', eg)
call_type = next(t for t in B.find_node_types(eg, 'UpdateDetectiveAnimation') if t.endswith('|UpdateDetectiveAnimation'))
call = node(call_type, eg)
for old in old_links:
    old_id = B._pin_to_id(old)
    B.break_pins(tick_pin, old_id)
    B.connect_pins(pin(sequence, 'then_0', True), old_id)
B.connect_pins(tick_pin, pin(sequence, 'execute'))
wire(sequence, 'then_1', call, 'execute')
B.compile_blueprint(bp)

sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
detective = u.load_asset('/Game/Multimodal/03_Graphics/Meshes/Characters/Detective/SK_Detective')
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    component = u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if isinstance(component, u.SkeletalMeshComponent):
        component.set_skeletal_mesh_asset(detective)
        component.set_editor_property('override_materials', [])
        component.set_editor_property('anim_class', None)
        component.set_editor_property('animation_mode', u.AnimationMode.ANIMATION_SINGLE_NODE)
        component.set_editor_property('relative_scale3d', u.Vector(110, 110, 110))
        component.set_editor_property('relative_rotation', u.Rotator(pitch=0, yaw=-90, roll=0))
        component.set_editor_property('relative_location', u.Vector(0, 0, -87))
B.compile_blueprint(bp)
cdo = u.get_default_object(bp.generated_class())
cdo.set_editor_property('DetectiveAnimState', -1)
assert bp.get_editor_property('status') == u.BlueprintStatus.BS_UP_TO_DATE
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp)
report = {'blueprint': PATH, 'status': str(bp.get_editor_property('status')), 'mesh': cdo.mesh.get_editor_property('skeletal_mesh_asset').get_path_name(), 'function_nodes': len(B.find_nodes(fg)), 'tick_preserved_connections': len(old_links), 'initial_state': cdo.get_editor_property('DetectiveAnimState')}
(ROOT / 'Outputs/ClientHomeStyles/detective_apply.json').write_text(json.dumps(report, indent=2))
