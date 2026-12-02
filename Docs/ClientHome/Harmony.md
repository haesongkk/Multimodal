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
- 작업본 전용 탐정 재질의 파란색을 차분하게 조정하고 반짝임을 낮췄다. 메시 스케일은 110에서 120으로 약 9% 확대했다. 기존 모델·스켈레톤·애니메이션 파일과 충돌 캡슐은 변경하지 않는다.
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
- 플레이 검증: `Build/Tools/ClientHome/Verify-ClientHomeHarmony.py` — PIE에서 실제 이동 입력과 기존 조사/확인 함수를 사용한다. 검증용 이동 속도 변경은 해당 PIE 세션에만 적용한다.
- 산출물: `Outputs/ClientHomeHarmony`의 구역별 화면, `play_validation.json`, 원본 해시 확인 및 에셋 검사 결과.

이 작업은 Sandbox 시안이며 패키징 빌드 검증이나 다른 레벨과의 전환 구현은 포함하지 않는다. 정식 채택 시 제품 경로와 Cooking 설정을 별도로 정한다.
