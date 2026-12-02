"""UE editor: use the original walking gait at the retained movement speed."""
import unreal as u
import json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
base='/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony'
bp=u.load_asset(base+'/Framework/BP_CH_Player_Harmony')
walk=base+'/Animations/AS_CH_Harmony_Walk_Grounded.AS_CH_Harmony_Walk_Grounded'
native=46.647325270638895
g=B.get_graph(bp,'UpdateDetectiveAnimation')
for node in B.find_nodes(g):
    pins=node.list_all_pins()
    # Disconnect the speed-triggered run condition: movement now always uses Walk.
    if any(str(p.get_pin_name())=='B' and p.get_pin_value()=='170.0' for p in pins):
        output=next(p for p in pins if str(p.get_pin_name())=='ReturnValue')
        for target in list(output.list_connected_pins()):
            B.break_pins(B._pin_to_id(output),B._pin_to_id(target))
            B.set_pin_value(B._pin_to_id(target),'false')
        assert not output.list_connected_pins()
    for p in pins:
        if str(p.get_pin_name())=='NewAnimToPlay' and 'AS_CH_Harmony_Run_Grounded' in p.get_pin_value():
            B.set_pin_value(B._pin_to_id(p),walk)
g=B.get_graph(bp,'EventGraph')
for node in B.find_nodes(g):
    for p in node.list_all_pins():
        name=str(p.get_pin_name());value=p.get_pin_value()
        if name=='A' and value.startswith('135.1195'):B.set_pin_value(B._pin_to_id(p),str(native))
        if name=='Max' and value=='4.0':B.set_pin_value(B._pin_to_id(p),'8.0')
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert u.get_default_object(bp.generated_class()).character_movement.get_editor_property('max_walk_speed')==270.
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp)
Path('D:/Multimodal/Outputs/ClientHomeHarmony/walk_restore.json').write_text(json.dumps({'animation':walk,'speed':270,'expected_play_rate':270/native,'compiled':True},indent=2))
