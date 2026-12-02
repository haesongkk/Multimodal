# ClientHome UI 배치

현재 Harmony는 `/Game/Multimodal/04_UI/Widgets/ClientHome/WBP_CH_Popup`을 사용한다.
위젯 루트는 `ScaleBox (ScaleToFit, Both) → SizeBox (1920×1080) → PopupRoot` 구조이며, 자식은 수평·수직 중앙 정렬한다.
HUD는 중앙 16:9 카메라 영역에 맞추고 남는 여백에는 배치하지 않는다.

수정 도구는 `Build/Tools/ClientHome/Fit-ClientHomeUI.py`다. 로컬 에디터 MCP(8000)를 사용하며 이미 ScaleBox가 있으면 중복 적용을 거부한다.
현재 문구와 줄바꿈은 `Outputs/ClientHomeHarmony/Dialogue_*.png`에서 확인할 수 있다.
