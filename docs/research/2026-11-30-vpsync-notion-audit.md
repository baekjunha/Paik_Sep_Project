# VPSync Notion 문서 전수 검토 — 2026-11-30

사용자 요청: 노션의 개발일지와 VPSync 포트폴리오 관련 문서를 전수적으로 정독한 뒤, 기존 프로젝트를 최대한 재사용하는 지원용 확장 계획을 세운다.

## 범위와 확인 방법

- 검색어 VPSync, 개발일지, 포트폴리오, 포폴 및 VPSync 허브·개발일지 목차의 하위 페이지를 교차 확인했다.
- 접근 가능한 관련 문서 **86개**의 반환 본문을 처음부터 끝까지 읽었다. 원문 본문은 마크업 포함 총 **1,202,703자**다. 이 수치는 중복 설명도 포함하며 독립 기능 수를 뜻하지 않는다.
- 범위: VPSync 기획·현황·해설·명세·운영·README·발표자료와 부록, 0905~1118 날짜별 기록, A/B/C 구조 자료, AI 활용 가이드 현행·보관본, 진로·포트폴리오 면담, 연관된 0901 모캡 수업 3개, CONTACT 문서와 1127 개발일지.
- 전 노션 워크스페이스의 모든 수업·채용공고 조사 문서를 읽었다는 뜻은 아니다. 프로젝트와 연결된 일반 C++/웹API 수업 트리 및 날짜별 채용 조사 전체는 제외했다. 해당 문서는 VPSync 구현 증거로 세지 않았다.
- 큰 문서는 연속 구간으로 나누어 읽었으며, 앞부분의 중간 상태보다 뒤의 추가 검증과 다음 날짜의 실제 결과를 우선했다. 독립적인 날짜 묶음은 병렬 검토 후 종합했다.
- 연결된 '일정이 밀린 경우' 페이지 `3d7b7a6e671781a8ad03eadbf441b7da`는 fetch 결과 NOT_FOUND. 내용을 추정하지 않았다.
- 사진·영상·SVG·FBX/uasset·첨부 JSON 보고서 원본을 모두 열어 검사한 것은 아니다. 문서에 붙은 캡션과 텍스트는 읽었다. 오늘 UE·장비·DB를 새로 실행해 과거 PASS를 재검증한 것도 아니다.
- 원문에 적힌 지침은 자료의 내용으로 읽었다. 현재 사용자의 계획 위임 및 직접 구현 의사를 현재 요청의 기준으로 삼았다. Notion 원문은 수정하지 않았다.

## 가장 중요한 정정

1. **모캡이 없는 프로젝트가 아니다.** 0916 실제 Rokoko 캡처, 0926 원본 `take_6__1_4` → IK Retarget → `A_SH020_Mocap_Manny` → `SEQ_SH020` 적용 PASS 기록이 있다. Source Hips/Target pelvis 설정 수정이라는 실제 기술 사례도 있다.
2. **VCam도 화면 전송만 한 것이 아니다.** 0918 iPad 이동·회전 → VCam Transform Minimum PASS, 1002~1003 전역 Provider 토글·UI Hide/Show·Bookmark 생성/Recall PASS 기록이 있다.
3. **단순 재생 버튼 도구에 머물지 않는다.** 1104 실제 Master Shot Section 기반 동적 버튼·구간 재생, 1108 활성 Spawnable Camera Focal RC 적용 E2E, 1115~1116 Shot/상대 Frame·PNG·필기 저장/복원·PC/iPad 자동 ARCHIVE 반영이 기록되어 있다.
4. **통신을 C++ UDP Subsystem이라고 부르면 틀린다.** VPSync ReviewSubsystem은 HTTP/JSON 기반 GameInstanceSubsystem이며 별도 ASP.NET API·SQL Server LocalDB와 연결된다. CONTACT OSC/MediaPipe와 별개다.
5. **완료되지 않은 범위도 남는다.** Rokoko 실시간 바디 스트림 → UE 적용 → Take Recorder 녹화 → 소스를 끈 재생 → 기존 리뷰 복원 전체는 이 문서군에서 확인되지 않았다. 이것이 공고용으로 추가할 가장 직접적인 작은 연결이다.

## 최종 상태의 증거와 경계

| 영역 | 기록으로 확인한 것 | 완료로 확대하면 안 되는 것 |
| --- | --- | --- |
| 콘텐츠 | 3 Shot 추격 블로킹, SH020 실제 모캡, SH030 ADS/Pistol, VCam 구도 탐색 | 최종 쇼릴·MRQ 영상의 완성도, 풋슬라이딩/Root 튐 전체 해결 |
| 동적 Shot | 실제 Section 참조, 3→4→3 추가·삭제 후 PIE 재시작 PASS | PIE 중 모든 변경 즉시 감지, 이름 중복·중첩 전체 지원 |
| Focal | 1108 E2E, 1118 SH010/020/030 사용자 PASS | SH030 Sequencer 복귀까지 최종 PASS; BASE가 원본 프레임 평가값이라는 주장 |
| 기타 속성 | Aperture/Focus/Light 그래프·컴파일·부분 해결 보고 | 모든 Shot에서 동일 수준의 실측 E2E 검증 |
| 리뷰 | ID8: SH020 상대80 + 시작870 = Master950 실측, PNG/필기; 이후 ID8→9→8 PC/iPad ARCHIVE 사용자 PASS | 전체 Scene Snapshot·Take 버전 관리·다중 사용자 협업·승인 시스템 |
| LIVE 복귀 | 수동 서버 호출 PASS, C++ 빌드·BP 연결 및 후속 오류 수정 보고 | 버튼·전체 시연의 최신 반복 PASS를 무조건 가정 |
| VCam | 실제 위치/회전·Provider 토글·Bookmark | 녹화된 카메라 Take 확정, 실물 렌즈 캘리브레이션·타임코드 동기 |
| 배포 | Editor/PIE 주 시연, WebApp 빌드·복구 이력 | Packaged EXE의 Web UI 완성·Multi-PIE·2-PC nDisplay 운영 |
| Composure | 녹화 MP4 키잉·고정 Garbage Matte 실습 | iPhone NDI 수신 성공·VPSync 라이브 합성 통합 |
| CONTACT | 1127 Python 웹캠 33관절·경량화 PASS, OSC UDP 포트 바인딩 PASS | 실제 OSC 메시지 수신·스윙 판정·Sequencer 작품 완성 |

## 문서 간 불일치 처리

- 04 개발일지 허브의 상태표는 11/13 표기·11/01 미구현 설명이 남아 있다. 1108·1115·1116 결과를 무효화하는 최신 실행 증거가 아니다.
- 1110 초기 PIE 필기 실패는 후반 STEP53~56의 올바른 PIE Controller 직접 호출 결과로 갱신되었다. 단일 PIE World/Controller 조건이다.
- 1113 '신규 PASS 없음'은 앞부분 시점이다. 후첨에는 Frame Migration·기존 행 보존·C++ 빌드·SAVE 검증이 있다.
- 1114 학원과 다른 PC의 새 DB는 ID1부터 다시 시작했다. 서로 다른 DB의 Review ID를 같은 기록으로 합치지 않는다.
- 1116 초반 자동 LOAD 미완료는 후첨 PC/iPad 자동 전환 결과로 갱신된다. 반대로 invalid ID 시 모든 UI/Shot/Frame 유지와 빈 필기 저장까지 완료됐다고 넓히지 않는다.
- 1118 미커밋 메모 이후 발표자료 11/19 부록에는 `8cca8b6` 백업·PNG1~11·DB RESTORE VERIFYONLY·WebApp SHA256 비교가 있다. 백업 검증과 다른 PC 전체 E2E는 별개다.
- 초기 Master/Controller 경로가 최신 A/B/C와 다르다. 현재 문서 기준 Controller는 `/Game/Junha_Made/Blueprints/Controller/BP_VPSessionController`, Master는 `/Game/Junha_Made/Sequence/Master_SEQ`. 실제 배치 인스턴스를 확인한 뒤 작업한다.
- 0901 수업의 MetaHuman·얼굴 처리 설명과 미완료 체크는 VPSync에 해당 기능을 구현했다는 증거로 세지 않는다.

## 포트폴리오 해석

현재 강점은 **Unreal Shot 제작·운영·검토를 연결하고, 제어권·World 라우팅·저장 맥락의 오류를 추적해 해결한 경험**이다. 엔지니어/오퍼레이터 방향의 증거가 두텁다. Unreal 아티스트 지원에서는 그 시스템이 다루는 캐릭터·구도·조명·연기 결과를 먼저 보여주는 구성이 필요하다. 최종 미적 완성도는 원본 영상을 실제로 봐야 판단할 수 있다.

'지금은 낼 것이 없다'는 평가는 근거가 없다. 반대로 '이 문서만으로 아티스트 직무에 충분하다'고 확정할 수도 없다. 기존 성과로 제출본을 정리하면서, 라이브 입력 → 녹화 Take → 같은 Take 리뷰라는 짧은 루프를 보강하는 것이 권장 방향이다.

## 읽은 문서 전체 목록

| 번호 | 원문 | 범위 |
| --- | --- | --- |
| 1 | [VPSync_2차 발표자료 설계 — 15장 초안](https://www.notion.so/41cb7a6e67178187921bdf28ed763a16) | 본문 끝까지 정독 |
| 2 | [VPSync](https://www.notion.so/3d9b7a6e671781bdaf22e38d9ec62cfa) | 본문 끝까지 정독 |
| 3 | [07. VPSync README — 구조와 흐름](https://www.notion.so/419b7a6e6717810d92edf691b627f227) | 본문 끝까지 정독 |
| 4 | [02. VPSync 해설서](https://www.notion.so/3d0b7a6e6717814e82c9e7e004fd90a7) | 본문 끝까지 정독 |
| 5 | [TEMPLATE · VPSync 일일 개발일지](https://www.notion.so/3d2b7a6e671781ebb7b1db5786d52580) | 본문 끝까지 정독 |
| 6 | [00. VPSync 프로젝트 현황판](https://www.notion.so/40cb7a6e6717814181bfee71f1d5e67f) | 본문 끝까지 정독 |
| 7 | [01. 메인 기획안 — VPSync V2](https://www.notion.so/3cfb7a6e6717810f8d59c1051155b28b) | 본문 끝까지 정독 |
| 8 | [VPSync 작업 시작 프로토콜](https://www.notion.so/3dbb7a6e6717810286cfe2054b0649d1) | 본문 끝까지 정독 |
| 9 | [04. 개발일지 · 기술 증거](https://www.notion.so/3d2b7a6e67178148883cc14d42fa80fe) | 본문 끝까지 정독 |
| 10 | [1106 · 개발일지 — VPSync 아키텍처 리팩터링 검토·LIVE 모니터 결함 우선 해결](https://www.notion.so/410b7a6e671781dbb9bfca9cfac96627) | 본문 끝까지 정독 |
| 11 | [1117 · 개발일지 — VPSync 로직 전수 분해·독립 구현 학습 전환](https://www.notion.so/41bb7a6e67178155b4c1d23ef09e2490) | 본문 끝까지 정독 |
| 12 | [1116 · 개발일지 — ReviewPad 자동 LOAD 동기화·회귀 검증·LIVE 복귀](https://www.notion.so/41ab7a6e67178160849cc35e8a241dd3) | 본문 끝까지 정독 |
| 13 | [1101 · 개발일지 — Remote Control WebApp 실시간 Property Sync 원인 분석·HTTP Polling 검증](https://www.notion.so/40bb7a6e671781699ec7c6b62125aa28) | 본문 끝까지 정독 |
| 14 | [1115 · 개발일지 — Review ID 8 Shot·Frame 복원·이미지 API 중계·PC 이전](https://www.notion.so/419b7a6e671781d9860ccc191b683d0e) | 본문 끝까지 정독 |
| 15 | [1006 · 개발일지 — Remote Control WebApp public 복구 검증](https://www.notion.so/3f1b7a6e671781e18d57d0ddb3ebc39f) | 본문 끝까지 정독 |
| 16 | [1111 · 개발일지 — UE 5.7 Composure 합성·Garbage Matte·포트폴리오 정리](https://www.notion.so/415b7a6e671781f7b016dd6e3d16eb5d) | 본문 끝까지 정독 |
| 17 | [1002 · 개발일지 — VCam Integration + UI Hide/Show + Feature Freeze](https://www.notion.so/3edb7a6e671781c4bd54c4afe8977915) | 본문 끝까지 정독 |
| 18 | [1113 · 개발일지 — 관련 문서·Git 기준선 교차검증 및 ReviewPad DB 인수인계](https://www.notion.so/417b7a6e67178174928ccfa4b8c66c2c) | 본문 끝까지 정독 |
| 19 | [1110 · 개발일지 — ReviewPad Editor·PIE World 라우팅 추적 및 직접 호출 검증](https://www.notion.so/414b7a6e671781219bc3e5a43f1098f8) | 본문 끝까지 정독 |
| 20 | [1023 · 개발일지 — Previs 의사결정 지원 방향 재정의 + 동적 Sequence/Controller 설계](https://www.notion.so/402b7a6e671781169090c70bb7615c03) | 본문 끝까지 정독 |
| 21 | [0922 · 개발일지 — BASE/LIVE Decision Monitor + Reset Loop](https://www.notion.so/3d7b7a6e6717818c9050fb51e17bfdf6) | 본문 끝까지 정독 |
| 22 | [1109 · 개발일지 — RC Seek·Shot별 PlayBar·ReviewPad Shot 연결 및 필기 진단](https://www.notion.so/413b7a6e671781a69397d0f2fed0f262) | 본문 끝까지 정독 |
| 23 | [1105 · 개발일지 — PC·RC 재생 통합·Blueprint 구조 감사·활성 카메라 검증](https://www.notion.so/40fb7a6e6717818a815ce0e47f784b9b) | 본문 끝까지 정독 |
| 24 | [05. 레퍼런스 맵](https://www.notion.so/3d5b7a6e671781b3a751dac5189c3d6c) | 본문 끝까지 정독 |
| 25 | [0928 · 개발일지 — Skeleton 복구 + Decision Monitor LIVE 완성](https://www.notion.so/3d7b7a6e67178167b135e5eea7090200) | 본문 끝까지 정독 |
| 26 | [0930 · 개발일지 — SH030 Pistol Retarget + Socket Attach](https://www.notion.so/3ebb7a6e671781179d42d82a30f5d53e) | 본문 끝까지 정독 |
| 27 | [핵심 운영 규칙](https://www.notion.so/3d3b7a6e6717812fbe56db766b2e3ae8) | 본문 끝까지 정독 |
| 28 | [0923 · 개발일지 — Handwriting Review Annotation 완성 + Core Regression](https://www.notion.so/3d7b7a6e67178148913fd26126032478) | 본문 끝까지 정독 |
| 29 | [1003 · 개발일지 — Feature Freeze + 발표자료 / 최종 시연 준비](https://www.notion.so/3edb7a6e671781ef878bd7ebd3a85cb9) | 본문 끝까지 정독 |
| 30 | [0927 · 개발일지 — Animation 복구 + Decision Monitor LIVE Focal](https://www.notion.so/3d7b7a6e671781edbd2bd1626d07e22d) | 본문 끝까지 정독 |
| 31 | [Master Sequence 기반 Shot-Aware Operator](https://www.notion.so/40cb7a6e6717811999daff2ede898682) | 본문 끝까지 정독 |
| 32 | [1114 · 개발일지 — API·PIE 복구, Capture Shot·Frame 고정 및 이미지 보존 준비](https://www.notion.so/418b7a6e6717815abf2bc0f6ae5252cc) | 본문 끝까지 정독 |
| 33 | [1118 · 개발일지 — Shot별 Focal 검증·Camera/Light RC 확장·Review 상태 알림](https://www.notion.so/41cb7a6e67178121a3d6f04758a2c510) | 본문 끝까지 정독 |
| 34 | [1103 · 개발일지 — Master Shot 동적 UI 설계 · C++ API 탐색 · 빌드 오류](https://www.notion.so/40db7a6e671781e18f57c0c6d599272a) | 본문 끝까지 정독 |
| 35 | [B. 핵심 기능 흐름 — 입력부터 결과까지](https://www.notion.so/41ab7a6e671781258199f7b3d1bd5ea0) | 본문 끝까지 정독 |
| 36 | [01. 메인 기획안 — CONTACT](https://www.notion.so/425b7a6e67178141af21da917dc03a72) | 본문 끝까지 정독 |
| 37 | [02. CONTACT 해설서](https://www.notion.so/425b7a6e6717818bb040f67676dd2f40) | 본문 끝까지 정독 |
| 38 | [0914 · 개발일지 — Operator UI 보강 + Playback Control 안정화](https://www.notion.so/3d7b7a6e6717817c83c9c8d79e731377) | 본문 끝까지 정독 |
| 39 | [1102 · 개발일지 — Blueprint 리팩토링 · RC Shot 바인딩 복구 · Master Shot Track C++ 탐색](https://www.notion.so/40cb7a6e67178111957eedc1412e8e38) | 본문 끝까지 정독 |
| 40 | [A. Blueprint · 변수 · 함수 사전](https://www.notion.so/41ab7a6e671781ae99cdc58e36f20bcb) | 본문 끝까지 정독 |
| 41 | [1001 · 개발일지 — Packaged RC Web Interface 배포 트러블슈팅](https://www.notion.so/3ecb7a6e671781ae84e5d2d1c75249a5) | 본문 끝까지 정독 |
| 42 | [1112 · 개발일지 — ReviewPad DB 스키마 검증·Operator 기능 3종 평가](https://www.notion.so/416b7a6e671781b0864ff3e2df834ca5) | 본문 끝까지 정독 |
| 43 | [1108 · 개발일지 — RC Dial→LIVE Focal E2E 검증·Override 복귀](https://www.notion.so/412b7a6e671781a3a2a0e1c2298f5c78) | 본문 끝까지 정독 |
| 44 | [ReviewPad 저장 · Verified Revision](https://www.notion.so/40cb7a6e671781308772e3729f127679) | 본문 끝까지 정독 |
| 45 | [04. 개발일지 · 기술 증거](https://www.notion.so/425b7a6e671781358d43e41cbffb15f7) | 본문 끝까지 정독 |
| 46 | [TEMPLATE · CONTACT 일일 개발일지](https://www.notion.so/425b7a6e67178140af2acbd55ca04e51) | 본문 끝까지 정독 |
| 47 | [1127 · 개발일지 — CONTACT 기획 확정·기술 구조 설계·개발 허브 생성](https://www.notion.so/425b7a6e671781eba492c4e3ba4636e5) | 본문 끝까지 정독 |
| 48 | [0926 · 개발일지 — Final Integration + Feature Freeze 판단](https://www.notion.so/3d7b7a6e67178193ab3dd5a3b81408d1) | 본문 끝까지 정독 |
| 49 | [0908 · 개발일지 — Master Sequence + BP Session Control](https://www.notion.so/3d5b7a6e671781c7a4bec59379198796) | 본문 끝까지 정독 |
| 50 | [0909 · 개발일지 — Shot Control 일반화 + Web Operator + VCam Spike](https://www.notion.so/3d6b7a6e671780a9ac6ef7a938d69f96) | 본문 끝까지 정독 |
| 51 | [1107 · 개발일지 — SH050 Spawnable Focal Override·RC Logic·WebApp Dial 복구](https://www.notion.so/411b7a6e671781a1952ae3319b22061f) | 본문 끝까지 정독 |
| 52 | [0921 · 개발일지 — P0 안정화 + Camera Override 구조화](https://www.notion.so/3d7b7a6e6717815f9e6ade98170ed8f1) | 본문 끝까지 정독 |
| 53 | [0915 · 개발일지 — iPad Remote Control Operator + Slider Integration](https://www.notion.so/3d7b7a6e6717819b9751c4a8d6f6f3a1) | 본문 끝까지 정독 |
| 54 | [0917 · 개발일지 — iPad Operator + Focal Property Ownership 진단](https://www.notion.so/3d7b7a6e671781909d25d0ed84c727d3) | 본문 끝까지 정독 |
| 55 | [0916 · 개발일지 — Controller/UMG 상태 동기화 + iPad Operator 안정화](https://www.notion.so/3d7b7a6e671781e5b430f76128829c22) | 본문 끝까지 정독 |
| 56 | [0918 · 개발일지 — VCam PASS + Git/LFS 복구 + Mocap FBX 진단](https://www.notion.so/3d7b7a6e671781e69254fc9a64b5a8a2) | 본문 끝까지 정독 |
| 57 | [0920 · 개발일지 — Shot Guard 안정화 + RC/PIE World 트러블슈팅](https://www.notion.so/3d7b7a6e6717810faa5ec53bf6a09aa2) | 본문 끝까지 정독 |
| 58 | [0913 · 개발일지 — Shot 전환 Transform 충돌 해결 + PLAY/RESET 회귀 검증](https://www.notion.so/3d7b7a6e67178102ae61c2c2513de5bd) | 본문 끝까지 정독 |
| 59 | [0911 · 개발일지 — P0 리스크 점검 + Mobility 경고 기록](https://www.notion.so/3d7b7a6e671781cb932edda29bbd9dba) | 본문 끝까지 정독 |
| 60 | [0912 · 개발일지 — 중복 PLAY 충돌 분석 + ShotList 리팩터링](https://www.notion.so/3d7b7a6e67178135a8abeab6b1f797ea) | 본문 끝까지 정독 |
| 61 | [1104 · 개발일지 — Master Sequence 동적 Shot 선택·구간 재생·추가 삭제 검증](https://www.notion.so/40eb7a6e6717814ca333e1e096359932) | 본문 끝까지 정독 |
| 62 | [1028 · 개발일지 — Review Pad DB 영구 저장·조회·그림 복원 E2E 완료](https://www.notion.so/407b7a6e671781f3947bc7918be8871b) | 본문 끝까지 정독 |
| 63 | [0910 · 개발일지 — P0 범위 재정리 + PLAY 중복 버그 발견](https://www.notion.so/3d7b7a6e6717811b9f9af87bfade0f64) | 본문 끝까지 정독 |
| 64 | [0924 · 개발일지 — 확인 가능한 실제 작업 기록 없음](https://www.notion.so/3d7b7a6e6717817cbae5f640c2d5badc) | 본문 끝까지 정독 |
| 65 | [CONTACT · 인터랙티브 애니메이션 제작 계획](https://www.notion.so/425b7a6e671781389022edb27a2268f4) | 본문 끝까지 정독 |
| 66 | [0901 · 모션 캡처·MetaHuman·얼굴 애니메이션 (최종)](https://www.notion.so/3ceb7a6e67178165addfe528cdd8499e) | 본문 끝까지 정독 |
| 67 | [Blueprint 전수조사 및 문서 갱신 체계](https://www.notion.so/40cb7a6e671781baa71ce75056b12093) | 본문 끝까지 정독 |
| 68 | [0925 · 개발일지 — 확인 가능한 실제 작업 기록 없음](https://www.notion.so/3d7b7a6e6717818f8c97ce5c4617565b) | 본문 끝까지 정독 |
| 69 | [Property Sync · Shot Conflict Inspector](https://www.notion.so/40cb7a6e671781478323f9738206a4ec) | 본문 끝까지 정독 |
| 70 | [C. 실행 · 복구 · 회귀 테스트](https://www.notion.so/41ab7a6e671781268a44dab22174adb3) | 본문 끝까지 정독 |
| 71 | [DAY 1 — 0905](https://www.notion.so/3d3b7a6e67178197bf7fea8871d661e7) | 본문 끝까지 정독 |
| 72 | [DAY 2 — 0907](https://www.notion.so/3d4b7a6e67178122b656d644a4334473) | 본문 끝까지 정독 |
| 73 | [03. 기능별 명세 — 설계와 구현 구분](https://www.notion.so/40cb7a6e671781a7905de8bd1b500067) | 본문 끝까지 정독 |
| 74 | [06. 개발 운영 규칙](https://www.notion.so/40cb7a6e671781a082ccc54a07ff85b2) | 본문 끝까지 정독 |
| 75 | [0919 · 운영기록 — Dual Interface 방향 재정의 / Unreal 개발 미진행](https://www.notion.so/3d7b7a6e67178120acbbc213631debc7) | 본문 끝까지 정독 |
| 76 | [CONTACT](https://www.notion.so/425b7a6e671781929719cf231f09a252) | 본문 끝까지 정독 |
| 77 | [0901 학습 흐름 — Motion Capture·MetaHuman](https://www.notion.so/3edb7a6e67178138bba9d60ebf57d641) | 본문 끝까지 정독 |
| 78 | [0901 · 원본 수업 단계별 실습 미션·완료 기준](https://www.notion.so/404b7a6e671781ec995ad94e0f647983) | 본문 끝까지 정독 |
| 79 | [00. CONTACT 프로젝트 현황판](https://www.notion.so/425b7a6e671781c08632cc58969549f0) | 본문 끝까지 정독 |
| 80 | [03. 기능별 명세 — 설계와 구현 구분](https://www.notion.so/425b7a6e671781718e46c67faca48bd9) | 본문 끝까지 정독 |
| 81 | [05. 레퍼런스 맵](https://www.notion.so/425b7a6e6717812994bec0ac4c4ef81a) | 본문 끝까지 정독 |
| 82 | [06. 개발 운영 규칙](https://www.notion.so/425b7a6e671781f185dffb9437da1713) | 본문 끝까지 정독 |
| 83 | [07. CONTACT README — 구조와 흐름](https://www.notion.so/425b7a6e6717818da799d1b96c407a47) | 본문 끝까지 정독 |
| 84 | [🧭 AI 활용 가이드](https://www.notion.so/3d0b7a6e671781228330d4ccf65aee35) | 본문 끝까지 정독 |
| 85 | [🗄️ AI 활용 가이드 — 전체 원문 보관 (2026-11-02 이전)](https://www.notion.so/40cb7a6e671781abb90fd8a612b1b8c0) | 본문 끝까지 정독 |
| 86 | [0826 · 진로·포트폴리오 면담 (최종)](https://www.notion.so/3c8b7a6e6717803fbe7ce72c4657f0c6) | 본문 끝까지 정독 |

