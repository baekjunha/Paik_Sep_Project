# VPSync Live Capture & Review Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> 이번 요청은 기획이다. 아래 UE 설정·노드·녹화는 사용자가 직접 구현한다. AI의 자동 에셋 수정·장비 설정 변경을 승인한 문서가 아니다.

**Goal:** 기존 VPSync에 라이브 캐릭터 입력·Take 녹화·동일 Take 리뷰를 연결한 짧은 지원용 증거를 만든다.

**Architecture:** 기존 Master Section·Operator·ReviewPad·HTTP/LocalDB를 재사용한다. 기본 Live Link와 Take Recorder로 먼저 녹화 데이터를 만들고, 고유한 두 Shot Sequence를 기존 Master에 연결한다. MetaHuman/얼굴은 이 첫 루프 뒤에 보강한다.

**Tech Stack:** Windows, UE5.7, Blueprint/Sequencer, Rokoko Studio 및 호환 UE 플러그인, Live Link, Take Recorder, MetaHuman Live Link, 기존 ASP.NET/SQL Server LocalDB.

**Spec:** [기획안](../specs/2026-11-30-vpsync-live-capture-portfolio-design.md)
**Evidence:** [Notion 전수 검토](../../research/2026-11-30-vpsync-notion-audit.md)

## Global Constraints

- Windows / Unreal Engine 5.7 / Editor·단일 PIE World·단일 Session Controller 기준.
- 기존 SH010/020/030, Master 및 리뷰 경로를 보존한다. 새 영역은 `/Game/VPSyncCapture/`; MetaHuman 생성 에셋은 엔진의 기본 생성 위치를 유지한다.
- 새 C++ Subsystem·UDP 통신·웹앱·DB Migration·범용 자동 UI는 기본 범위에 넣지 않는다.
- 리뷰의 Frame은 기존대로 **Shot 상대 Frame**이다. 외부 소스 Timecode/Genlock 동기와 동일하다고 설명하지 않는다.
- 기본 자산과 GPT 도움을 포함한 본인 작업·외부 에셋·기본 플러그인의 기여를 구분한다.

## Review Focus

1. 라이브·Sequencer가 같은 캐릭터를 동시에 제어할 때 RecordedReview가 바뀌지 않아야 한다 — Task3/4.
2. 이름이 같은 Sequence 또는 같은 Sequence의 반복 Section은 리뷰 복원 대상을 모호하게 한다 — Task4.
3. 중첩 Take의 카메라/시간 offset을 기존 직접 조회·Master Frame으로 오인하면 안 된다 — Task3/4.
4. 얼굴·몸체 둘 다 움직여도 녹화에는 한쪽만 저장될 수 있다 — Task7.
5. 이미지 ARCHIVE/LIVE와 캐릭터 LivePreview/RecordedReview의 상태가 혼동되면 안 된다 — Task4/9.

## 시간순 작업표

| 순서 | 작업 | 예상 실작업 | 완료 증거 |
| --- | --- | --- | --- |
| 1 | 현재 시연·장비·버전 확인 | 1~2h | 기존 시연 및 조건표 |
| 2 | 기존 마네킹 바디 라이브 | 2~4h | 실제 연기↔UE 10~20초 |
| 3 | Take 2개 녹화·독립 재생 | 2~3h | 소스 OFF 재생·Seek |
| 4 | 기존 리뷰와 Take 연결 | 2~3h | T001→T002→T001 LOAD |
| 5 | 빠른 1차 제출본 정리 | 1~2h | 짧은 시연·역할표 |
| 6 | MetaHuman 한 명에 바디 적용 | 3~5h | 원본↔MetaHuman 비교 |
| 7 | 웹캠 얼굴·동시 적용·녹화 | 4~7h | 바디/얼굴 소스 OFF 재생 |
| 8 | 구도·조명·실제 문제 보정 | 3~5h | 보정 전후·Beauty |
| 9 | 반복 시연·최종 자료 | 2~3h | 반복 결과·60~90초 영상 |

1~5 합계8~14h, 6~9 합계12~20h. 여유6~10h를 포함해26~44h. 하루2시간이면13~22회다. 날짜는 장비 이용 시간에 맞춰 배치한다. 1차 제출본이 준비되면 추가 기능 전체가 끝나기만 기다리지 않는다.

## 파일과 에셋 책임

기존 참조(최신 A/B/C 문서 기준이며 실제 Outliner/참조에서 확인):
- `/Game/Junha_Made/Maps/Paik_Map/LV_SC01`: 기존 시연 장면.
- `/Game/Junha_Made/Sequence/Master_SEQ`: Shot Section의 기준.
- `/Game/Junha_Made/Blueprints/Controller/BP_VPSessionController`: 기존 선택·재생·복원.
- `/Game/Junha_Made/Blueprints/UI/WBP_VP_Operator`, `ShotButton`, `WBP_WebAPI`: 기존 UI.
- `Source/Paik_Sep_Project/ReviewSubsystem.h/.cpp`: 기존 HTTP 계약. 이 계획에서는 수정 예정 없음.
- UE 설치 폴더 실행 WebApp, 별도 `C:/work/VPSyncReviewServer`, LocalDB·`C:/VPSyncData/ReviewImages`: 실행에 필요한 기존 외부 구성. `bak`은 실행본과 구분.

새 작업:
- `/Game/VPSyncCapture/Sequences/SEQ_CAP_T001`, `SEQ_CAP_T002`: Take별 고유 리뷰 Shot.
- `/Game/VPSyncCapture/Sequences/Master_CAP_Demo`: 기존 Master 복제본에서 새 Shot 연결을 먼저 검사하는 용도. 원본을 덮어쓰지 않는다.
- 녹화 Take: Take Recorder가 생성하는 경로를 그대로 쓰고 아래 촬영 기록에 실제 경로를 남긴다.
- `docs/evidence/capture/environment.md`: UE/플러그인/Studio/장비/PC/포트/실행 경로와 기준선.
- `docs/evidence/capture/takes.md`: Take↔Shot↔시간↔Review 대응표.
- `docs/evidence/capture/checks.md`: 각 PASS/FAIL·조건·증거 경로.
- `docs/evidence/capture/portfolio.md`: 결과 영상 구성·기여/출처·한계.
새 BP 어댑터·캐릭터 파생 BP는 기존 설정만으로 실패하는 지점을 확인한 뒤 필요한 것만 만든다. 지금 이름만 잡힌 빈 클래스·범용 매니저를 선행 생성하지 않는다.

### Task1: 현재 기준선과 라이브 전제 확인 — 1~2h

**Files:** Create environment.md, checks.md. 기존 에셋은 읽기/실행 확인.
**Interfaces:** Produces 실제 Controller/Map/Master 참조와 실행 서버·DB, 장비/플랜/플러그인 조건표.

- [ ] 기존 Shot 선택→재생→Focal 조절/복귀→캡처·필기 SAVE→다른 Shot→LOAD를 실제 실행하고 30초 이상 화면 기록.
- [ ] 실행 중 Controller가 최신 `.../Blueprints/Controller/...` 인스턴스인지 확인. 동명 옛 BP에 작업하지 않는다.
- [ ] 수트 정확한 모델·Studio 버전/플랜·UE5.7 호환 플러그인·기존 Pairing/Calibration·PC GPU/RAM·웹캠 장치 확인.
- [ ] 프로젝트 Git 외 WebApp/API/DB/PNG와 필수 애니메이션이 복원 가능한지 점검. 기존 기록의 백업을 현재 백업 완료로 재표현하지 않는다.
- [ ] 라이브 조건이 없으면 그 이유를 기록하고 기존 자료 정리를 진행. 유료 구매나 장비 펌웨어/공유기 초기화를 해결책으로 자동 실행하지 않는다.

### Task2: 바디 라이브만 작은 성공 만들기 — 2~4h

**Files:** 기존 캐릭터/호환 플러그인 기본 수신 Actor 설정, environment.md, checks.md.
**Interfaces:** Consumes 장비 조건표. Produces 실제 연기에 반응하는 바디 Actor/Subject.

- [ ] 먼저 Rokoko Studio Actor가 현재 실제 동작에 반응하는지 확인.
- [ ] 공식 UE5.7 가이드의 기본 수신 Actor(제공되는 Newton 등)로 스트림을 확인한 뒤 기존 마네킹에 연결. 파일 FBX 재생과 구분.
- [ ] 수신 Subject가 갱신되는지와 실제 타깃 캐릭터가 움직이는지를 각각 확인.
- [ ] 정면에서 팔 들기·몸 회전·한 걸음·정지 10~20초. 연기자와 UE 모니터가 함께 보이도록 증거 확보.
- [ ] 송신 중지 시 반응 중지, 재연결 시 복구를 확인. 문제 시 네트워크/Subject/retarget 중 끊긴 경계만 조사.
- [ ] 현재 입력→주체→출력을 사용자가 자기 말로 설명한 후 다음 작업으로 이동.

### Task3: Take Recorder로 기록하고 라이브 없이 재생 — 2~3h

**Files:** 새 녹화 Take2개, takes.md.
**Interfaces:** Consumes 라이브 바디 Actor. Produces 소스 OFF에서도 같은 동작을 재생하는 불변 Take2개.

- [ ] Task2의 캐릭터를 Take Recorder에 수동 등록. 실제 사용하는 Actor/Live Link Source와 녹화 트랙을 확인.
- [ ] Take T001/T002를 각각10~20초 기록. fps·시작 범위·사용 Actor/Subject·실제 Asset 경로를 takes.md에 기록.
- [ ] 송신을 끄고 녹화 Sequence 재생. 계속 라이브 포즈만 남거나 원위치로 튀면 실패로 기록하고 녹화 대상/평가 충돌을 해결.
- [ ] 중간 Seek, 시작/끝, 프로젝트 재시작 후 재생을 검사. 새 Take 생성만으로 PASS 처리하지 않는다.
- [ ] 두 Take의 원본을 보존. 원본 복구에 외부 Actor binding이 필요한지 기록하고, 해당 binding 상태에서 다시 재현.

### Task4: Take를 기존 Shot·Frame·리뷰로 연결 — 2~3h

**Files:** Create Master_CAP_Demo, SEQ_CAP_T001/T002. 기존 Controller/UI는 필요한 최소 연결만 변경. Update takes.md/checks.md.
**Interfaces:** Consumes 불변 Take2개와 기존 Master/Review 함수. Produces ShotName=고유 Sequence 이름, Frame=Shot 상대 Frame인 기존 Review 기록.

- [ ] 기존 Master 복제본 Master_CAP_Demo에 두 새 Shot을 각각 한 번 추가. 기존 Controller의 Master 참조만 복제본으로 연결해 시험.
- [ ] 각 Shot은 해당 Take 참조와 직접 바인딩한 리뷰 카메라를 갖게 한다. 기존 선택 Section→카메라 조회가 정상인지 확인.
- [ ] 기존 동적 Shot 버튼을 재사용해 PIE 재시작 후 두 Shot을 선택/재생. 30fps·속도1·offset/시작 범위를 실측.
- [ ] CapturedShotName이 정확히 SEQ_CAP_T001/T002인지 확인. 실제 복원 함수가 읽는 이름과 불일치하면 그 경로만 바로잡는다.
- [ ] T001의 상대 Frame80이 존재하면80, 짧으면 유효 중간 프레임에서 F6→필기→SAVE. 실제 Frame과 Review ID·PNG 파일명을 기록.
- [ ] T002로 이동 후 ID LOAD. Master 위치가 T001 시작+저장 Frame이고, 카메라 화면·PNG·필기가 T001인지 확인.
- [ ] 같은 이름/같은 Sequence를 반복 Section으로 추가하는 테스트는 별도 복제본에서만 시도. 복원 모호성이 확인되면 제출본은 고유 이름·1회 사용으로 유지하고 한계를 명시.
- [ ] 이미지 Archive 보호와 캐릭터 라이브/녹화 전환을 따로 확인. 기존 SH010/020/030·Focal·SAVE/LOAD도 회귀 실행.

### Task5: 1차 제출본 고정 — 1~2h

**Files:** Create portfolio.md, 영상/캡처. 기존 제출 자료 수정.
**Interfaces:** Consumes 실제 PASS만. Produces 지금 제출 가능한 버전과 남은 항목표.

- [ ] '결과→실제 라이브→Take 녹화→소스 OFF 재생→리뷰 복원' 순서의 짧은 영상으로 묶는다.
- [ ] 기존 SH020 retarget, PIE 라우팅 또는 Ownership 중 설명 가능한2개 사례를 문제→검사→수정→재검증으로 정리.
- [ ] 기본 플러그인/외부 에셋, 본인 구현, GPT 도움 범위를 적는다. 라이브 방송/OptiTrack/nDisplay 미검증을 성과로 적지 않는다.
- [ ] 기존 캐릭터의 시각 품질이 목표 직무에 부족하면 다음 보강을 진행하되, 기술 루프를 다시 구축하지 않는다.

### Task6: MetaHuman 한 명으로 교체·확인 — 3~5h

**Files:** 생성 MetaHuman 원래 위치, 필요 최소 retarget 설정, takes.md.
**Interfaces:** Consumes 검증된 바디 입력. Produces MetaHuman에 동일 바디 동작과 짧은 녹화 결과.

- [ ] 현재 MetaHuman Core Data/Creator·리깅·Assembly 상태 확인. 수업 문서를 VPSync 구현 완료 증거로 삼지 않는다.
- [ ] UE Optimized 캐릭터 한 명을 준비하고 단순 배경에 배치. 외형 커스터마이징을 길게 하지 않는다.
- [ ] 검증된 바디 소스를 연결해 골반·발·팔·목·Root를 확인. 기존 IK 체인은 참고하되 다른 Skeleton에 무검증 복사하지 않는다.
- [ ] 10초 녹화·소스 OFF 재생을 Task3과 같은 기준으로 통과. 발 접지나 목 분리 문제를 실제 화면에서 기록.

### Task7: 웹캠 얼굴→동시 적용→동시 녹화 — 4~7h

**Files:** MetaHuman Live Link 설정·필요 최소 AnimBP 조합, 새 Take, takes.md/checks.md.
**Interfaces:** Consumes MetaHuman 바디. Produces 검증 수준에 따라 얼굴 단독 또는 바디+얼굴 동시 Take.

- [ ] 웹캠을 UE의 MetaHuman Video Source로 연결하고 눈·입·눈썹 반응을 얼굴 단독으로 검사.
- [ ] 얼굴이 프레임 안에 남는 정면 고정 동작으로 제한. 바디 머리 회전과 얼굴 머리 회전을 중복 적용하지 않는다.
- [ ] 공식 연결 방식 중 현재 캐릭터 구조에 맞는 최소 조합을 시험. 모바일 Virtual Subject 예시가 웹캠에서도 그대로 된다고 가정하지 않는다.
- [ ] 바디/얼굴 동시 실험은2~4h 안에 결과 판정. 실패하면 단독 데모로 분리하고 '동시 완료' 표기를 하지 않는다.
- [ ] 성공 시 새 Take를 녹화하고 두 라이브 입력을 모두 끈다. 눈/입과 팔/몸 모두 재생·Seek·재시작에서 보존되는지 확인.
- [ ] 성공한 Take만 기존 Shot 흐름에 신규 고유 이름으로 추가. 기존 원본 Take·리뷰를 덮어쓰지 않는다.

### Task8: 결과가 먼저 보이도록 연출·보정 — 3~5h

**Files:** Shot 카메라·조명, 원본과 구분한 보정 Sequence, 비교 영상.
**Interfaces:** Consumes 검증된 캐릭터 Take. Produces 결과 컷과 실제 수정 전후 사례.

- [ ] 한 고정 리뷰 카메라를 유지하고, 결과 영상용 전신/상반신2구도를 정리.
- [ ] 얼굴 표정·실루엣·피부/의상 반응이 보이는 조명으로 정리. 효과가 장면 의도에 필요하면 작은 것 하나만 사용.
- [ ] 실제 관통/풋슬라이딩/연기 타이밍 문제 중 하나를 선택해 수정 전을 보존.
- [ ] Control Rig 등 이미 배운 방법으로 문제 구간만 수정하고 새 Sequence로 저장. 동일 조건 전후 비교.
- [ ] 미적 판단은 현재 영상으로 한다. 노드 수·메타휴먼 사용 자체를 완성도 증거로 대체하지 않는다.

### Task9: 반복 검증과 최종 지원 자료 — 2~3h

**Files:** checks.md, portfolio.md, 최종60~90초 영상·기술 사례·실행 안내.
**Interfaces:** Consumes 검증된 루프. Produces 실제 현재 환경의 재현 증거.

- [ ] 60초 미리보기에서 해상도/품질설정/FPS 기록. 목표1080p30에 못 미치면 설정을 낮추고 실제값을 명시.
- [ ] 실행→라이브→녹화→소스 OFF→Shot 선택→리뷰 저장/복원→LIVE 복귀를3회 반복.
- [ ] 녹화/입력 전환 때 이전 Pose 잔류·Shot 오복원·지난 필기 혼입이 없는지 검사.
- [ ] 실제 발생한 실패와 복구1건을 남긴다. 실제 문제가 없으면 문제를 만들지 않고 소스 끊김/재연결 시험 결과를 명시.
- [ ] 영상 앞에 결과 컷, 뒤에 실제 연기/Live Link·녹화·리뷰 증거. MRQ 결과 컷과 실시간 운용 화면을 구분.
- [ ] 기존 VPSync와 새 확장의 역할, 직접 구현 범위, 재현 환경, 미검증 항목을 최종 검토.

## 바로 시작하는 첫 2시간

- 00:00~00:30: 기존 VPSync 대표 SAVE/LOAD 시연과 실제 사용 참조 확인.
- 00:30~01:00: Studio 플랜·UE5.7 플러그인·수트 모델·기존 연결 조건 확인.
- 01:00~02:00: 조건이 맞으면 기본 수신 Actor 라이브10~20초 확인·증거 확보. 플러그인 미준비면 이 시간은 호환 설치/환경 확인에 쓴다.
- 성공 기준은 '실제 몸 동작이 UE 수신 Actor에 전달된다'다. MetaHuman 외형 제작이나 얼굴 동시 연결까지 한 번에 요구하지 않는다.

이 계획은 현재 실행 PASS를 새로 선언하지 않는다. 장비·프로젝트 화면을 보며 각 체크를 채운 뒤 다음 단계로 넘어간다.

