# ClientHome Harmony

## 현재 맵과 실행

ClientHome의 유지 대상은 `/Game/Multimodal/01_Maps/ClientHome/LV_ClientHome_Harmony` 하나다.
Original·Storybook·Linear·Minimal 비교 맵과 사용하지 않는 전용 에셋은 정리 대상이며, 과거 보존 요청은 이번 단일 맵 정리 요청으로 대체됐다. F1/F2 비교 맵 전환은 제거했다.

실행 중인 에디터에서는 `python Build/Tools/ClientHome/Preview-ClientHomeHarmony.py`로 연다. 에디터가 꺼져 있으면 `Build/Tools/ClientHome/Launch-ClientHomeEditor.ps1`을 사용한다. 프로젝트 전체 기본 시작 맵인 Town은 변경하지 않는다.

## 현재 구성

- 플레이어: `/Game/Multimodal/02_Blueprints/Characters/Player/ClientHome/BP_CH_Player_Harmony`
- 게임모드: `/Game/Multimodal/02_Blueprints/Framework/ClientHome/BP_CH_GameMode_Harmony`
- 환경 재질: `/Game/Multimodal/03_Graphics/Materials/Buildings/ClientHome/Harmony`
- 탐정 재질: `/Game/Multimodal/03_Graphics/Materials/Characters/Player/ClientHome`
- 조사 HUD: `/Game/Multimodal/02_Blueprints/Framework/ClientHome/BP_CH_HUD_Linear`
- 공용 팝업: `/Game/Multimodal/04_UI/Widgets/ClientHome/WBP_CH_Popup`
- 최종 걷기: `/Game/Multimodal/03_Graphics/Animations/Characters/Player/ClientHome/AS_CH_Harmony_Walk_Wide`

이름에 Linear가 들어간 HUD와 환경 리소스 중 Harmony가 참조하는 파일은 유지한다. 다른 맵에서 사용하는 리소스와 외부 에셋 팩도 보존한다. 관련 에셋 삭제는 Unreal Asset Registry의 hard/soft 의존성 및 유지되는 전체 프로젝트 에셋의 참조를 기준으로 수행한다.

## 아트와 이동

Original에서 이어받은 가구 배치와 민트색·붉은색 포인트에 따뜻한 저녁 조명, 낮춘 광택과 요철, 청회색 창밖을 적용했다. 제공된 골목·탐정 사무실 영상 사이를 잇는 분위기를 목표로 한다. 참고 영상은 사용자 원본 위치에서 읽었고 작업 프레임은 `Outputs/ClientHomeHarmony/reference_*`에 있다.

탐정 메시 XYZ 스케일은 모두 160이며 높이는 약 157cm다. 기본 이동 속도는 270cm/s. 달리기 전환 없이 걷기를 사용한다. 보폭 기준 속도는 약 55.58cm/s이며 10%의 미끄러짐을 허용해 기본 속도에서 재생 배율을 약 4.372로 맞춘다. 원본 Walk의 다리 전후 회전폭을 넓혔고, 뼈 길이나 체형 비율은 늘리지 않았다.

카메라는 X [-1390, 1030]에서 좌우 이동만 제한한다. 각도는 Pitch -15/Yaw 90, FOV 60, 높이 350, 깊이 -508.316654이며 기존 보간을 유지한다. 추가 회전·거리·높이 보정은 사용하지 않는다.

현관 위 벽의 누락 부분, 문틀 뒤 빈틈, 문턱은 기존 Harmony 벽·문·바닥 재질을 사용하는 보완 메시로 메웠다. 보완 메시의 충돌은 꺼서 이동과 현관 상호작용을 유지한다. 오른쪽 카메라 제한은 바깥쪽이 화면에 걸리지 않도록 -1450에서 -1390으로 조정했다. `Fix-ClientHomeDoorGaps.py`와 `Outputs/ClientHomeDoorFix`에 적용 내역과 검증 화면이 있다.

## 배치와 단서

소파 2개·작은 테이블·러그 및 딸린 과일/화분 17개 Actor를 화면 오른쪽(월드 X -60cm)으로 옮겨 왼쪽 벽–소파 통로를 확보했다. 해당 통로의 양방향 실제 이동을 확인했다.

넘어진 화분·식물·흙 6개 Actor는 뒤쪽(월드 Y +50cm)으로 옮겼다. 조사와 단서 획득도 확인했다.

조사 문구는 현재 배치와 일치하도록 수정했다. 발자국은 욕실 앞 바닥, 털은 책상 옆 바닥, 화분은 창가 쪽의 넘어진 상태와 흩어진 흙, 간식은 먹고 남은 상태를 설명한다. 창문 문구는 유지했고 최종 추리는 창밖으로 나갔을 가능성으로 표현한다. 다섯 단서와 최종 추리 화면을 검증했다.

## 유지 도구와 검증

발자국 배치는 `SourceAssets/Data/ClientHome/PawprintLayout.json`의 원본 좌표와
`Build/Tools/ClientHome/Place-ClientHomePawprints.py`로 관리한다. Harmony 맵을 연 상태에서
Unreal의 Execute Python Script로 실행한다. 기존 이름과 액터를 재사용하며, 세 발자국의
15개 메시 조각에 저장된 위치·쿼터니언 회전·크기를 적용한 뒤 맵을 저장한다.
없는 액터를 임의 생성하지 않으며 대상이 없거나 이름이 바뀌면 중단한다.
적용 및 반복 실행 후 원본 트랜스폼과의 차이는 0이었고, 메시·재질·태그·충돌·스텐실이
유지됨을 확인했다. PIE에서 발자국 첫 조사와 재조사 모두 Count=1로 검증했다.
결과는 `Outputs/ClientHomePresentation/pawprints_*_result.json`에 있다.

- 아트 조정: `Tune-ClientHomeHarmony.py`
- 걷기 생성: `Widen-HarmonyWalk.py`
- 카메라 제한: `Fix-HarmonyCameraBounds.py`
- 통로/화분 조정: `Open-HarmonyLoungePassage.py`, `Move-HarmonyFallenPot.py` (최초 적용 위치에서만 실행)
- 대사 수정: `Revise-ClientHomeClueDialogue.py`
- 검증: `Verify-ClientHomeHarmony.py`, `Verify-ClientHomeClueDialogue.py`, `Verify-HarmonyCameraBounds.py`, `Verify-HarmonyLocomotion.py`, `Verify-HarmonyLoungePassage.py`
- 정리 도구: `Cleanup-ClientHomeVariants.py`

위 도구와 `editor_bridge.py`, `mcp_client.py`는 `Build/Tools/ClientHome`에 있다. 생성 작업 파일 `job.py`와 실행 결과 `job_status.txt`만 기존 연동 경로 `Outputs/ClientHomeLinear`에 남긴다. 과거 제작 스크립트는 `Build/Tools/ClientHome/Archive`에 보관하며 현재 맵에 재실행하지 않는다.

## 발표 영상과 자료

최종 영상·자막·녹음 대본 및 시각자료는 `Outputs/ClientHomePresentation`에 있다.
영상은 131.094초, 30fps이며 음성은 없다. 원본은 1280×720, 자막 버전은 게임 화면을
가리지 않도록 아래 여백을 더한 1280×816이다. 나레이션 원본은
`SourceAssets/Data/ClientHome/PresentationNarration.json`에서 수정한다.

- `Capture-ClientHomePresentation.py`: PIE에서 기존 이동과 조사 기능으로 다섯 단서 및 완료까지 진행한다.
- `Record-ClientHomePresentation.py LEFT TOP`: 화면의 지정한 좌표에서 1280×720 영역을 녹화한다.
  게임 창을 해당 위치에 두고 가리지 않아야 한다. Python의 `imageio-ffmpeg`와 실행 중인 에디터 브리지가 필요하다.
- `Assemble-ClientHomePresentation.py`: 원본 녹화와 이벤트 시간으로 편집하거나, 기존 완성 원본을 이용해
  자막 영상·SRT·녹음 대본을 다시 만든다. `imageio-ffmpeg`와 Windows의 맑은 고딕이 필요하다.
- `Inspect-ClientHomePresentation.py`: PIE 실행 중 구현 근거를 읽어 보고서로 저장한다.

원시 녹화, 중간 프레임, 로그, 강의 추출본 및 Google Docs PDF 검토본은 로컬 산출물로만
유지한다. 최종 자료와 검증 보고서는 버전 관리한다. 문서는
[기말 발표 준비](https://docs.google.com/document/d/1AJ5z-tQ5sdCQkMTD9daikJccaWvEAkX-eYdlQVf2HDA),
공유 영상은 [발표자료 폴더](https://drive.google.com/drive/folders/1LaZkf2SSeS7Tj0AglxjKhdH2VKpe4PRQ)에 있다.

현재 검증 자료는 `Outputs/ClientHomeHarmony`, 삭제 목록과 참조 검사는 `Outputs/ClientHomeCleanup`에 기록한다. 채택된 맵과 에셋은 PROJECT_RULES.md 6절에 따라 Sandbox에서 제품 분류로 이동했다. 패키징 검증이나 다른 레벨과의 전환 구현은 별도다. 이동 목록과 참조 검증은 `Outputs/ClientHomeOrganization`에 있다. 검증 보고서에 기록된 과거 경로는 당시 상태를 나타내므로 유지한다.
