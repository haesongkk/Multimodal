# DetectiveOffice 도입 기록

- 원본: https://drive.google.com/file/d/1-ySCICwCByuRLQO1dearl9ZSPnQ91I5E/view
- 파일: Content.zip, 2,673,602,698 bytes
- 도입일: 2026-12-04
- 엔진: Unreal Engine 5.8
- 원본 보관: `SourceAssets/ExternalAssets/DriveContent/Content.zip` (대용량 로컬 파일, Git 제외)
- 외부 에셋: `Content/ExternalAssets/DetectiveOffice/`

원본 ZIP의 macOS 메타데이터를 제외한 390개 Unreal 패키지를 추출했고, 기존 파일과 충돌이 없음을 확인했다. Unreal AssetTools의 batch rename으로 이동했으며 공급자 내부 폴더와 에셋 이름을 유지했다. 원본 루트 맵들은 제품 폴더의 `Maps` 아래에, `movie` 및 `BlankDefault`는 제품 폴더 내부에 함께 배치했다. 기존 프로젝트 콘텐츠와 기본 실행 설정은 변경하지 않았다.

## 원본 맵

- `/Game/ExternalAssets/DetectiveOffice/Maps/Team_eun_DetectiveOffice`
- `/Game/ExternalAssets/DetectiveOffice/Maps/Main`
- `/Game/ExternalAssets/DetectiveOffice/Levels/SL_DetectiveOffice_lighting`
- `/Game/ExternalAssets/DetectiveOffice/BlankDefault/Levels/Blank_Empty`

## 검증과 제한

- 실행용 테스트 맵: `/Game/Multimodal/90_Sandbox/Maps/DetectiveOffice/LV_DetectiveOffice_Preview`.
- 테스트 맵은 원본을 SaveMap으로 별도 저장하고 `GameModeBase`를 지정했다. 기본 프로젝트 GameMode는 바꾸지 않았다.
- 저장된 테스트 맵을 다시 열어 DX12/SM6 PIE 실행을 확인했다. `DefaultPawn` 생성, 런타임 액터 390개 확인. 화면을 클릭한 뒤 WASD/마우스로 둘러보고 Esc로 종료한다.
- 실행 증거: `Outputs/DetectiveOfficeImport/runtime.json`, `DetectiveOffice_Play.png`.

- ZIP 추출 시 CRC 검증 통과.
- 390개 에셋 로딩 및 저장 완료.
- Blueprint/Widget Blueprint 29개 컴파일: 모두 `BS_UP_TO_DATE`.
- 이동 후 이전 패키지 경로를 참조하는 항목: 0개.
- 사무실 맵 로딩 확인: 액터 370개.
- 영상 소스 `movie/MS_Video`는 `./movie/qest.mp4`를 참조하지만, 원본 ZIP에는 MP4가 없다. 영상 콘텐츠의 재생은 원본 영상이 추가로 필요하다.
- `SM_carpet_11`에 원본부터 없던 `SceneImport_Carpet` 임포트 메타데이터 참조가 있다.
- 부가 빈 템플릿 맵 `Blank_Empty`는 현재 프로젝트에 없는 SunSky 클래스에 대한 로딩 경고를 발생시켰다. 주 사무실 맵의 검증과 구분한다. 수정 전 원본은 ZIP에 보존되어 있다.
- 테스트 맵을 `duplicate_asset`으로 만든 직후 로딩하면 World 정리 오류가 발생해 에디터가 종료됐다. 테스트 맵 생성은 `EditorLoadingAndSavingUtils.save_map` 방식으로 변경했다.
- 재시작 중 SDK 검사 보조 프로세스가 오류 상태로 남아 초기화를 막았고, 이번 실행에서 생성된 해당 프로세스만 종료해 해소했다. 최종 실행은 프로젝트 기본 DX12를 사용한다.
- 종료 당시 저장되지 않았던 기존 `BP_CH_HUD_Linear`는 Unreal의 복구 창에서 최신 자동 저장본(`Auto3`, 2026-12-04 10:14:32 KST)으로 복원했다. 복원된 파일과 Auto3의 SHA-256 일치를 확인했다. 복원 전 디스크 파일 및 자동 저장본들은 `Saved/DetectiveOfficeRecovery/`에 보관했다. 자동 저장 시점 이후의 미저장 변경까지 복구됐다고 보장하지는 않는다.

검증 데이터: `Outputs/DetectiveOfficeImport/`의 `source_manifest.json`, `inspection.json`, `moves.json`, `compile.json`, `references_after_move.json`, `map_inspection.json`.

## 2026-12-04 영상 및 기존 탐정 연결

- 실행 맵: `/Game/Multimodal/90_Sandbox/Maps/DetectiveOffice/LV_DetectiveOffice_Preview`.
- 제공된 `KakaoTalk_20261204_171957370.mp4`를 `Content/Movies/DetectiveOffice/qest.mp4`에 복사. Unreal 미디어 패키징 경로 예외를 적용했고 원본은 보존했다.
- 외부 `MS_Video` 경로를 `./Movies/DetectiveOffice/qest.mp4`로 교정. `MP_Video` 반복 재생을 켰다. 기존 레벨의 재생 로직과 화면 머티리얼을 유지했다.
- `BP_DetectiveOfficeMonitorAudio`의 MediaSoundComponent를 같은 플레이어에 연결했다. 오디오 트랙은 AAC stereo; 실제 스피커 청취는 미검증.
- 기존 Harmony 탐정 Blueprint를 사무실용 `BP_DetectiveOfficePlayer`로 복제하고, 탐정 메시와 애니메이션 로직을 재사용했다. 집 전용 카메라 갱신 대신 SpringArm 카메라를 연결했다.
- 전용 GameMode와 PlayerController를 미리보기 맵에 지정했다. WASD 이동, 마우스 시점. 기존 집 플레이어/HUD는 변경하지 않았다.
- 검증: 관련 Blueprint 컴파일 성공, PIE에서 실제 탐정 Pawn 생성, 카메라 SpringArm 연결, 이동 입력에 의한 약 141.5cm 위치 변화, MediaPlayer 재생 및 반복 상태 확인. 실제 모니터 영상과 탐정 화면은 `Outputs/DetectiveOfficeIntegration/VideoPlaying.png`, `PlayFinal.png`.
- 패키지 빌드 및 사용자 키보드의 연속 입력 테스트는 수행하지 않았다.

## WASD 입력 수정

초기 자동 생성 DSL이 한국어 에디터의 이벤트 노드 이름을 해석하지 못해 입력 그래프가 비어 있었음. 컴파일 성공과 직접 AddMovementInput 호출만으로 실제 키보드 작동을 판단한 검증 누락을 교정함.

`Configure-Controller.py`에서 노드를 직접 생성하고 핀 연결 결과를 assert로 검증하도록 변경. W/S/D/A 키 값을 문자열 그대로 저장하고 IsInputKeyDown → Boolean-to-Float → AddMovementInput으로 연결. BeginPlay 입력 모드, Tick 이동 및 마우스 회전을 연결하고 컴파일·저장 완료. 사용자 실제 키 입력 검증은 진행 중.

## 모니터를 보는 시작 위치

원본 lighting 서브레벨의 `PlayerStart2`가 기존 (1298.44, 278.32, 113.51), Yaw 0으로 지정돼 있었으나 모니터 뒤쪽을 향한 배치였다. 요청에 따라 같은 시작 액터를 (1330, 680, 120), Yaw -112.7로 조정했다. 공유 lighting 서브레벨에 저장되므로 이를 참조하는 맵에도 적용된다. 사무실 탐정 SpringArm의 socket_offset=(0,110,45)로 조정해 모자가 모니터를 가리지 않도록 했다. PIE 재시작으로 초기 화면에서 영상이 보임을 확인: `Outputs/DetectiveOfficeIntegration/StartView.png`.

## 모니터 영상 평면 정렬

`LV_DetectiveOffice_Preview`의 Plane4를 모니터 메시의 실제 화면 사각형에 맞춤. 메시 로컬 화면 중심 (-7.7775,-11.733,8.843), 크기 약 69.617 x 41.770cm를 기준으로 적용했다. 영상 표면은 화면 앞 0.03cm에 두어 겹침 깜박임을 방지하고, 크기를 69.64 x 41.79cm로 맞췄다. 최종 월드 위치 (1244.372862,467.124246,148.843), 회전 Pitch90/Yaw-80/Roll0, 스케일 (0.4179,0.6964,1). 원본 메시/텍스처는 수정하지 않았다. 확대 정면 및 좌우 사선에서 파란 화면 노출이 없는 것을 검증했다: ScreenFitClose.png, ScreenFitRight.png, ScreenFitLeft.png.

## 사무실 고정 카메라

사용자 요청으로 플레이어 추적 카메라를 사용하지 않고 미리보기 맵의 `DetectiveOfficeFixedCamera` CameraActor를 Player0 자동 활성 카메라로 지정했다. 위치 (1380,680,250), 시선 대상 (1200,280,100), FOV95, 16:9. 모니터·탐정보드·정면 문과 플레이어 전신이 한 화면에 들어온다. 마우스 Yaw/Pitch 입력 노드를 제거하여 카메라와 이동 기준 방향을 고정했다. PlayerStart2는 (1390,340,120), 방향은 카메라 yaw에 맞췄다.

PIE에서 실제 ViewTarget이 CameraActor임을 확인했고, 플레이어를 약 200cm 이동시켜도 카메라 위치가 동일함을 검증했다. 증거: FixedCamera.png, FixedCameraMoved.png, fixed_camera_motion.json. 이 검증은 이동 중 카메라 고정 여부에 대한 테스트이며 실제 키보드 연속 입력 확인을 대체하지 않는다.

## 고정 카메라 구도 개선

기둥이 오른쪽을 가리고 전경 책상이 과장되던 구도를 수정했다. 최종 고정 카메라 위치 (1270,780,260), 시선 대상 (1190,280,105), FOV75. 이전 FOV95에서 광각 왜곡을 줄이고 중앙 쪽으로 이동했다. 시작 위치는 유지하고 시작 yaw만 새 카메라 방향에 맞췄다. 저장 후 PIE 재시작으로 검증: CameraRefinedFinal.png, camera_refined_verified.json.

## 이동 공간 중심의 높은 시점

사용자 요청으로 고정 카메라 높이를 260→340cm로 올리고 시선 대상을 (1200,250,50)으로 내려 pitch를 약 -29도로 변경했다. 최종 위치 (1230,780,340), FOV78. 모니터·보드·문을 유지하며 책상 주변 바닥을 더 드러내도록 했다. 플레이어 시작 위치는 유지하고 yaw만 새 카메라에 맞췄다. 런타임 구도 확인: CameraHigh.png.

## 직전 구도 복원 및 왼쪽 미세 회전

사용자가 지정한 직전 이미지 기준으로 카메라 위치 (1270,780,260), FOV75, 기존 pitch로 복원하고 yaw만 왼쪽으로 3도 회전했다. 오른쪽 아래 표시된 녹색 기둥/벽 끝부분이 프레임 밖으로 빠졌음을 PIE에서 확인했다. 최종 검증 이미지: CameraLeftAdjusted.png. 고정 카메라 및 플레이어 시작 위치 유지, 시작 yaw는 카메라 방향에 맞춤.

## 천장 조명 프레임 제외

카메라 방향·화각은 유지하고 높이만 260→240cm로 20cm 낮췄다. 표시된 천장 조명 본체가 프레임 위로 빠진 것을 실제 PIE 화면에서 확인했다. 고정 카메라 최종 위치 (1270,780,240). 검증 이미지 CameraLowered.png.

## 책상 하단까지 프레임에 포함

카메라를 약 10cm 뒤로 이동한 (1272,790,240)으로 조정하고 기존 pitch에서 2도 더 아래를 보도록 했다. FOV77, 기존 기준 yaw 왼쪽 4.5도. 책상 하단에 여백을 만들면서 천장 조명 및 오른쪽 녹색 기둥이 보이지 않는 구도를 PIE에서 확인했다. 최종 이미지 FullDesk.png.

## 이미지 기준 플레이어 시작점

사용자가 화면에서 직접 맞춘 PIE 플레이어 위치/방향을 읽어 PlayerStart2에 반영했다. 위치 (1116.022817,542.654102,115.301524), 캐릭터 Yaw39.221561. 책상 왼쪽 앞에 서서 얼굴이 카메라 쪽으로 보인다. 컨트롤러 BeginPlay에 MakeRotator→SetControlRotation을 연결해 이동 기준 yaw=-103.590279를 유지했다. 컴파일 정상, PIE 재시작 후 위치/캐릭터 방향/컨트롤 방향 확인. RequestedStart.png 및 requested_start_verified.json. 카메라 설정 스크립트가 이 시작점을 덮어쓰지 않도록 시작점 갱신을 제거했다.

## 플레이 영상 녹화

Outputs/DetectiveOfficeRecording/DetectiveOffice_Playthrough.mp4: 약 19초, 1280x720, 게임 마스터 오디오 포함. PIE에서 실제 이동 입력으로 모니터 확인 → 보드 확인 → 문 방향 이동을 녹화했다. 타임스탬프 기반 프레임 캡처를 30fps MP4로 인코딩했으며 실제 캡처 속도는 약 6fps다. 녹화용 이동 속도는 런타임에만 적용하고 종료 후 270으로 복원했다. 스크립트: Build/Tools/DetectiveOffice/Record-Playthrough.py 및 Encode-Playthrough.py.

## 기존 E 상호작용 플레이 녹화

기존 레벨 블루프린트의 E 입력 → WBP_Video / WBP_BigData 확인 창을 그대로 사용했다. 잘못 추가했던 OfficeMonitorInspectCamera / OfficeBoardInspectCamera 및 컨트롤러 E 카메라 전환 노드는 제거했다. 시작점이 모니터 TriggerVolume2와 이미 겹쳐 초기 IsNearMonitor가 false인 경우 구역 밖으로 나갔다가 진입하면 기존 이벤트가 정상 작동한다. UI·트리거 로직은 변경하지 않았다.

최종 영상: Outputs/DetectiveOfficeRecording/DetectiveOffice_Playthrough_E_30fps.mp4 (1280x720, 30fps 출력, 약 40초, 게임 오디오 포함). GPU Desktop Duplication으로 실제 약 27fps 플레이를 캡처했다. 실제 E키로 두 창을 열고 닫았으며, 이동은 런타임 AddMovementInput으로 수행했다. 도구 대기 구간을 잘랐고 오른쪽 아래 에디터 알림만 동일 시점의 깨끗한 정적 배경으로 가렸다. 게임 상호작용 UI는 원본 그대로다.

## 카메라 시선 소폭 상향

책상 오른쪽 아래가 화면 하단에 자연스럽게 걸치도록 고정 카메라 pitch를 -19.019695→-17.519695로 1.5도 올렸다. 위치 (1272,790,240), yaw -103.590277, FOV77 유지. 에디터 맵과 현재 PIE 카메라에 반영 및 저장했고 CameraSlightlyUp.png로 구도를 확인했다. Configure-FixedCamera.py도 같은 설정으로 갱신했다.

사용자 요청으로 위 1.5도 상향을 취소하고 pitch -19.019695의 직전 구도로 복원·저장했다.
