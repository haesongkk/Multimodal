import json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
E=u.get_editor_subsystem(u.EditorAssetSubsystem)
bp=u.load_asset('/Game/Multimodal/02_Blueprints/Framework/DetectiveOffice/BP_DetectiveOfficeController')
u.get_editor_subsystem(u.AssetEditorSubsystem).open_editor_for_assets([bp])
g=B.get_graph(bp,'EventGraph')
d=json.loads((Path(u.Paths.project_dir())/'SourceAssets/Data/DetectiveOffice/ControllerNodeTypes.json').read_text(encoding='utf-8'))
for n in B.find_nodes(g):
 if n.get_class().get_name()!='K2Node_Event':B.delete_node(n)
events=B.find_nodes(g)
begin=next(n for n in events if 'BeginPlay' in str(B.get_node_infos([n])))
tick=next(n for n in events if 'Tick' in str(B.get_node_infos([n])))
count=0
def make(key,index=-1):
 global count
 count+=1
 n=B.create_node(g,d[key][index]['id'],u.IntPoint(300*(count%5),250*(count//5)))
 assert n,key
 return n
def link(a,an,b,bn):
 assert a.find_output_pin(an).try_create_connection(b.find_input_pin(bn)),(an,bn)
def val(n,k,v):assert n.find_input_pin(k).set_pin_value(v),(k,v)
mode=make('SetInputModeGameOnly')
selfid=next(x for x in B.find_node_types(g,'GetPlayerController') if x.endswith('|GetPlayerController'))
(out/'selftypes.txt').write_text(str(B.find_node_types(g,'Self')))
selfnode=B.create_node(g,selfid,u.IntPoint(0,500))
link(selfnode,'ReturnValue',mode,'PlayerController')
link(begin,'then',mode,'execute')
pawn=make('GetControlledPawn')
rot=make('GetControlRotation')
fwd=make('GetForwardVector',1);right=make('GetRightVector',1)
link(rot,'ReturnValue',fwd,'InRot');link(rot,'ReturnValue',right,'InRot')
prev=tick
for key,vec,negative in [('W',fwd,False),('S',fwd,True),('D',right,False),('A',right,True)]:
 inp=B.create_node(g,B.find_node_types(g,'IsInputKeyDown')[0],u.IntPoint(0,count*200));val(inp,'Key',key)
 conv=B.create_node(g,next(x for x in B.find_node_types(g,'ToFloat(Boolean)')),u.IntPoint(200,count*200))
 link(inp,'ReturnValue',conv,'InBool')
 inp=conv
 move=make('AddMovementInput')
 link(prev,'then',move,'execute');prev=move
 link(pawn,'ReturnValue',move,'self');link(vec,'ReturnValue',move,'WorldDirection')
 if negative:
  # Use a scale mapping node so released keys remain zero.
  ids=B.find_node_types(g,'곱하기')
  (out/'multiply_ids.txt').write_text(str(ids))
  mul=B.create_node(g,ids[0],u.IntPoint(900,count*100))
  link(inp,'ReturnValue',mul,'A');val(mul,'B','-1.0');link(mul,'ReturnValue',move,'ScaleValue')
 else:link(inp,'ReturnValue',move,'ScaleValue')
# Fixed room camera: mouse does not rotate view or movement axes.
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
E.save_loaded_asset(bp,False)
(out/'input_fixed.txt').write_text('nodes='+str(len(B.find_nodes(g))))
