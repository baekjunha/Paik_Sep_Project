# Paik_Sep_Project — VPSync (Unreal Engine 5.7)

Master Sequence에서 샷 구간을 읽어 PC와 iPad 화면에 샷 버튼을 만들고, 선택한 샷만 재생·일시정지·초기화하는 촬영 제어 프로토타입입니다. 촬영 중 캡처한 화면과 iPad 필기를 Shot 이름과 상대 Frame에 묶어 저장하고, 저장된 Review를 다시 불러와 필기와 캡처, 재생 위치를 함께 복원합니다.

포트폴리오에는 "실시간 촬영 제어 시스템"으로 소개하고, 저장소 안에서는 VPSync라고 부릅니다. Unreal Engine 5.7에서 C++(`UReviewSubsystem`, `UVPShotLibrary`)와 Blueprint로 구현했고, 원격 조작은 Remote Control HTTP, Review 저장은 ASP.NET Core + SQL Server LocalDB를 씁니다.

- 포트폴리오: <https://baekjunha.github.io/portfolio/#vpsync>
- Review API 서버(별도 저장소): <https://github.com/baekjunha/VPSyncReviewServer>

<img src="bak/ReviewImages/review_4.png" width="820" alt="Master Sequence의 샷을 재생하며 캡처한 화면">

<sub>`Master_SEQ` 샷을 재생하며 저장한 Review 캡처. 검토는 이 이미지 위에 iPad로 필기를 얹어 Shot·Frame과 함께 남깁니다.</sub>

## 구현한 것

- `Master_SEQ`의 Cinematic Shot Section에서 샷 개수·구간을 읽어 Operator 화면에 샷 버튼 생성 (`UVPShotLibrary::GetMasterShotCount`, `ShotButton`, `WBP_VP_Operator`)
- 선택한 샷의 재생·일시정지·초기화, 현재 샷과 세션 상태 표시 (`BP_VPSessionController`, `E_VPSessionState`, `E_VPShot`)
- PC UMG와 iPad Remote Control 프리셋에서 같은 세션 컨트롤러 조작 (`WBP_VP_Operator`, `RC_VPSyncOperator`)
- 카메라(Focal·Aperture·Focus·VCam)와 조명 파라미터 제어. Sequencer가 키로 소유한 값과 충돌할 때의 제어권 중재 포함
- 화면 캡처와 iPad 필기를 `POST /api/reviews`로 저장, Review ID로 `GET /api/reviews/{id}` 조회해 복원 (`UReviewSubsystem`, `WBP_WebAPI`, `ST_ReviewStroke`)
- 복원 시 `POST /vpsync/active-review`로 `ARCHIVE`/`LIVE` 모드 전환 (게이트웨이 `:30000` → Remote Control `:30010`)
- Rokoko 모션캡처를 FBX로 반입해 IK 리타기팅 후 `SH020` 타임라인에 배치 (`IK_Rokoko`, `RTG_SH020_RokokoToManny`, `A_SH020_Mocap_Manny` 등)
- nDisplay·Switchboard 플러그인 활성화와 nDisplay 구성 예시 (`Content/ExampleConfigs/`)
- Blueprint 그래프·노드·핀·연결을 JSON으로 내보내는 에디터 전용 읽기 전용 플러그인 (`Plugins/BlueprintFlowAnalyzer`)

## 동작

제어 흐름

```text
PC UMG / iPad RC ── 샷 선택·재생 ──> BP_VPSessionController ──> Master_SEQ / SEQ_SH0x0 (Sequencer)
                                            └── 샷·상태 ────> WBP_VP_Operator (PC 표시)
```

Review 저장·복원 흐름

```text
캡처 + iPad 필기 ── POST /api/reviews { shotName, drawingData, frame } ──> Review API (:5000)
GET /api/reviews/{id} ──> UReviewSubsystem ──> WBP_WebAPI (필기·이미지 복원)
POST /vpsync/active-review { mode: ARCHIVE | LIVE } ──> 게이트웨이 (:30000)
```

시스템 구성은 [시스템 컨텍스트 다이어그램](docs/presentation-diagrams/vpsync-system-context.svg)에 정리해 두었습니다.

## 설계 메모

**Review는 이미지 한 장이 아니라 Shot·Frame·필기·PNG의 묶음.** DB에는 `ShotName`, `Frame`, `DrawingData`, `ScreenshotFileName`만 두고 캡처 PNG는 `review_{id}.png` 파일로 분리 보관합니다. 검토 1건은 그때 그 프레임의 증거라서 DB에 바이트로 넣고 덮어쓰는 구조를 피했습니다. 복원은 저장된 상대 Frame에 샷 시작 프레임을 더해 Sequencer 재생 위치를 계산하는 방식이라, 샷 배치가 바뀌어도 같은 샷 안의 위치를 찾습니다.

**HTTP 200인데 화면이 바뀌지 않던 문제.** Remote Object Call(`/remote/object/call`)이 PIE가 아니라 Editor World의 같은 이름 Actor로 전달되고 있었습니다. PIE는 편집 중 레벨의 복제 세계라 Object Path와 생명주기가 다릅니다. `GetPIEWorlds → GetAllActorsOfClass`로 대상을 찾아 정확히 1개일 때만 호출하도록 바꾸고, 성공 판정도 "HTTP 응답"과 "Unreal 함수 실행·상태 변화" 두 단계로 나눴습니다. 다이어그램: [Editor World / PIE World 라우팅](docs/presentation-diagrams/vpsync-world-routing.svg)

**카메라 값이 되돌아오던 문제.** Sequencer가 키로 소유한 Focal을 Remote Control로 Set하면 다음 프레임에 값이 원래대로 돌아갑니다. 값 전달 실패가 아니라 소유권 충돌이라, 해당 트랙을 잠시 Mute하고 활성 카메라 컴포넌트에 적용한 뒤 해제하는 순서로 처리했습니다. Target·LastApplied·Actual·Ownership을 다른 상태로 분리해 두었고, Focal에서만 사용자 확인까지 받았습니다. Aperture·Manual Focus·Light는 같은 수준의 확인이 없어 확장 대상으로 남겨 두었습니다. 다이어그램: [제어권 중재](docs/presentation-diagrams/vpsync-control-ownership.svg)

## 범위와 한계

- 단일 PC 로컬 프로토타입입니다. Review 저장·복원에는 Review API(`:5000`)와 ReviewPad 게이트웨이(`:30000`)가 실행 중이어야 하고, 다른 기기로 옮기려면 DB·이미지·게이트웨이 설정을 함께 옮겨야 합니다.
- nDisplay는 구성 예시까지입니다. 실제 LED 월 캘리브레이션, 클러스터 운영, Take/Timecode·젠록은 검증하지 않았습니다.
- 카메라 트래킹(Live Link)과 ICVFX 환경 세팅은 이 저장소에 포함되어 있지 않습니다. [포트폴리오 02. 카메라 트래킹](https://baekjunha.github.io/portfolio/#vp-shoot)에서 다룹니다.
- 검증 기록은 날짜가 지정된 개별 시연 기준이고, 최신 커밋에서 전체 기능을 자동 재검증한 것은 아닙니다. `git_status.txt`는 작업 PC의 로컬 변경 스냅샷이라 저장소 내용과 다를 수 있습니다.
- 학습·포트폴리오용으로 만든 프로토타입입니다. 상용 파이프라인 수준의 예외 처리와 시퀀스 버전 마이그레이션은 범위 밖입니다.
- `docs/superpowers/`의 컴포넌트 분리안은 계획 문서입니다. 현재 구현은 `BP_VPSessionController` 중심 구성입니다.

## 제작 범위

직접 만든 것은 장면 구성, Shot·애니메이션 배치, Blueprint 제어 로직(`BP_VPSessionController`, `RC_VPSyncOperator`, `WBP_VP_Operator`, `WBP_WebAPI`, `ShotButton`), C++ 모듈(`ReviewSubsystem`, `VPShotLibrary`), ReviewPad 게이트웨이 프로토타입, Blueprint Flow Analyzer 플러그인, 문서와 다이어그램입니다.

외부 에셋은 각 제공자의 라이선스를 따르며 직접 제작 범위에 포함되지 않습니다.

- Epic Games Fab: Game Animation Sample(UEFN Mannequin·샘플 애니메이션), Soul: City(환경 메시·소품)
- `Samples/PixelStreaming/`: Epic Games가 제공하는 Pixel Streaming 웹 서버 샘플 코드
- `Content/ExampleConfigs/`: nDisplay 구성 예시용 샘플 설정

<details>
<summary>실행 방법</summary>

요구 사항

- Unreal Engine 5.7 (Windows DX12 기준, Linux 타깃 설정 포함)
- Git LFS — `*.uasset`, `*.umap`은 LFS로 추적됩니다
- Review 저장·복원을 쓰려면 [VPSyncReviewServer](https://github.com/baekjunha/VPSyncReviewServer)가 `http://localhost:5000`에서 실행 중이어야 합니다
- ReviewPad 게이트웨이(`bak/App.ts`)를 쓰는 경우 `http://127.0.0.1:30000`, Unreal Remote Control Web Interface는 `:30010`

```bash
git lfs install
git clone https://github.com/baekjunha/Paik_Sep_Project.git
cd Paik_Sep_Project
git lfs pull
```

`Paik_Sep_Project.uproject`를 Unreal Engine 5.7로 엽니다. 기본 맵은 `/Game/Junha_Made/Maps/Paik_Map/LV_SC01`입니다. Review API 서버를 `:5000`에 띄운 뒤 PIE로 실행하면 Operator 화면에서 샷을 선택·재생하고 ReviewPad 흐름을 확인할 수 있습니다. 서버의 캡처 폴더와 DB 경로는 Review API 저장소의 `appsettings` 설정을 따릅니다.

문제가 생기면 확인할 것

- Operator 화면에 샷 버튼이 없으면 `Master_SEQ`의 Shot Track에 Section이 있는지
- Review 저장이 실패하면 Review API(`:5000`) 응답과 SQL Server LocalDB 상태
- iPad 필기가 반영되지 않으면 게이트웨이(`:30000`)와 Remote Control Web Interface(`:30010`) 포트

</details>

<details>
<summary>저장소 구조 · Review API · DB 백업</summary>

```text
Paik_Sep_Project.uproject      프로젝트 설정 (플러그인 목록 포함)
Config/                        프로젝트 설정 (기본 맵: /Game/Junha_Made/Maps/Paik_Map/LV_SC01)
Source/Paik_Sep_Project/       C++ 모듈 (ReviewSubsystem, VPShotLibrary)
Plugins/BlueprintFlowAnalyzer/ Blueprint 그래프 JSON 추출 (에디터 전용, 읽기 전용)
Content/Junha_Made/            직접 제작한 에셋
  ├─ Blueprints/               BP_VPSessionController, RC_VPSyncOperator, ShotButton, WBP_VP_Operator, WBP_WebAPI
  ├─ Maps/                     Main, Paik_Map/LV_SC01 (기본 맵)
  ├─ Sequence/                 Master_SEQ, SEQ_SH010 ~ SEQ_SH070
  ├─ Enum/ · Struct/           E_VPSessionState, E_VPShot, ST_ReviewStroke, ST_VPShotData
  └─ animation/                IK Retarget · 모션캡처 · 캐릭터 애니메이션 에셋
Content/ExampleConfigs/        nDisplay 구성 예시 (NDC_*, EasyBlend)
Content/Movies/ · VCamPhotos/ · Weapons/   촬영 미디어·VCam 캡처·소품 에셋
bak/                           ReviewPad 게이트웨이 프로토타입(Node/Express), Review DB 백업(.bak), 백업 이미지
docs/                          발표용 다이어그램 · 증빙 캡처 · 설계/작업 계획 문서
Samples/PixelStreaming/        Epic Games Pixel Streaming 웹 서버 샘플 (외부 제공 코드)
```

`UReviewSubsystem`은 `UGameInstanceSubsystem`이고 `AddReview`(`POST /api/reviews`), `GetReview`(`GET /api/reviews/{id}`), `NotifyActiveReview`/`ReturnToLive`(`POST /vpsync/active-review`)를 제공합니다. `FReviewRecord`는 `Id`, `ShotName`, `DrawingData`, `CreatedAt`, `Frame`, `ScreenshotFileName`을 가집니다. `UVPShotLibrary::GetMasterShotCount(ULevelSequence*)`는 Master Sequence의 Cinematic Shot Track에서 Shot Section 개수를 돌려줍니다.

Review API 저장소의 서버는 메타데이터를 SQL Server LocalDB에 넣고, 캡처 PNG는 DB에 바이트로 저장하지 않고 지정된 폴더에 `review_{ID}.png`로 보관합니다. 경로는 `/api/reviews`(GET·POST), `/api/reviews/{id}`(GET·PUT·DELETE), `/api/reviews/{id}/image`(GET)입니다.

`bak/Database/VPSyncReviewDb_2026-11-19.bak`는 2026-11-19 기준 Review 11건의 LocalDB 백업이고, 대응 이미지는 `bak/ReviewImages/review_1.png` ~ `review_11.png`입니다. 복원 절차와 SHA-256은 [`bak/Database/README.md`](bak/Database/README.md)에 있습니다. `bak/`의 게이트웨이 코드와 DB 백업은 참고용이며 최신 서버 코드는 Review API 저장소에 있습니다.

Blueprint Flow Analyzer는 `UnrealEditor-Cmd.exe Paik_Sep_Project.uproject -BPAnalyzerRun`으로 실행하고, 결과는 `Saved/BlueprintFlowAnalyzer/analysis.json`과 `report.json`에 남습니다. `/Game` 아래 모든 Blueprint와 `LV_SC01`의 Level Script Blueprint를 대상으로 합니다.

발표용 다이어그램은 `docs/presentation-diagrams/`, 그에 대응하는 캡처 증빙은 `docs/presentation-evidence/`에 있습니다. `docs/superpowers/specs/`와 `docs/superpowers/plans/`에는 LV_SC01 Blueprint 감사(2026-11-02)와 VPSync 아키텍처 리팩터링(2026-11-06) 설계·작업 계획 문서가 있습니다.

</details>

<details>
<summary>English</summary>

## Paik_Sep_Project — VPSync (Unreal Engine 5.7)

A prototype that reads shot sections from a Master Sequence, builds shot buttons for a PC/iPad operator UI, and plays, pauses and resets the selected shot. During a shoot it stores a captured frame together with iPad annotations keyed by shot name and relative frame, and restores the annotations, the capture and the playback position later.

Introduced as the *real-time shot control system* on the portfolio, and called VPSync inside the repository. Built in Unreal Engine 5.7 with C++ (`UReviewSubsystem`, `UVPShotLibrary`) and Blueprint; remote operation goes through the Remote Control HTTP API and reviews are stored by an ASP.NET Core service on SQL Server LocalDB.

- Portfolio: <https://baekjunha.github.io/portfolio/#vpsync>
- Review API server (separate repository): <https://github.com/baekjunha/VPSyncReviewServer>

What is implemented

- Shot list built from Cinematic Shot Sections of `Master_SEQ` (`UVPShotLibrary::GetMasterShotCount`, `ShotButton`, `WBP_VP_Operator`)
- Play, pause and reset of the selected shot with shot and session state display (`BP_VPSessionController`, `E_VPSessionState`, `E_VPShot`)
- PC UMG and an iPad Remote Control preset driving the same session controller (`WBP_VP_Operator`, `RC_VPSyncOperator`)
- Camera (focal, aperture, focus, VCam) and light parameters, including arbitration against values owned by Sequencer keys
- Review save through `POST /api/reviews` and restore through `GET /api/reviews/{id}` (`UReviewSubsystem`, `WBP_WebAPI`, `ST_ReviewStroke`)
- `ARCHIVE` / `LIVE` switching via `POST /vpsync/active-review` (gateway `:30000` to Remote Control `:30010`)
- Rokoko motion capture imported as FBX, retargeted with IK and placed on the `SH020` timeline (`IK_Rokoko`, `RTG_SH020_RokokoToManny`, `A_SH020_Mocap_Manny`)
- nDisplay and Switchboard plugins enabled, with sample nDisplay configuration assets in `Content/ExampleConfigs/`
- Editor-only, read-only plugin exporting Blueprint graphs, nodes, pins and links to JSON (`Plugins/BlueprintFlowAnalyzer`)

Design notes

- A review is not a single image: the database holds `ShotName`, `Frame`, `DrawingData` and `ScreenshotFileName`, while the capture stays an immutable `review_{id}.png` file. Restoring computes the playback position from the shot start frame plus the stored relative frame.
- Remote Object Calls were landing on the Editor World actor instead of the PIE duplicate, so the response was 200 while the running scene did not change. The router resolves `GetPIEWorlds → GetAllActorsOfClass` and calls only when exactly one match exists; success is judged by the HTTP response and by actual function execution.
- A focal value set through Remote Control while Sequencer owns the keyed track snapped back on the next frame. The track is muted briefly, the value is applied to the active camera component, then released. Verified for focal length only; aperture, manual focus and light remain extension targets.

Scope and limitations

- Single-PC local prototype. The Review API (`:5000`) and the review gateway (`:30000`) must be running; moving to another machine means moving the database, images and gateway configuration.
- nDisplay is included as sample configuration only. No LED wall calibration, cluster operation, take/timecode or genlock was validated.
- Camera tracking (Live Link) and ICVFX environment setup are covered on the portfolio, not in this repository.
- Verification records refer to dated individual demos; the latest commit has not been re-verified end to end.
- The component split described under `docs/superpowers/` is a plan; the current implementation is centred on `BP_VPSessionController`.

Requirements: Unreal Engine 5.7 (Windows DX12; Linux targets configured), Git LFS, and the Review API server on `http://localhost:5000`. Clone with `git lfs install && git clone … && git lfs pull`, open `Paik_Sep_Project.uproject` (default map `/Game/Junha_Made/Maps/Paik_Map/LV_SC01`) and run PIE.

Third-party assets: Epic Games Fab *Game Animation Sample* and *Soul: City*, the Pixel Streaming web-server sample provided by Epic Games, and sample nDisplay configurations. Each follows its own license and is not part of the original work.

</details>
