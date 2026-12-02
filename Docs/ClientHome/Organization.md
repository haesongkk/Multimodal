# ClientHome 폴더 정리

2026-12-02, PROJECT_RULES.md의 용도별 분류와 채택한 실험 에셋의 제품 경로 이전 규칙을 적용했다.

- Harmony 맵: `Content/Multimodal/01_Maps/ClientHome`
- 플레이어: `Content/Multimodal/02_Blueprints/Characters/Player/ClientHome`
- 게임모드: `Content/Multimodal/02_Blueprints/Framework/ClientHome`
- 걷기 애니메이션: `Content/Multimodal/03_Graphics/Animations/Characters/Player/ClientHome`
- 환경 재질: `Content/Multimodal/03_Graphics/Materials/Buildings/ClientHome/Harmony`
- 캐릭터 재질: `Content/Multimodal/03_Graphics/Materials/Characters/Player/ClientHome`

37개 에셋을 Unreal AssetTools로 이동하고 참조 패키지를 저장했다. 이전 경로를 참조하는 패키지가 없음을 검사한 다음 남은 Redirector 1개를 Unreal 에셋 API로 정리했다. ClientHome 에셋 117개에 Sandbox 의존성이나 Redirector가 남아 있지 않다.

실행 도구는 `Build/Tools/ClientHome`에, 과거 제작 도구는 그 아래 `Archive`에 둔다. 기존 브리지 연동을 유지하기 위해 생성되는 `job.py`, `job_status.txt`는 `Outputs/ClientHomeLinear`에 유지한다. 이미지·검증 보고서는 Outputs, 문서는 Docs, 원본 폰트 라이선스는 SourceAssets에 유지한다. 기존 외부 에셋 팩과 다른 레벨은 이번 정리 범위에 포함하지 않았다.

새 맵 경로로 실행하여 단서 5개 조사와 최종 추리, 걷기 애니메이션, 이동 속도 270cm/s와 XYZ 스케일 160을 확인했다. 이동 대응표와 결과는 `Outputs/ClientHomeOrganization`에 있다. 이전 보고서 안의 경로는 당시 검증 상태를 기록한 것이므로 수정하지 않는다. 패키징과 다른 레벨 간 전환은 이번 검증 범위에 포함하지 않는다.

## 현관 틈과 카메라 보정

현관 보완 액터 `CH_Entry_DoorHeader`, `CH_Entry_DoorFrameBacking`, `CH_Entry_DoorThreshold`는 `01_Maps/ClientHome/LV_ClientHome_Harmony` 내부에 저장한다. 별도 Static Mesh 에셋이 아니라 엔진 기본 `/Engine/BasicShapes/Cube`를 참조하는 레벨 인스턴스다. 엔진 메시를 복제·이동하지 않으며, 기존 `03_Graphics/Materials/Buildings/ClientHome/Harmony` 재질을 공유한다. 액터 라벨과 콘텐츠 에셋의 이름 접두사는 구분한다.

카메라 변경은 기존 `02_Blueprints/Characters/Player/ClientHome/BP_CH_Player_Harmony`에 유지한다. 적용 도구 `Fix-ClientHomeDoorGaps.py`와 카메라 수정·검증 도구는 `Build/Tools/ClientHome`에, 이미지와 적용·검증 JSON은 `Outputs/ClientHomeDoorFix` 및 기존 `Outputs/ClientHomeHarmony`에 둔다. 이 JSON은 실행 데이터 원본이 아닌 검증 산출물이므로 SourceAssets로 옮기지 않는다.
