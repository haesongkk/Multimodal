"""UE editor: apply both horizontal camera stops to the isolated Harmony player."""
import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
bp=u.load_asset('/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony/Framework/BP_CH_Player_Harmony')
g=B.get_graph(bp,'EventGraph')
limits={879:1030.,881:1030.,900:1030.,902:1030.,877:-1450.,882:-1450.,898:-1450.,903:-1450.}
changed=[]
for n in B.find_nodes(g):
 for index,value in limits.items():
  if n.get_name()=='K2Node_CallFunction_'+str(index):
   p=n.find_input_pin('Value');old=p.get_pin_value()
   assert p.set_pin_value(str(value))
   changed.append({'node':n.get_name(),'old':old,'new':value})
assert len(changed)==8
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp)
Path('D:/Multimodal/Outputs/ClientHomeHarmony/camera_bounds_apply.json').write_text(json.dumps(changed,indent=2))
