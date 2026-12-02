# ClientHome Harmony 작업본

## 목적과 보존 범위

`LV_ClientHome_Original`을 바탕으로, 제공된 골목 영상과 탐정 사무실 영상 사이에 들어갈 실내 분위기를 조정한다. Original의 가구·배치·레트로 민트색/붉은색 포인트를 유지하고 저녁 실내의 따뜻한 조명과 차분한 재질로 연결한다.

Original과 Storybook은 보존한다. 이후 아트 작업은 `LV_ClientHome_Harmony`에서 진행한다. 원본 맵, 공용 플레이어·게임모드, 기존 탐정 모델·재질, 사용 중인 원본 환경 재질 등 127개 파일의 시작 시점 SHA-256은 `Outputs/ClientHomeHarmony/preserved_hashes.json`에 기록했다. 원본 에셋을 덮어쓰거나 폴더를 일괄 이동하지 않았다.

## 참고 영상에서 반영한 특징

- `KakaoTalk_20261201_173136425.mp4`: 어두운 골목, 가로등 주변의 따뜻한 빛, 짙은 중간색, 빛으로 강조한 이동 경로.
- `KakaoTalk_20261125_213731261.mp4`: 짙은 목재와 녹색의 탐정 사무실, 국소적인 스탠드 조명, 앤티크한 따뜻함.
- ClientHome은 실내의 생활감과 단서 가독성을 위해 두 영상보다 밝은 중간 공간으로 해석했다. 영상 간 실제 레벨 전환 로직은 이번 아트 작업에 포함하지 않는다.

참고 프레임과 영상 길이는 `Outputs/ClientHomeHarmony/reference_*`, `references.json`에 있다. 원본 동영상은 사용자가 제공한 위치에서 읽었으며 프로젝트로 복제하지 않았다.

## 변경 내용

- 균일한 천장광을 줄이고 실제 조명 주변의 따뜻한 빛을 강화했다. 이동 경로에는 넓고 부드러운 반사광을 더해 탐정의 얼굴과 옷이 검게 분리되지 않도록 했다.
- 노출·채도·블룸을 완만하게 낮추고 비네트를 가볍게 적용했다. 창밖은 저녁의 청회색으로 바꿨다.
- 주요 가구·바닥·벽 재질은 작업본 전용 파생본을 만들어 요철과 과한 광택을 줄였다. 기존 텍스처, 실루엣과 소품 배치는 유지한다. 욕실 벽의 가림 처리도 원래 재질 그래프를 복제하여 보존한다.
- 작업본 전용 탐정 재질의 파란색을 차분하게 조정하고 반짝임을 낮췄다. 후속 크기 조정으로 메시 스케일 XYZ를 모두 160으로 설정했다(이전 120 대비 33% 확대, 메시 높이 약 157cm). 기존 모델·스켈레톤·원본 애니메이션 파일과 충돌 캡슐은 변경하지 않는다.
- UI, 단서, 조사 흐름과 카메라 조작은 유지한다. 새 맵의 전용 플레이어·게임모드로 설정을 분리했다.

## 에셋과 실행

- 맵: `/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Harmony`
- 전용 리소스: `/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony`
- 플레이어: `Harmony/Framework/BP_CH_Player_Harmony`
- 게임모드: `Harmony/Framework/BP_CH_GameMode_Harmony`

Unreal Editor에서 Harmony 맵을 열고 Play한다. 에디터 브리지가 실행 중인 환경에서는 `python Build/Tools/ClientHome/Preview-ClientHomeHarmony.py`로 실행하고, 인수 `Original`을 붙이면 보존된 원본을 실행한다. Harmony의 F1은 Original을 열고 F2는 Harmony를 연다. Original의 기존 F2는 Storybook이므로, 원본에서 작업본으로 돌아올 때는 위 스크립트나 맵 열기를 사용한다.

## 작업 및 검증 파일

- 최초 생성: `Build/Tools/ClientHome/Build-ClientHomeHarmony.py` — 기존 작업본이 있으면 중단한다.
- 조명·색감 후속 조정: `Build/Tools/ClientHome/Tune-ClientHomeHarmony.py`
- 크기·보행 후속 조정: `Build/Tools/ClientHome/Fix-HarmonyLocomotion.py` — 최초 적용용이며 기존 파생 애니메이션이 있으면 중단한다.
- 달리기 자세 후속 조정: `Build/Tools/ClientHome/Straighten-HarmonyRun.py` — 위 보행 조정 후 실행한다. 원본에서 Spine 회전을 다시 계산하므로 재실행할 수 있다.
- 보행 검증: `Build/Tools/ClientHome/Verify-HarmonyLocomotion.py` — Harmony PIE에서 정지·걷기·달리기·반대 방향 이동을 확인한다.
- 플레이 검증: `Build/Tools/ClientHome/Verify-ClientHomeHarmony.py` — PIE에서 실제 이동 입력과 기존 조사/확인 함수를 사용한다. 검증용 이동 속도 변경은 해당 PIE 세션에만 적용한다.
- 산출물: `Outputs/ClientHomeHarmony`의 구역별 화면, `play_validation.json`, 원본 해시 확인 및 에셋 검사 결과.

이 작업은 Sandbox 시안이며 패키징 빌드 검증이나 다른 레벨과의 전환 구현은 포함하지 않는다. 정식 채택 시 제품 경로와 Cooking 설정을 별도로 정한다.

## 크기 및 발 미끄러짐 조정

Harmony 전용 플레이어의 메시 XYZ를 동일하게 확대했다. 기본 이동 속도는 느리다는 피드백에 따라 100에서 기존 270cm/s로 복구하고, 매 Tick의 실제 수평 이동 속도를 애니메이션의 보폭 속도로 나눈 값을 재생 배율로 사용한다. 정지 상태는 Idle 배율 1이며, 이동은 속도와 무관하게 원래 Walk 동작을 사용한다. 달리기로 전환하는 조건 연결은 해제했다.

원본 Walk/Run은 접지 구간에서도 발의 후방 이동 속도가 일정하지 않아, Harmony/Animations 아래 `AS_CH_Harmony_Walk_Grounded`, `AS_CH_Harmony_Run_Grounded`를 만들었다. 지지 발의 이동량을 기준으로 Root 트랙을 보정하고 루프 끝의 수평 오프셋은 0으로 유지했다. 확대 후 보폭 기준 속도는 Walk 약 46.65cm/s, Run 약 135.12cm/s다. 100cm/s 걷기의 재생 배율은 약 2.144이며, 기본 이동 속도 270cm/s에서는 Walk을 약 5.788배로 재생한다. 고속 이동 시에도 보폭 동기화가 유지되도록 배율 상한을 8로 올렸다.

Blueprint 컴파일과 PIE의 시작·정지·걷기·달리기·반대 방향 이동을 확인했다. 원본 키 시각에서 접지 발의 전후 이동 오차는 거의 0이지만 런타임 보간 및 방향 전환까지 발을 완전히 고정하는 IK 방식은 아니다. 검증 자료는 `grounded_animation_validation.json`, `locomotion_apply.json`, `locomotion_runtime.json`과 `Harmony_Locomotion_*.png`에 있다.

달릴 때 과하게 숙이는 자세에 대한 피드백으로, Harmony Run 파생본의 Spine 회전만 보정했다. Spine–Neck의 전방 기울기를 원본 약 22–33도에서 걷기와 유사한 4도로 줄였다. 다리·Root 트랙, 발 위치와 속도 270cm/s는 유지한다. 키 시각의 발 위치 변화는 0cm이며 `posture_validation.json`, `posture_runtime.json`, `Harmony_Upright_Run.png`에 검증 결과를 기록한다.

최종 요청에 따라 달리기 자세 수정본은 사용하지 않고 기본 Walk 동작으로 복구했다. `Build/Tools/ClientHome/Use-HarmonyWalk.py`를 보행 설정 후 마지막으로 실행한다. 확대와 이동 속도 270은 유지한다. 검증 자료는 `walk_restore.json`, `walk_restore_runtime.json`이다.

## 보폭과 템포 최종 조정

종종걸음 피드백에 따라 `Widen-HarmonyWalk.py`를 마지막으로 실행했다. 원본 Walk의 좌우 허벅지 전후 회전폭을 1.65배로 늘린 `AS_CH_Harmony_Walk_Wide`를 사용한다. 뼈 길이와 캐릭터 스케일을 늘리지 않고, 지지 발 기준 Root 보정을 새로 계산했다. 보폭 기준 속도는 46.65에서 55.58cm/s로 약 19% 증가했다. 약 10%의 전후 미끄러짐을 허용해 속도 270에서 재생 배율을 5.788에서 4.372로 약 24% 낮췄다. 달리기 전환은 계속 비활성이다. 위의 Grounded Walk/Run 조정은 이전 단계이며 최종 사용 에셋은 Wide Walk이다.

검증 자료: `wide_walk_validation.json`, `wide_walk_runtime.json`, `Harmony_WideWalk_*.png`.

## 좌우 카메라 경계 복구

Harmony의 활성 BeginPlay/Tick 카메라 한계가 이전 값 X [-1450, 1250]으로 남아 있는 것을 확인했다. 사용자의 지시에 따라 좌우 제한만 X [-1450, 1030]으로 복구한다. 카메라 각도(-15/90), FOV 60, 높이 350, 깊이 -508.316654 및 기존 보간은 유지한다. 중간에 추가한 회전·거리·높이 보정 노드는 모두 제거했다. `Fix-HarmonyCameraBounds.py`로 적용하고 `Verify-HarmonyCameraBounds.py`로 좌우 제한을 검증한다. Original 및 공용 플레이어는 이번 수정 대상이 아니다.

## 거실 왼쪽 통로

사용자가 표시한 소파 2개·작은 테이블·러그 및 딸린 과일/화분 17개 Actor를 화면 오른쪽(월드 X -60cm)으로 함께 옮겼다. 상대 배치와 카메라는 유지한다. `Open-HarmonyLoungePassage.py`로 Harmony 맵에 적용했고, `Verify-HarmonyLoungePassage.py`에서 X 1270의 벽–소파 틈을 실제 이동 입력으로 양방향 통과했다. 변경 좌표와 결과는 `lounge_passage_changes.json`, `lounge_passage_runtime.json`에 기록한다.

넘어진 화분이 소파에 가리는 문제는 화분·식물·흙 6개 Actor를 뒤쪽(월드 Y +50cm)으로 함께 옮겨 조정했다. `Move-HarmonyFallenPot.py`로 적용하며, 변경 좌표는 `fallen_pot_changes.json`에 기록한다.

## 단서 설명 정합성

`BP_CH_HUD_Linear`의 실제 조사 함수에 있는 문구를 배치와 대조했다. 욕실 앞 발자국을 책장 앞 러그로 설명하던 부분과, 책상 옆 바닥의 털을 의자 옆의 한 움큼으로 설명하던 부분을 수정했다. 화분은 눈에 보이는 넘어진 상태와 흩어진 흙을 설명하고, 화면에서 확인하기 어려운 흙 속 발자국 주장은 제거했다. 간식은 현재 남아 있는 상태로 설명한다. 열린 창문 설명은 유지하며, 최종 추리는 창밖으로 나갔다고 단정하지 않고 가능성으로 표현한다.

공용 HUD의 문구 수정이므로 이 HUD를 사용하는 Original/Storybook에도 동일한 문구가 표시된다. 배치·단서 판정·수집 로직은 바꾸지 않는다. 적용 도구는 `Revise-ClientHomeClueDialogue.py`, PIE 검증 도구는 `Verify-ClientHomeClueDialogue.py`이며 변경 전후 문구와 실행 결과는 `clue_dialogue_changes.json`, `clue_dialogue_runtime.json`에 기록한다.
