"""UE editor: align the shared ClientHome investigation text with the scene."""
import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
asset='/Game/Multimodal/02_Blueprints/Framework/ClientHome/BP_CH_HUD_Linear'
bp=u.load_asset(asset)
changes=[
 ('Interact','K2Node_VariableSet_61','창가 쪽에 화분이 넘어져 있고, 흙이 바닥에 흩어져 있어. 코코가 지나가다 건드린 걸까?'),
 ('Interact','K2Node_VariableSet_66','책상 옆 바닥에 보드라운 털이 떨어져 있어. 코코가 이 근처를 지나갔나 봐.'),
 ('Interact','K2Node_VariableSet_76','그릇에 간식이 조금 남아 있고, 바닥엔 부스러기도 보여. 코코가 여기서 먹다 자리를 옮겼나 봐.'),
 ('Interact','K2Node_VariableSet_81','욕실 앞 바닥에 작은 발자국이 남아 있어. 코코가 이쪽으로도 지나갔나 봐.'),
 ('Confirm','K2Node_VariableSet_13','간식과 발자국, 털은 코코가 집 안을 돌아다닌 흔적 같아. 창가의 화분과 열린 창문을 보니 밖으로 나갔을지도 몰라. 현관으로 나가 더 찾아보자.'),
]
report=[]
for graph,name,message in changes:
 g=B.get_graph(bp,graph);n=next(n for n in B.find_nodes(g) if n.get_name()==name)
 p=n.find_input_pin('Message');old=p.get_pin_value()
 assert p.set_pin_value(message)
 assert p.get_pin_value()==message
 report.append({'graph':graph,'node':name,'before':old,'after':message})
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(bp,False)
Path('D:/Multimodal/Outputs/ClientHomeHarmony/clue_dialogue_changes.json').write_text(json.dumps({'asset':asset,'changes':report,'unchanged_clue':'Window'},ensure_ascii=False,indent=2),encoding='utf-8')
