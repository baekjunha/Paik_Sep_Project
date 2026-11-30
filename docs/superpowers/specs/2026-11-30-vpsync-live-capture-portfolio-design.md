# VPSync 지원용 확장 기획 — Live Capture & Review
작성: 2026-11-30. 상태: 제안 / 미구현. 사용자가 UE에서 직접 구현하며 AI는 조사·설계 초안·설명·리뷰를 지원한다.

## 목적과 결과물

스튜디오미르CGI Unreal 엔진 아티스트 지원용으로, 기존 VPSync의 Shot 운영·리뷰에 실제 라이브 캐릭터 입력과 Take 녹화를 연결한다. 영상 속 누끼 인물을 합성하는 것이 아니라, 연기자의 움직임·표정 데이터로 3D 캐릭터를 움직이는 데모다.

최종 콘셉트는 **한 캐릭터의 20~30초 인사·대사·팔 동작을 실시간 미리보기하고, Take를 녹화해 Shot·Frame에 붙은 리뷰와 함께 재확인하는 작은 캐릭터 촬영 환경**이다. 긴 공연이나 새 미디어아트 작품을 제작할 필요가 없다.

- 빠른 1차: 기존 마네킹 + Rokoko 바디 라이브 + 10~20초 Take 2개 + 기존 리뷰 연결.
- 보강 2차: MetaHuman 한 명 + 웹캠 얼굴 + 바디/얼굴 동시 적용 + 구도/조명/짧은 보정.
- 제출물: 결과 영상 60~90초, 실제 라이브 입력·녹화·소스 OFF 재생·리뷰 복원 증거, 기술 사례 2개, 역할·에셋 출처·AI 활용 명시.
- 현재 기존 콘텐츠로도 지원 자료 정리를 시작한다. 모든 추가 기능이 끝날 때까지 제출을 무기한 미루지 않는다.

## 근거와 현재 자산

상세 근거는 [Notion 검토 보고서](../../research/2026-11-30-vpsync-notion-audit.md)에 있다.

| 기존 성과 | 이번 활용 |
| --- | --- |
| 실제 Rokoko FBX → IK Retarget → SH020 | 기존 Source/Target·골반/체인 진단 경험 재사용. 라이브 수신은 별도 확인 |
| Master Section 기반 Shot 선택·구간 재생 | 녹화 Take를 고유 Sequence Shot으로 등록하고 기존 UI 사용 |
| 활성 카메라·Focal 제어권 | 기존 카메라 운용 재사용. Live/Recorded 캐릭터 쓰기 충돌은 별도로 검증 |
| ReviewSubsystem·ASP.NET·LocalDB·PNG·필기 | 기존 저장/조회 계약 유지, 녹화 결과를 리뷰하는 데 사용 |
| VCam 실제 입력·Bookmark | 선택적 구도 탐색에 활용. 이번 필수 범위에 새 VCam 녹화 포함 안 함 |

해당 공고는 실시간 콘텐츠 제작과 라이브 환경 구축·운영, Blueprint/Live Link, 모캡, 조명·셰이딩·이펙트 이해를 평가한다. 이 평가는 사용자 제공 공고 이미지의 문구를 기준으로 한다. 공고 웹 페이지에는 기간 **2026-11-25~2027-01-23, 채용 시 마감**이 기재되어 있다. [공고](https://m.jobkorea.co.kr/Recruit/GI_Read/50432165?sc=640)

공식 구현 근거:
- [Rokoko UE5.7 스트리밍](https://support.rokoko.com/hc/en-us/articles/44005308291473-Unreal-Engine-5-7-Livestream-to-Custom-Characters-and-Metahumans): 라이브 스트리밍용 Studio 플랜·호환 플러그인 확인이 선행 조건이다. 수트 보유만으로 사용 가능하다고 단정하지 않는다.
- [Epic 실시간 얼굴](https://dev.epicgames.com/documentation/en-us/metahuman/realtime-animation?application_version=5.7): UE5.6 이상에서 mono camera/웹캠을 Live Link 소스로 사용 가능. 한 PC에서는 UE Live Link 패널에서 시작한다.
- [Epic Take Recorder](https://dev.epicgames.com/documentation/en-us/unreal-engine/take-recorder-in-unreal-engine?application_version=5.7): 실시간 Actor·Live Link 등을 기록하는 기본 도구를 사용한다. 라이브가 보인 것과 녹화 Take가 독립 재생되는 것은 별개다.
- [MetaHuman 준비](https://dev.epicgames.com/documentation/en-us/metahuman/getting-started-with-metahuman-creator?application_version=5.7), [Assembly](https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.7): Core Data·리깅/조립 가능 여부 확인 후 UE Optimized 캐릭터로 시작한다. 플러그인 Enabled만으로 준비 완료가 아니다.

공식 문서가 전체 조합의 성공을 보증하지는 않는다. Rokoko 가이드의 얼굴 예시는 모바일이므로, 웹캠 얼굴과 Rokoko 몸의 동시 적용은 작은 별도 실험으로 확인한다.

## 구조와 데이터 계약

흐름: Rokoko Studio → 호환 UE 플러그인/Live Link → 캐릭터 바디 → Take Recorder → 저장된 Take → Master Shot → 기존 ReviewPad.
얼굴 보강: USB 웹캠 → UE MetaHuman Video Source → 얼굴. 머리/목 회전은 바디가 담당하고 얼굴 입력은 중복 회전을 주지 않도록 실제 설정과 포즈를 확인한다.

기록 모드와 리뷰 모드의 의미는 다음 두 개로 제한한다.
- LivePreview: 실제 입력을 받아 캐릭터를 미리보고 Take Recorder로 수동 녹화.
- RecordedReview: 라이브 입력을 중단하고 저장된 Take로 재생·Seek·리뷰. 기존 PNG의 ARCHIVE/LIVE 상태와 이 캐릭터 입력 모드를 같은 변수로 혼동하지 않는다.

최소 Take 매핑:
- 실제 새 Shot Sequence 이름을 `SEQ_CAP_T001`, `SEQ_CAP_T002`로 고유하게 만든다. 기존 RestoreReviewPosition이 찾는 이름과 CapturedShotName이 이 동일한 Sequence 이름인지 먼저 확인한다.
- 각 Shot에 녹화 Take 하나를 연결하고 별도 리뷰용 카메라를 직접 배치/바인딩한다. 필요하면 Take를 Subsequence로 참조하되, 카메라까지 중첩해 기존 활성 카메라/트랙 조회를 깨지 않게 한다.
- 이 두 Sequence만 Master에 각각 한 번 사용한다. 표시 순서 SHOT 1/2를 Take ID로 사용하지 않는다.
- 테스트는 Master·Shot·Take display rate 30fps, play rate 1, 재생 구간에 의도치 않은 time offset 없음으로 제한한다. Take 원본 범위·시작 offset은 실측하여 `takes.md`에 기록한다.
- 리뷰의 Frame은 기존대로 **Shot 상대 Frame**이다. 외부 소스 Timecode/Genlock 동기와 동일하다고 설명하지 않는다.
- `takes.md`는 사람이 읽는 촬영 기록이며 앱에서 읽는 새 DB나 서비스가 아니다. Take ID, 원본 Asset 경로, Shot Asset 경로, fps, 시작 offset, 리뷰 카메라, 관련 Review ID, 실제 사용 모드를 기록한다.
- 리뷰가 붙은 원본 Take와 Shot은 수정·덮어쓰기하지 않는다. 보정 결과는 `SEQ_CAP_T001_R01`처럼 새 이름으로 저장한다. 최초에는 수동 전후 비교만 하고 승인/Revision 시스템은 만들지 않는다.

현재 FReviewRecord의 Id/ShotName/DrawingData/CreatedAt/Frame/ScreenshotFileName 및 기존 API·서버 포트·파서를 유지한다. Take 선택이 기존 Shot 경로로 연결되지 않는 구체적인 문제가 생기면 그 지점만 작은 BP 어댑터로 연결하고, 즉시 DB/Subsystem을 전면 수정하지 않는다.

## 작업 범위

- Windows / Unreal Engine 5.7 / Editor·단일 PIE World·단일 Session Controller 기준.
- 기존 SH010/020/030, Master 및 리뷰 경로를 보존한다. 새 영역은 `/Game/VPSyncCapture/`; MetaHuman 생성 에셋은 엔진의 기본 생성 위치를 유지한다.
- 새 C++ Subsystem·UDP 통신·웹앱·DB Migration·범용 자동 UI는 기본 범위에 넣지 않는다.
- 1캐릭터·바디 입력 1개·얼굴 입력 1개·대표 리뷰 카메라 1개로 제한한다. 전신/상반신 보조 구도는 결과 영상용으로 추가할 수 있다.
- nDisplay, 2-PC, LED, OptiTrack, Composure/그린스크린, CONTACT 입력, OBS 방송 송출은 이번 필수 범위에서 제외한다.
- 수트·웹캠 외 장갑/트래커의 현재 가용성은 확인되지 않았다. 손가락 캡처·OptiTrack 운영 경험을 주장하지 않는다.
- 장비의 기존 네트워크·펌웨어·권한 설정을 임의 변경하거나 유료 플랜을 구매하지 않는다. 호환 조건이 없으면 먼저 확인 결과를 기록한다.
- 기본 자산과 GPT 도움을 포함한 본인 작업·외부 에셋·기본 플러그인의 기여를 구분한다.

## 검증과 제출 기준

1. 현재 기존 VPSync 기준선을 실제로 실행해 기록하고, 신규 Shot 추가 후에도 SH010/020/030 재생·카메라·리뷰 회귀를 확인한다.
2. 연기자와 UE 캐릭터가 함께 보이는 실제 라이브 동작 10~20초를 기록한다. 녹화 파일 재생을 라이브 몸 입력으로 표현하지 않는다.
3. Take 2개를 저장하고 라이브 송신을 끈 상태에서 재생·중간 Seek·재시작 후 재생한다. 바디/얼굴을 주장하면 둘 다 저장·재생되는지 확인한다.
4. T001 특정 프레임 캡처·필기·SAVE → T002 이동 → 기존 Review ID LOAD → T001의 동일 Shot 상대 Frame·PNG·필기 복원을 확인한다.
5. 기존 Archive 보호·ReturnToLive와 새 LivePreview/RecordedReview 전환이 서로 엉키지 않는지 확인한다. LIVE 복귀 버튼은 현재 실행 결과로 판정한다.
6. 소스 끊김과 재연결 1회, 실행·기록·리뷰 루프 3회, 60초 연속 미리보기/프레임률을 확인한다. 1920×1080 30fps는 이 프로젝트의 제안 목표이며 장비 보장값이 아니다.
7. 손/몸 관통·발 미끄러짐·목 분리·머리 이중 회전 중 실제 있는 문제를 짧게 보정하고 전후 영상으로 남긴다. 문제를 증거용으로 조작하지 않는다.
8. 현장 연기/모니터를 같은 카메라로 찍으면 지연을 대략 관찰할 수 있다. 정밀 측정 없이 ms 수치·무지연·방송급 동기화를 주장하지 않는다.

## 중단 조건과 대체 범위

- 첫 2시간에 라이브 플랜/플러그인 조건을 확인하지 못하면 MetaHuman·얼굴 동시 작업을 확장하지 않는다. 장비 담당 확인 후 재개하고, 기존 FBX 모캡+VPSync 리뷰 제출본 정리를 진행한다.
- MetaHuman 바디 적용이 막히면 먼저 기존 마네킹으로 녹화/리뷰 루프를 끝낸다.
- 얼굴 동시 적용이 예상 2~4시간 실험 안에 해결되지 않으면 얼굴 단독 실증을 별도로 남긴다. 동시 구현 완료라고 쓰지 않는다.
- Take 독립 재생이 안 되면 다음 리뷰 통합 단계로 넘기지 않는다.
- 새 기능을 현재 구조에 붙이느라 기존 PASS가 무너지면 가장 작은 새 장면으로 격리하고 이전 기준선 복구를 우선한다.

## 일정 제안

1차 연결 8~14시간, MetaHuman·얼굴·연출 보강 12~20시간, 환경·문제 해결 여유 6~10시간: 총 **26~44시간** 예상. 하루2시간이면 **13~22회** 작업 분량이다. 이미 정상 준비된 장비/캐릭터가 있으면 단축 가능하다. 추정치는 공식 문서의 제작시간이 아니라 현재 증거에 기반한 계획값이다.

