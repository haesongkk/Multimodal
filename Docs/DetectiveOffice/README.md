# DetectiveOffice 현재 구성

폴더·에셋 배치의 기준은 프로젝트 루트 `PROJECT_RULES.md`다. 이 문서는 이번 도입의 현재 상태와 예외만 기록한다. 도입 과정과 과거 시안은 `Import.md`에서 확인한다.

## 경로

| 대상 | 경로 | 적용 기준 |
|---|---|---|
| 외부 사무실 팩 | `Content/ExternalAssets/DetectiveOffice/` | 공급자 내부 이름·구조 보존 |
| 사무실 플레이어 | `Content/Multimodal/02_Blueprints/Characters/Player/DetectiveOffice/` | 자체 파생 캐릭터 |
| GameMode·Controller | `Content/Multimodal/02_Blueprints/Framework/DetectiveOffice/` | 실행 구조 |
| 모니터 오디오 Actor | `Content/Multimodal/02_Blueprints/World/DetectiveOffice/` | 월드 오브젝트 |
| 미리보기 맵 | `Content/Multimodal/90_Sandbox/Maps/DetectiveOffice/LV_DetectiveOffice_Preview.umap` | 실험·검토용 맵 |
| 재생 영상 | `Content/Movies/DetectiveOffice/qest.mp4` | Unreal 미디어 스테이징 경로 예외 |
| 설정 원본 JSON | `SourceAssets/Data/DetectiveOffice/` | 스크립트 입력 데이터 |
| 에디터·녹화 도구 | `Build/Tools/DetectiveOffice/` | 프로젝트 지원 도구 |
| 검증 자료 | `Outputs/DetectiveOfficeImport/`, `Outputs/DetectiveOfficeIntegration/` | 산출물 |
| 최종 플레이 영상 | `Outputs/DetectiveOfficeRecording/DetectiveOffice_Playthrough_E_30fps.mp4` | 최종 산출물 |

미리보기 전용 맵의 이름이나 Sandbox 경로가 패키징 제외를 보장하지 않는다. 이번 정리에서는 출시 맵 지정이나 Packaging 설정을 변경하지 않았다.

## 현재 플레이 설정

- 카메라: 위치 `(1272,790,240)`, Pitch `-19.019695`, Yaw `-103.590277`, FOV `77`, 화면비 `16:9`.
- 시작점: `PlayerStart.json`에 저장된 책상 왼쪽 앞 위치와 방향.
- WASD로 이동한다. 영상·보드의 감지 구역 안에서 E로 기존 `WBP_Video`·`WBP_BigData`를 열고 닫는다.
- 추가했던 E 카메라 전환은 제거했다. 공급자 레벨 블루프린트의 E 입력과 위젯을 그대로 사용한다.
- 시작할 때 모니터 감지 구역과 이미 겹친 경우, 구역 밖으로 나갔다가 다시 들어와야 접근 플래그가 갱신될 수 있다. 기존 동작을 기록한 것이며 이번 정리에서 로직을 바꾸지 않았다.
- 공유 탐정 메시·애니메이션은 기존 `03_Graphics` 에셋을 참조한다. 복사본을 추가하지 않았다.

## 도구와 원본 데이터

`Configure-Controller.py`는 `SourceAssets/Data/DetectiveOffice/ControllerNodeTypes.json`, `Configure-RequestedStart.py`는 같은 폴더의 `PlayerStart.json`을 읽는다. 전자는 UE 5.8 한국어 에디터에서 조회한 노드 식별자이므로 엔진·언어 변경 시 재조회가 필요하다. 임시 `Outputs` 파일은 이 두 설정 스크립트의 필수 입력이 아니다.

대부분의 설정 스크립트는 `Editor-Bridge.py`가 제공하는 `u`와 `out` 문맥에서 실행하는 유지보수 도구다. 현재 에셋은 이미 저장되어 있으므로 프로젝트 실행을 위해 스크립트를 다시 실행할 필요가 없다. `Configure-Controller.py`는 이동 그래프를 재구성하므로 사용 시 마지막에 `Configure-RequestedStart.py`로 이동 기준 방향을 다시 적용한다.

`Inspect-DetectiveOffice.py`, `Organize-DetectiveOffice.py`, `Create-DetectiveOfficePreview.py`는 최초 임포트 단계용이다. 이미 정리된 프로젝트에 전체 재실행하지 않는다. `Audit-Organization.py`는 현재 배치·의존성 검사용이다.

녹화 도구는 `Route-SmoothRecording.py`와 `Run-SmoothRecording.py`다. 기존 E키를 실제 입력할 때까지 동선이 대기한다. 캡처 영역은 당시 2560×1440 디스플레이 기준이므로 새 녹화 전에 확인한다. 최종 영상은 대기 구간을 편집한 1280×720, 30fps, 약 40초 파일이다. 이전 6fps 프레임 캡처, 폐기된 카메라 시안, 해당 녹화에만 맞는 편집 스크립트는 로컬 `Archive`로 분리하고 Git에서 제외했다.

## 정리 및 검증

- Unreal Asset Registry로 자체 BP 4개와 미리보기 맵의 경로·의존성을 확인한다. 제품 BP에서 Sandbox를 직접 참조하는 항목은 없다.
- 외부 팩과 기존 게임 에셋의 이동·이름 변경은 필요하지 않았다. 따라서 새로운 Redirector는 생성하지 않는다.
- 외부 `MS_Video`의 파일 경로와 `MP_Video` 반복 재생, 공급자 조명 서브레벨의 PlayerStart 수정은 기존 기능 확장으로 유지했다. 원본은 `SourceAssets/ExternalAssets/DriveContent/Content.zip`에 로컬 보관한다.
- `.gitignore`는 최종 영상과 선택한 검증 자료만 포함하고, mailbox·로그·API 덤프·과거 시안은 로컬에 남긴다. 영상 폴더에는 최종본 한 개만 보관한다.
- `BP_CH_HUD_Linear`의 기존 자동 저장 복구 변경은 이번 정리에서 수정하거나 되돌리지 않았다. 그 경위는 `Import.md`에 기록돼 있다.
- 명령줄 에디터 검사에서 기존 프로젝트의 `GameFeatureData` Asset Manager 설정 오류가 별도로 출력됐다. 이번 폴더 정리에서 해당 프로젝트 설정을 변경하지 않았다.
