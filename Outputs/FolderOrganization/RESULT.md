# 폴더 정리 결과

2026-11-11 사용자 승인 범위의 에셋 329개와 관련 외부 Actor·Object 패키지를 Unreal Editor에서 이동·저장했다.

## 결과 구조

```text
Content/
├─ ExternalAssets/
│  ├─ NYCStreetProps/             # Fab 콘텐츠 26개
│  └─ UnrealTemplates/            # 기본 템플릿 콘텐츠 175개
└─ Multimodal/                    # 자체 제작·맵·실험 콘텐츠 128개
   ├─ 01_Maps/
   ├─ 02_Blueprints/
   ├─ 03_Graphics/
   ├─ 07_Settings/
   └─ 90_Sandbox/
```

`__ExternalActors__`, `__ExternalObjects__`, `Collections`, `Developers`는 엔진 관리 폴더로 유지했다.

- 기존 루트 `Characters`, `CocoDetective`, `Cursor`, `Level`, `LevelPrototyping`, `TopDown`은 비어 있음을 확인한 후 에디터 API로 제거했다.
- 기본 캐릭터 에셋 22개의 이전 경로 중복본은 별도 사용자 승인 후 새 경로 에셋으로 통합했다. 이전 파일이 백업과 동일함을 확인한 목록은 `repair_candidates_verified.json`에 기록했다.
- Unreal의 Update Redirector References에서 참조 갱신 성공을 확인한 뒤 참조 없는 리다이렉터를 정리했다. 최종 리다이렉터는 0개다.
- 기본 맵과 GameMode 경로를 Config 파일 및 실행 중인 에디터 설정 양쪽에 반영했다.

## 검증

- 이동 목록 329개 목적지 존재 확인.
- Blueprint 9개 컴파일: 모두 `BS_UP_TO_DATE`.
- 레벨 4개를 새 경로에서 다시 열어 Actor 수·이름이 이동 전과 일치함을 확인.
- Actor 수: 골목 263개, 플레이 설정 전 백업 87개, 소품 분리 전 백업 32개, TopDown 170개.
- 네 레벨 모두 메시가 없는 StaticMeshComponent 0개.
- 최종 검증 시 미저장 맵·콘텐츠 패키지 0개.
- PIE 실행 상태를 조회해 실행 중임을 확인하고 정상 종료했다. 최신 실행 로그에서 `BP_CocoDetectiveGameMode_C` 로드를 확인했으며 이전 경로 GameMode 누락은 해결했다.
- StartPIE 도구는 실행 성공 로그 및 실행 상태와 달리 `PIE ended before warmup completed`를 반환했다. 도구 응답만으로 성공 판정하지 않고 실제 상태와 로그를 함께 확인했다.
- 패키징 빌드는 실행하지 않았다.

## 기록·복구

- 전체 이동 목록: [move_manifest.json](move_manifest.json)
- 레벨 검증·컴파일 결과: [validation_final.json](validation_final.json)
- 최신 이동 전 백업: `Saved/FolderOrganizationBackup_Approved_73c256c6`
- 최초 백업: `Saved/FolderOrganizationBackup_20261111`
- 기존 `Outputs/VarcoCat`, `Outputs/VarcoDetective` 작업 묶음과 루트 참고 이미지는 이번 에셋 정리 범위 밖으로 유지했다.

## 2026-12-06 추가 정리 (Unreal MCP)

- `/Game/StaticMeshes/SM_OldConditioner`, `/Game/StaticMeshes/SM_OldConditioner_AtlasTexture`: `Old_Air_Conditioner` 이동 후 남은 ObjectRedirector. 참조자 0개를 확인하고 Unreal MCP `AssetTools.delete`로 에디터에서 강제 삭제했다. 에디터가 디스크 파일을 지우지 못해 남은 `.uasset` 2개와 빈 `Content/StaticMeshes` 폴더는 git에서 제거했다. 프로젝트 리다이렉터는 다시 0개다.
- 루트의 `varco-detective-refined.png`를 `Outputs/VarcoDetective/`로 옮겼다(규칙 1: 검토용 이미지는 `Outputs`).
- 예외 유지: `Content/Fab`은 Fab/Megascans 임포트가 사용하는 공급자 필수 경로(`/Game/Fab`)라 이동하지 않았다(규칙 3.1). `Collections`, `Developers`, `__ExternalActors__`, `__ExternalObjects__`는 엔진 관리 폴더라 그대로 둔다(규칙 3.2).

## 2026-12-06 미사용 에셋 삭제 (Unreal MCP, 사용자 승인)

- 기준: `01_Maps`의 게임 맵과 `Config`에서 참조하는 에셋부터 레퍼런스를 따라가 도달하지 못하고, 데모·샌드박스 맵에서도 쓰지 않는 에셋.
- 사용자가 고른 범위: 통째로 안 쓰는 외부 팩 전체 + 일부만 쓰는 팩 안의 미사용분. 에디터 `AssetTools.delete`로 1,108개 삭제.
  - `Content/ExternalAssets/Japan_Street_Narrow_Alley`: 382개
  - `Content/ExternalAssets/KayKit_Restaurant_Bits`: 152개
  - `Content/ExternalAssets/KayKit_Forest_Nature_Pack`: 107개
  - `Content/ExternalAssets/UnrealTemplates`: 107개
  - `Content/ExternalAssets/KayKit_Resource_Bits`: 78개
  - `Content/Fab/Megascans`: 76개
  - `Content/ExternalAssets/KayKit_City_Builder_Bits`: 63개
  - `Content/ExternalAssets/KayKit_Furniture_Bits`: 55개
  - `Content/Fab/Materials`: 26개
  - `Content/ExternalAssets/Free_Realistic_Cardboard_Boxes`: 25개
  - `Content/ExternalAssets/NYCStreetProps`: 15개
  - `Content/ExternalAssets/Wood_Utility_Poles`: 8개
  - `Content/ExternalAssets/Monstera_Plant_in_Pot`: 7개
  - `Content/Fab/Textures`: 6개
  - `Content/ExternalAssets/Wall_Bundle`: 1개
- 유지: `Content/Fab/MaterialFunctions`·`MaterialParameterCollection`, `Fab/Textures/Standard/T_Default_WindNoise`(남은 `QMF_WindGust`가 참조), `Content/Multimodal` 안의 미사용 11개, 데모·샌드박스 맵 6개와 그 맵에서만 쓰는 에셋 260개.
- 규칙 3.1 예외: 일부만 쓰는 팩(UnrealTemplates, Free_Realistic_Cardboard_Boxes, NYCStreetProps, Wood_Utility_Poles, Wall_Bundle, Fab)은 '팩 내부 구조 유지' 대신 사용자 지시에 따라 미사용분을 지웠다.
- 확인: 남은 에셋 649개, 리다이렉터 0개, `/Game` 내부의 깨진 의존성 0개.
- `SourceAssets/ExternalAssets`의 KayKit 원본 파일은 건드리지 않았다.
