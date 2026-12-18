# FNJ 서비스 현황 정리 (사내지식 기준)

> 작성 2026-12-18. 출처는 FNJ 사내지식(fnj-kb) 문서뿐이다. 서버·주소는 직접 확인하지 않았다(근태 앱 주소만 2026-12-18 실측). DB 스키마는 2.6절과 별도 파일에서 실측했다.
> 각 문서의 기준일(as_of)이 서로 다르다. 기준일이 오래된 문서에서 가져온 내용은 그 날짜를 함께 적었다.
> "확인 안 됨"은 사내지식에서 근거를 찾지 못했다는 뜻이다.
> 주소에 붙은 `(-dev)` 는 스테이징판을 뜻한다.

---

## 1. 한 화면 요약

| # | 서비스 | 대상 | 주소(운영 / 스테이징) | 상태 |
|---|---|---|---|---|
| 1 | ERP Campus (강사·직원 통합관리 ERP) | 임직원, 강사 일부 | fnj.works/campus / fnj.works/campus-dev (API service(-dev).fnj.i234.me) | 운영 |
| 2 | 강사 가입 /regist | 신규 강사 | fnj.works/regist / regist-dev | 운영 |
| 3 | 강사 서류 제출 (newsac submit) | 강사 | fnj.works/newsac/submit / submit-dev | 운영 (세부 확인 안 됨) |
| 4 | 근태 앱 fnj-works | 임직원(강사 제외) | fnj.or.kr/app/fnj-works/ / app/fnj-works-dev | 운영 |
| 5 | FNJ Works 모바일 앱 (Expo) | 임직원 | 앱 → fnj.works/campus(-dev) | 시험 (12-10 시험 설치) |
| 6 | 교안 플랫폼 fnj-lesson (class / join / FNJ CLASS) | 강사, 학생 | class.fnj.works, join.fnj.works / class-dev, join-dev | 운영 (11-19 첫 릴리즈) |
| 7 | 교육용 계정 확인 edu-account | 교육 참가 학생·교사 | fnj.works/edu-account, fnj.or.kr/claude-edu / 각 -dev | 운영 (사업 기간 단위) |
| 8 | 상담 브리지 consult | 고객(카카오 상담톡), 상담 직원 | 웹훅 service-dev.fnj.i234.me/consult/... | 운영 |
| 9 | 디지털 금융범죄 체험 콘텐츠 | 교육생(디지털배움터) | fnj.or.kr/app/digital/<슬롯> | 유지 (사업은 종료 정황) |
| 10 | 오디놀 (복습 앱) | 디지털배움터 학습자 | Play com.fnj.feedback → letscode.co.kr/odinol2024 | 유지 |
| 11 | Mattermost (+사내 플러그인) | 임직원 | chat.fnj.i234.me | 운영 |
| 12 | n8n 자동화 | 내부(글루) | n8n.fnj.i234.me | 운영 |
| 13 | GitLab + 러너 | 개발자 | git.fnj.i234.me | 운영 |
| 14 | agent-runner (리뷰봇, @assistant 등) | 개발자, 임직원 | 내부 :8790 / :8000 | 운영 |
| 15 | 사내지식 KB | 임직원(에이전트) | kb.fnj.works / kb-dev.fnj.works, 확장 fnj.works/kb-app | 운영 |
| 16 | ERP MCP | 임직원(에이전트) | erp-mcp.fnj.works / erp-mcp-dev, 확장 fnj.works/erp-app | 운영 |
| 17 | NAS 검색 | 임직원, 에이전트 | MM 플러그인 com.fnj.nas, CT135 내부 | 운영 |
| 18 | svc-ocr | 내부 서비스 | CT136 :8080 내부 | 운영 |
| 19 | 비공개 파일 files | ERP 사용자 | files.fnj.works / files-dev | 운영 (12-11~12 신설) |
| 20 | 디자인북 @fnj/ui | 개발자 | ui.fnj.works / ui-dev, fnj.or.kr/dev/ui | 운영 |
| 21 | WiseMapping 마인드맵 | 임직원 | mindmap.fnj.i234.me | 운영 (이용도 확인 안 됨) |
| 22 | ai-web-gen | 내부 | ai-web-gen.fnj.i234.me | PoC |
| 23 | R2 에셋 CDN | 교안, 앱 | assets.fnj.works | 운영 |
| 24 | 교육용 키오스크 웹앱 + 앱 | 교육생(고령층 등) | Play com.fnj.kiosk, renew fnj.i234.me/kiosk/main/... | 운영 (소스 연결 일부 확인 안 됨) |
| 25 | 국특원 키오스크 앱 | 국립특수교육원 교육생 | www.nise.go.kr/kioskEvalEmbedded | 운영 (판 3.4) |
| 26 | kioskpass (현장등록 키오스크) | 전시관 방문객(RAIM) | fnj.or.kr/app/kioskpass/raim/ | 운영 (2026-12 납품) |
| 27 | IDP 카드 프린터 | 박물관·과학관 방문객 | 앱 com.idp.cardprinter | 운영 (판 불일치) |
| 28 | 근태 QR 태블릿 | 박물관 3곳 근무자 | 확인 안 됨 | 운영 (패키지 확인 안 됨) |
| 29 | skhynix 캠프 시스템 (앱, 카드 키오스크, gallery) | 캠프 학생 | fnj.or.kr/teach-dev/, /gallery-dev/ | 휴면 (2026-08-10 캠프 종료) |
| 30 | 경기디지털배움터 사이트 (fnjdigital) | 사업 관계자 | 경기디지털배움터.kr (관리자만) | 폐기(공개면 410), 관리자만 남음 |
| 31 | 레거시 PHP 관리자 (fnj.or.kr), studyT | 내부 | fnj.or.kr 하위 | 유지 (점진 이관 중) |
| 32 | 폐기·휴면 묶음 | — | wiki, Focalboard(구), /nas 슬래시, SWA, 구 express API, socket 등 | 폐기/휴면 (5절) |

---

## 2. 공통 인프라

### 2.1 진입점 (외부 노출 두 길)

- **NAS NPM 길**
  - `*.fnj.i234.me` 는 NAS(192.168.0.6)의 Nginx Proxy Manager(:8881) 하나로 들어온다.
  - 공인 IP 는 iptime 공유기 222.121.142.169 이다.
  - ⚠️ NAS 가 내려가면 `*.fnj.i234.me` 가 모두 끊긴다. 단일 장애점이다.
  - 근거: fnj:note/fnj-system-architecture, fnj:note/proxmox-services-catalog
- **Cloudflare fnj.works 길**
  - fnj.works 는 2026-11-04 에 Cloudflare 에서 구매했다.
  - Workers 가 정적 FE 를 서빙하고 프록시를 맡는다.
  - Tunnel 4개: fnj-kb, fnj-kb-dev(CT132), fnj-erp-mcp, fnj-erp-mcp-dev(VM101).
  - `*.fnj.i234.me` 를 fnj.works 로 옮기는 전환은 **보류** 상태다.
  - 근거: fnj:note/fnj-works-domain, fnj:note/infra-cloudflare-fnj-works
- **cafe24 길**
  - fnj.or.kr 은 cafe24 웹호스팅이다. 레거시 PHP 관리자, 정적 앱(/app/...), studyT 가 여기 있다.
  - 경기디지털배움터.kr 은 별도 계정(fnjdigital)이다.
  - 근거: fnj:note/fnj-system-architecture, fnj:note/cafe24-ftp-direct-edit

### 2.2 호스트

| 호스트 | 주소 | 올라가 있는 것 |
|---|---|---|
| NAS (Synology) | 192.168.0.6 | NPM, SMB 교육 공유, FTP, OpenVPN |
| Proxmox 노드 `server` | 192.168.0.200 | 아래 게스트 |
| VM101 docker | .65 | GitLab·러너, nest main :3100 / dev :3101, nest-backup :3131, WiseMapping :4001, Focalboard(구) :4000, ai-web-gen :4002, socket :5500, ERP MCP :3400/:3410 |
| CT130 | .70 | Mattermost |
| CT131 | .71 | n8n |
| CT132 | .72 | agent-runner, 셰임(@assistant), KB 서비스, cloudflared |
| CT134 | .74 | PostgreSQL 17 (erp_iam, erp_iam_dev, lesson_corpus(_dev), kb_corpus) |
| CT135 | .73 | OpenSearch, NAS 검색 |
| CT136 | .75 | svc-tools OCR |
| cafe24 | — | fnj.or.kr 웹, MariaDB fnjdev·fnjdigital·fnjcdn (레거시 라이브 DB) |

근거: fnj:note/fnj-system-architecture, fnj:note/proxmox-services-catalog, fnj:note/infra-overview, fnj:note/nest-server-repo-overview

### 2.3 슬롯 (스테이징 / 운영)

- **nest 백엔드**
  - 스테이징 dev: service-dev.fnj.i234.me → VM101 :3101, DB erp_iam_dev.
  - 운영 main: service.fnj.i234.me → :3100, DB erp_iam. 첫 prod 는 2026-09-08 이다.
  - 요청 경로: NAS NPM → VM101 edge nginx → nest blue/green.
- **레거시 MariaDB(cafe24)** 는 슬롯이 없다. 두 슬롯이 같은 라이브 DB 를 쓴다.
- **스테이징 DB 리프레시**: 매일 04:30 에 prod 사본으로 덮는다. consult 스키마만 남긴다.
- **배포 흐름**
  - dev 머지 = 스테이징 배포.
  - release → main 머지 = 운영 배포. 승인은 릴리즈 MR 머지다(인프라 관리자).
  - PG(Prisma) 마이그레이션은 CI 가 돌린다(migrate_dev / migrate_main).
- **판**: nest v1.59.0, admin v2.33.0 (2026-12-17).
- 근거: fnj:note/fnj-system-architecture, fnj:note/infra-nest, fnj:note/deploy-overview, fnj:note/deploy-migration-rules

### 2.4 nest 한 프로세스에 들어 있는 시스템

- fnj-works-admin(ERP: hr, erp 코어 org·wf, iam, eduops, staffing, fin 등)
- consult
- kiosk-pass, kiosk, kiosk-library
- workshop-gh2026 (광주하남 교원연수)
- camp (skhynix)
- odinol, unity
- service (faceswap, scoreboard)
- edu, lesson, classroom
- ERP MCP: 같은 이미지에 들어 있지만 진입점이 따로다.

근거: fnj:note/infra-nest, fnj:note/nest-server-repo-overview

### 2.5 인증

- **ERP 세션 로그인**: `/admin/auth/session/*`. 15분 JWT 와 HttpOnly 갱신 쿠키를 쓴다.
  - Campus Worker 가 `/campus/api/session/*` 를 nest 로 프록시한다.
- **옛 14일 토큰 로그인**이 남아 있는 곳: cafe24 /administrator, 근태 앱, 스크립트.
- **연동 사이트**: 허용 목록은 class(-dev).fnj.works 이다. ui(-dev).fnj.works 는 신원만 받는 등급이다(12-04).
- **비ERP 토큰 예외**: classroom, camp, sub, workshop-gh2026.
- **원칙**: fnj.works 아래 사이트는 자체 로그인을 새로 만들지 않고 ERP 세션을 쓴다.
- **두 층 구조**: 레거시 FNJ_teacher JWT + CASL 위에 IAM PG(iam 스키마)가 있다.
- 근거: fnj:note/erp-auth-session, fnj:note/fnj-system-architecture, fnj:note/nest-server-repo-overview

### 2.6 PG 업무 스키마 (2026-12-18 실측)

- 운영 `erp_iam` 사용자 스키마 21개 + public: act, agent_auth, classroom, consult, dxcheck, edu, eduops, fin, hr, iam, ins, kioskpass, mcp, mst, ntf, org, registry, staffing, survey, weekly, wf (+public). 스테이징 `erp_iam_dev` 에는 메신저 PoC `msg` 가 더 있다.
- 표 단위 상세는 같은 폴더의 `02-schema-pg.md`, 레거시 MariaDB 는 `03-schema-legacy.md`.
- lesson_corpus(교안)는 별도 DB 다.
- 근거: 운영 카탈로그 읽기 전용 실측, nest `prisma/DOMAINS.md`(main c28b8a1). 사내지식 fnj:note/fnj-system-architecture 의 16개 목록은 2026-11-11 기준이다.

---

## 3. 서비스별 상세

### 3.1 사용자용 업무 서비스

#### ① ERP Campus (강사·직원 통합관리 ERP)

- **주소**
  - 운영 `fnj.works/campus`, 스테이징 `fnj.works/campus-dev`.
  - 옛 `fnj.or.kr/administrator` 는 admin v2.31.0(12-13)부터 302 로 campus 에 넘긴다. 앱 파일은 없다.
- **대상**: 임직원(직원·근태·휴가·결재), PM. 강사는 허용 목록에 있는 기능만 쓴다(InstructorScope).
- **구조**
  - FE: fnj-works-admin (React 19, TanStack, @fnj/ui). Cloudflare Worker campus(-dev) 에 올린다.
  - BE: nestjs-server-vm `/admin/**`.
  - DB: PG erp_iam(iam, ins, eduops, staffing, org, wf, hr, fin, weekly, ntf, mst 등)과 레거시 cafe24 MariaDB fnjdev.
  - 레포: fnj-works-admin, nestjs-server-vm.
- **기능**
  - 직원, 근태, 휴가, 부서·권한, 강사 IAM, eduops 교육운영, 결재(wf), 마스터(mst), 설문(survey), 프로필 사진, 교안 관리 카드.
  - 메신저와 ERP 앱 푸시는 운영에서 꺼져 있다.
- **사용자 흐름**: Campus 세션 로그인 → 카드(TeamProject) 진입 → 도메인 화면.
- **배포**
  - admin: main 머지 → Workers campus 와 cafe24 리다이렉트. dev 머지 → campus-dev.
  - nest: release → main 머지 → blue/green.
- **상태**: 운영 (nest v1.59.0, admin v2.33.0, 12-17).
- **근거**: fnj:note/fnj-works-admin-repo-overview, fnj:note/infra-nest, fnj:note/deploy-overview, fnj:note/erp-auth-session, fnj:note/nest-server-repo-overview

#### ② 강사 가입 /regist

- **주소**: 운영 `fnj.works/regist`, 스테이징 `regist-dev`(Workers + cafe24 /regist-dev). 옛 `fnj.or.kr/regist` 는 302 로 넘긴다.
- **대상**: 신규 강사.
- **구조**: fnj-works-admin 레포에 들어 있다. BE 는 nest 다(학교 검색 `/iam/signup/schools` 등).
- **사용자 흐름**: 세부 단계는 확인 안 됨.
- **배포**: admin 과 같은 파이프라인이다.
- **상태**: 운영.
- **근거**: fnj:note/deploy-overview, fnj:note/infra-nest, fnj:note/decisions-fnj-edu-account

#### ③ 강사 서류 제출 (fnj-works-submit)

- **주소**: `fnj.works/newsac/submit`, 스테이징 `/newsac/submit-dev`.
- **대상**: 강사. 디지털새싹 서류 제출로 보이는데, 문서에는 "강사 서류 제출 SPA"라고만 적혀 있다.
- **구조**: Worker fnj-works-submit(-dev). 레포 이름과 BE 경로는 확인 안 됨.
- **사용자 흐름·배포**: 확인 안 됨.
- **상태**: 운영(목록에 있음).
- **근거**: fnj:note/infra-cloudflare-fnj-works

#### ④ 근태 앱 fnj-works (임직원 근태 v2)

- **주소**: 운영 `https://fnj.or.kr/app/fnj-works/` (12-18 실측 200), 스테이징 `/app/fnj-works-dev`.
- **대상**: 임직원. 강사는 403 을 받는다.
- **구조**
  - FE: 정적 앱, cafe24 `/www/app/fnj-works(-dev)`.
  - BE: nest `/admin/hr/*`, PG hr 스키마.
  - 레포: fnj-works.
- **사용자 흐름**: 로그인(옛 14일 토큰) → 출퇴근 체크. 본사는 위치 기반, 박물관 3곳(항공·화폐·서울로봇인공지능과학관)은 QR 이다. 실제로 쓰는 기능은 출퇴근 하나다.
- **배포**: CI 자동으로 cafe24 에 올린다. 2026-09-10 이후 커밋이 없다.
- **상태**: 운영.
- **근거**: fnj:note/fnj-works-repo-overview, fnj:note/deploy-overview, fnj:note/erp-auth-session

#### ⑤ FNJ Works 모바일 앱 (Expo)

- **패키지**: kr.or.fnj.works, kr.or.fnj.works.staging.
- **대상**: 임직원.
- **구조**: WebView 로 fnj.works/campus(-dev) 를 연다. 판 0.1.0.
- **상태**: 시험(12-10 시험 설치). 정식 배포 여부는 확인 안 됨.
- **근거**: fnj:note/android-wrap-apps-map

#### ⑥ 교안 플랫폼 fnj-lesson (class / join / FNJ CLASS)

- **주소**
  - 강사 수업 앱 `class.fnj.works`(class-dev).
  - 학생 입장 앱 `join.fnj.works`(join-dev).
  - 학생 태블릿 앱 FNJ CLASS(kr.or.fnj.lesson.student, .staging, .dev)는 join 을 연다.
- **대상**: 강사, 학생. 2026-11-27 에 태블릿 90대에 1.0.0 을 깔았다.
- **구조**
  - FE: Workers 4개(class·join × 운영·스테이징).
  - BE: nest lesson, classroom.
  - DB: lesson_corpus(_dev), 별도 DB. 스키마 변경은 CI 밖에서 한다.
  - 에셋: R2 assets.fnj.works. 학생 산출물은 NAS 에 둔다.
  - ERP 관리 화면: 카드 23(교안 목록·에셋 사전·부여·수업 현황).
- **사용자 흐름**: eduops 에서 수업·교안 등록 → 강사 배정 → 교안 부여 → 실수업 때 교실 생성 → 학생이 입장번호나 QR 로 입장 → 교안 진행(바이브 코딩은 Claude API) → 교안 끝에 만족도 설문.
- **배포**: dev → Workers -dev, main 승격은 PM 릴리즈 MR 을 인프라 관리자가 처리한다.
- **상태**: 운영. 1차 릴리즈 11-19, 운영 교안 1·2차시 11-24.
- **근거**: fnj:note/decisions-fnj-lesson, fnj:note/infra-cloudflare-fnj-works, fnj:note/deploy-overview, fnj:note/android-wrap-apps-map, fnj:note/infra-nest

#### ⑦ 교육용 계정 확인 페이지 edu-account

- **두 갈래**
  - 갈래 A(클로드, 인천 ICT): `fnj.or.kr/claude-edu(-dev)/`, cafe24 FTP 수동 업로드.
  - 갈래 B(디지털새싹 등 기수별): `fnj.works/edu-account(-dev)/`, Worker fnj-edu-account(-dev). 짧은 주소는 `fnj.works/edu-account/<코드>`.
- **대상**: 교육 사업 참가 학생과 주강사. 지급된 Claude·Gemini 계정을 확인한다.
- **구조**
  - FE 레포: fnj-edu-account(옛 fnj-claude-edu). dev 브랜치 하나, CI 없음.
  - BE: nest 공개 `/edu/claude/*`, 관리 `/admin/edu/claude/*`, PG edu 스키마.
- **사용자 흐름**: 기수 링크(토큰)로 접속 → 본인 확인(이름+휴대폰 끝4 또는 학교+이름) → 계정 정보 표시.
- **배포**: 수동. 갈래 B 는 인프라 세션에 요청한다.
- **상태**: 운영(2026-11-16 배포). 지금 운영 번들 커밋은 확인 안 됨(문서에 11-27 기준 미확인이라고 적혀 있다).
- **근거**: fnj:note/decisions-fnj-edu-account, fnj:note/fnj-works-domain, fnj:note/deploy-overview

#### ⑧ 상담 브리지 consult

- **주소**: 외부에서 보이는 화면은 없다. 웹훅 `service-dev.fnj.i234.me/consult/webhook/<토큰>`.
- **대상**: 카카오 상담톡 고객, 사업별 상담 직원(MM).
- **구조**
  - BE: nest src/consult.
  - DB: PG consult 스키마(FNJ_CST_*). 고객 실명은 레거시 fnjdev 에서 읽기 전용으로 찾는다.
  - 외부: 채널톡 SaaS.
- **사용자 흐름**: 카톡 상담톡 → 채널톡 → 웹훅 → nest → MM 사업별 스레드(dssak, teacher-training, kiosk, erp, general) → 상담원이 스레드에 답글 → 채널톡 → 카톡. 상담이 끝나면 CT132 의 sonnet 워커가 요약한다.
- **배포**: nest 와 같다.
- **상태**: 운영. 웹훅이 dev 슬롯 주소로 걸려 있다. consult 만 dev 리프레시에서 빠진다.
- **근거**: fnj:note/consult-bridge-architecture, fnj:note/fnj-system-architecture

#### ⑨ 디지털 금융범죄 체험 콘텐츠 (경기디지털배움터)

- **주소**: `fnj.or.kr/app/digital/<슬롯>`. 슬롯은 faceswap, qshing, voice, calljacking, voicechange, landing. 앱 com.fnj.digital.crime 이 이 주소를 연다.
- **대상**: 디지털배움터 교육생.
- **구조**
  - 정적 SPA 8종(Vite + React 19). 백엔드는 없다. 음성 계열만 ElevenLabs API 를 직접 부른다.
  - 레포: digital-deepfake, -qshing, -voice, -calljacking, face-swap, voice-change, digita-landing, ai_copy_voice.
- **사용자 흐름**: 학습 intro → 체험(촬영·QR·녹음) → 경고와 예방수칙 → 마무리.
- **배포**: GitLab CI → cafe24 FTP `/www/app/digital/<슬롯>`.
- **상태**: 유지. 2026-08-10 실측 문서라 지금 운영 여부는 확인 안 됨. 사업 공개 사이트는 종료됐다(⑳ 참고).
- **근거**: fnj:note/digital-baeumteo-overview, fnj:note/domain-repo-map, fnj:note/android-wrap-apps-map

#### ⑩ 오디놀 (디지털배움터 복습 앱)

- **앱**: Play com.fnj.feedback. 1만+ 설치, 2025-08-27 갱신. `letscode.co.kr/odinol2024` 를 연다.
- **구조**: BE 는 nest odinol 모듈, DB 는 fnjcdn. 정식 레포가 없고 odinol-android-app 은 임시다.
- **상태**: 유지. 갱신이 2025-08 에서 멈췄다.
- **근거**: fnj:note/contents-catalog, fnj:note/android-wrap-apps-map, fnj:note/nest-server-repo-overview

### 3.2 내부 도구

#### ⑪ Mattermost

- **주소**: `chat.fnj.i234.me` (CT130). MM 11.9.0 Team Edition.
- **대상**: 임직원 전체.
- **사내 플러그인**: kbmonitor 0.10.3, nas 0.3.1, mdviewer, group, news, memes, erpmonitor 0.4.0.
- **외부 플러그인**: Calls, Boards(focalboard), Agents(@assistant → CT132 셰임).
- **연결**: consult 스레드, n8n 알림, 리뷰봇이 MM 을 쓴다.
- **상태**: 운영.
- **근거**: fnj:note/infra-mattermost, fnj:note/proxmox-services-catalog

#### ⑫ n8n

- **주소**: `n8n.fnj.i234.me` (CT131). n8n 2.8.4, PG15.
- **역할**: Mattermost, ERP nest, Google Workspace(메일 워크플로)를 잇는 글루. 에러 알림은 MM 채널로 간다.
- **백업**: 논리 백업 04:20, vzdump, 헬스체크.
- **상태**: 운영 (11-11 실측).
- **근거**: fnj:note/n8n-overview

#### ⑬ GitLab + 러너

- **주소**: `git.fnj.i234.me`, ssh.git.fnj.i234.me (VM101). `registry.fnj.i234.me` 는 카탈로그 작성 때 502 였다.
- **역할**: 모든 레포의 원격. CI/CD 로 nest blue/green, FE lftp → cafe24, Cloudflare Workers 배포를 돌린다.
- **상태**: 운영.
- **근거**: fnj:note/proxmox-services-catalog, fnj:note/fnj-system-architecture

#### ⑭ agent-runner (CT132)

- **구성**
  - 리뷰봇과 GitLab 이벤트 허브 :8790.
  - 셰임 :8000. MM @assistant 를 처리하고, erp_readonly·legacy_query 로 읽는다.
  - claude-usage 봇 타이머. gardening 타이머는 꺼져 있다.
- **대상**: 개발자(MR 리뷰), 임직원(@assistant).
- **배포**: ct-ops 레포, CI 없음, deploy.sh.
- **상태**: 운영. 12-10 부터 주간 vzdump 대상이다.
- **근거**: fnj:note/infra-ct132-agent-runner, fnj:note/deploy-overview

#### ⑮ 사내지식 KB

- **주소**: `kb.fnj.works` / `kb-dev.fnj.works`. Tunnel → CT132.
- **DB**: CT134 kb_corpus / kb_auth_dev. 검색은 CT135 OpenSearch.
- **클라이언트**: Claude Code, Codex, 데스크톱 확장(fnj.works/kb-app). claude.ai 커넥터는 막혀 있다.
- **대상**: 운영은 재직자 전체, 스테이징은 시험 인원만.
- **배포**: 판 반영은 인프라 관리자(root)가 한다. 현재 판 9.3.36 fix2(12-11).
- **상태**: 운영.
- **근거**: fnj:note/infra-kb-service, fnj:note/infra-cloudflare-fnj-works

#### ⑯ ERP MCP

- **주소**: `erp-mcp.fnj.works` / `erp-mcp-dev.fnj.works`. Tunnel → VM101 :3400 / :3410.
- **DB**: PG mcp 스키마. nest 와는 사설 링크로 연결한다.
- **클라이언트**: Claude Code, Codex, 데스크톱 확장 .mcpb(fnj.works/erp-app).
- **계약 수**: 운영 19, 스테이징 20.
- **상태**: 운영. 운영 이미지는 v1.55.0 이다. nest 와 따로 교체한다.
- **근거**: fnj:note/infra-erp-mcp, fnj:note/infra-cloudflare-fnj-works

#### ⑰ NAS 검색

- **위치**: CT135 OpenSearch 3.9 + nori :9200, nas-slash :8765, 질의 임베더 :8766.
- **범위**: NAS 교육 공유 8종(약 21만 파일)을 키워드, 뜻, 이미지 내용으로 찾는다.
- **사용자 흐름**: 사람은 MM 앱 바 🔍 플러그인(com.fnj.nas), 에이전트는 KB nas 스킬로 같은 색인을 쓴다. 크롤러가 매일 02:00 에 돈다.
- **레포**: nas-search(원본), ct-ops apps/opensearch(배포본). CI 없음, CT135 수동 반영.
- **상태**: 운영(2026-10-01~06 구축).
- **근거**: fnj:note/nas-search-architecture, fnj:note/infra-mattermost, fnj:note/deploy-overview

#### ⑱ svc-ocr (CT136)

- **주소**: 내부 :8080, x-ocr-token 인증.
- **구조**: PaddleOCR PP-OCRv5. 동시 처리 1, 대기 8, 넘치면 429.
- **사용처**: 확인 안 됨.
- **상태**: 운영.
- **근거**: fnj:note/proxmox-services-catalog

#### ⑲ 기타 Cloudflare 내부 자원

| 자원 | 주소·구성 | 상태 |
|---|---|---|
| 비공개 파일 fnj-files(-dev) | files(-dev).fnj.works, R2 fnj-private-files(-dev), 아바타 등, ERP 신원으로 잠금 | 12-11~12 신설 |
| 디자인북 fnj-ui-book(-dev) | ui(-dev).fnj.works. fnj-ui main → fnj.or.kr/dev/ui, 태그 → npm publish | 운영 |
| fnj-works-root | fnj.works/ → 302 fnj.or.kr | 운영 |
| fnj-works-well-known | assetlinks | 운영 |
| R2 fnj-lesson-assets | assets.fnj.works | 운영 |

근거: fnj:note/infra-cloudflare-fnj-works, fnj:note/deploy-overview, fnj:note/proxmox-services-catalog

#### ⑳ 기타 VM101 도구

| 도구 | 주소 | 상태 |
|---|---|---|
| WiseMapping | mindmap.fnj.i234.me (:4001) | 운영 |
| ai-web-gen | ai-web-gen.fnj.i234.me (:4002) | PoC |
| nest-backup | :3131 | 용도 상세 확인 안 됨 |

근거: fnj:note/proxmox-services-catalog

### 3.3 키오스크·현장 장비·앱

#### ㉑ 교육용 키오스크 (웹앱 + Android)

- **웹앱 본체**: kiosk 레포, 정적 jQuery. 서브모듈 13종(cafe, table, fastfood, airport, department, library, supermarket, unmanned-shop, prepare, hospital, bus, brain, health).
- **앱**
  - Play "에프엔제이 키오스크" com.fnj.kiosk: 10만+ 설치, 평점 4.2, 2025-08-29 갱신. 어떤 주소를 여는지(소스)는 확인 안 됨.
  - 리뉴얼판 com.fnj.kiosk.renew: `fnj.i234.me/kiosk/main/index.html?device=kiosk` 를 연다.
- **BE**: nest kiosk, kiosk-library. nest 의 kiosk MariaDB 커넥션은 폐기 예정이다.
- **배포처**: kiosk 레포 문서에는 ❓ 로 남아 있다(og:image letscode.co.kr/kiosk). 최신 커밋은 2025-07-22.
- **대상**: 키오스크 교육생(고령층 등).
- **상태**: 운영. 배포 경로는 확인 안 됨.
- **근거**: fnj:note/kiosk-repo, fnj:note/contents-catalog, fnj:note/android-wrap-apps-map, fnj:note/nest-server-repo-overview

#### ㉒ 국특원 키오스크 앱

- **패키지**: com.fnj.kiosk.nise, 판 3.4.
- **여는 주소**: `www.nise.go.kr/kioskEvalEmbedded`. 외부 기관 사이트를 감싼 앱이다.
- **레포**: nise-kiosk-android-app.
- **상태**: 운영.
- **근거**: fnj:note/android-wrap-apps-map, fnj:note/domain-repo-map

#### ㉓ kioskpass (현장등록 키오스크)

- **앱**: com.fnj.kioskpass 1.0.1, BIXOLON 프린터. `fnj.or.kr/app/kioskpass/raim/` 를 연다.
- **구조**: BE 는 nest `/kiosk-pass/**`, DB 는 PG kioskpass 스키마.
- **대상**: RAIM(서울로봇인공지능과학관) 방문객. 2026-12 에 3대를 납품했다.
- **사용자 흐름**: 세부 단계는 확인 안 됨.
- **상태**: 운영.
- **근거**: fnj:note/android-wrap-apps-map, fnj:note/nest-server-repo-overview, fnj:note/kiosk-settop-krizer-candidates(검색 결과 조각만 확인)

#### ㉔ IDP 카드 프린터 앱

- **패키지**: com.idp.cardprinter. 레포 판은 1.8.8, 태블릿에 깔린 판은 1.7.5 다.
- **용도**: 국립항공박물관, 서울인공지능과학관 라임 변형. fal.ai 로 캐리커처를 만든다.
- **레포**: ai-idp-printer-app.
- **상태**: 운영. 판이 서로 다르다.
- **근거**: fnj:note/android-wrap-apps-map, fnj:note/contents-catalog

#### ㉕ 근태 QR 태블릿

- **용도**: 박물관 3곳의 QR 출퇴근(④ 근태 앱과 연동).
- **패키지·판**: 확인 안 됨.
- **근거**: fnj:note/android-wrap-apps-map, fnj:note/fnj-works-repo-overview

#### ㉖ 그 밖의 앱

- 항공 키오스크 com.fnj.kiosk.aviation: 실험 단계.
- 출처를 모르는 앱: hynixapp, SKetchAqua, dssketch.
- 근거: fnj:note/android-wrap-apps-map

### 3.4 폐기·휴면

| 대상 | 상태 | 근거 |
|---|---|---|
| skhynix 캠프 시스템 (학생 앱 kr.or.fnj.skhynix 1.0.9, 카드 키오스크 1.10.3(API 는 service-dev), `fnj.or.kr/teach-dev/`, `/gallery-dev/`, 알림톡, 명찰 QR) | 휴면. 2026-08-10 캠프 종료. dev 슬롯을 운영으로 썼다. nest camp 모듈은 남아 있다. | fnj:note/deploy-overview, fnj:note/android-wrap-apps-map, fnj:note/contents-catalog |
| 경기디지털배움터.kr (fnjdigital) | 공개 사이트 폐기. `.htaccess` 가 `/admin`·`/410.html` 밖을 410 으로 돌린다. 관리자 /www/admin, admin2022, adminRecruit 만 남았다(12-04 실측). nest digital 모듈은 "유지". | fnj:note/cafe24-ftp-direct-edit, fnj:note/fnj-works-admin-repo-overview |
| 레거시 PHP 관리자 (fnj.or.kr), studyT, ALP 부속 | 유지. nest 로 점진 이관한다. DB 는 그대로 두고 API 계층만 흡수한다. | fnj:note/legacy-php-admin-architecture, fnj:note/nest-server-repo-overview |
| cafe24 /administrator(-dev), /regist | 리다이렉트만 남음(12-13 부터 302) | fnj:note/infra-nest, fnj:note/deploy-overview |
| wiki.fnj.i234.me (wiki.js) | 2026-10-02 폐기 | fnj:note/fnj-system-architecture |
| Focalboard(구) board.fnj.i234.me | MM 내장 Boards 로 옮김. 구 컨테이너 :4000 은 아직 목록에 있다. | fnj:note/proxmox-services-catalog |
| MM 슬래시 /nas, /nas-lab | /nas 는 12-04, /nas-lab 은 12-06 폐기. 플러그인으로 대체했다. | fnj:note/infra-mattermost |
| SWA (swa-works-admin) | 2026-10-09 제거 완료(문서 간 모순은 00-README.md) | fnj:note/fnj-works-admin-repo-overview |
| 구 근태 express api.fnj.i234.me | 폐기 예정. 실제로 폐기했는지는 확인 안 됨. | fnj:note/fnj-works-repo-overview, fnj:note/deploy-overview |
| socket.fnj.i234.me (jumpinghigh :5500) | 쓰는지 확인 안 됨 | fnj:note/proxmox-services-catalog, fnj:note/domain-repo-map |
| erp-monorepo | 2025-12-29 이후 커밋 없음. 현행 여부 미정. | fnj:note/deploy-overview |
| sisec-app / server | 외부 유지보수. 상세 확인 안 됨. | fnj:note/domain-repo-map |
| fnj-purge, fnj-ddr, fnj-scad, senior-admin, ai_gen_web, fnj-works-qr, nest-prisma/contents-page(alp) | 레포 매핑만 있다. 운영 상태는 확인 안 됨. | fnj:note/domain-repo-map |
| 운영 시스템 목록의 SW미래채움 강사 출퇴근 `fnj/cr-works`, 안전관리 서약서 `dssak-safety-mailmerge` | 2026-08 스냅샷. 지금 상태는 확인 안 됨. | fnj:note/contents-catalog |

---

## 4. 서비스 간 데이터 흐름

```
[사용자]
 ├─ 임직원 ──> fnj.works/campus (Worker) ─proxy─> service.fnj.i234.me ─NAS NPM─> VM101 nginx ─> nest(blue/green)
 ├─ 임직원 ──> fnj.or.kr/app/fnj-works (cafe24) ────────────────────────────────> nest /admin/hr
 ├─ 강사/학생 ─> class/join.fnj.works (Worker) ─────────────────────────────────> nest lesson/classroom
 ├─ 고객 카톡 ─> 채널톡 ─웹훅─> nest consult ─> MM 스레드 ─> 상담원 ─> 채널톡 ─> 카톡
 └─ 에이전트 ─> kb / erp-mcp.fnj.works (Tunnel) ─> CT132 KB / VM101 ERP MCP ─사설─> nest

nest ──> PG CT134 erp_iam(운영) | erp_iam_dev(스테이징)   (Prisma: iam·ins·eduops·hr·org·wf·fin·consult·kioskpass …)
     ──> cafe24 MariaDB fnjdev·fnjdigital·fnjcdn        (TypeORM, 슬롯 구분 없는 라이브)
     ──> 알리고 알림톡, NAS FTP(파일 영속화)
```

- **consult**: nest 가 PG consult 에 저장한다. 고객 실명은 fnjdev 에서 읽기 전용으로 찾는다. 요약은 CT132 워커가 한다. (fnj:note/consult-bridge-architecture)
- **registry_sync**: CT135 에서 PG registry 스키마로 동기화한다. (fnj:note/fnj-system-architecture)
- **MM @assistant**: CT132 셰임이 erp_readonly 와 legacy_query 로 읽는다. (fnj:note/fnj-system-architecture, fnj:note/infra-mattermost)
- **스테이징 리프레시**: 매일 04:30 에 erp_iam 을 erp_iam_dev 로 덮는다. consult 는 빼고 덮는다. (fnj:note/fnj-system-architecture)
- **교안**: eduops(수업) → lesson(교안 부여) → classroom(실수업) → NAS(학생 산출물). 에셋은 R2 를 쓴다. (fnj:note/decisions-fnj-lesson)
- **NAS 검색**: NAS SMB → CT135 크롤러(매일 02:00) → OpenSearch. 사람은 MM 플러그인, 에이전트는 nas 스킬로 조회한다. (fnj:note/nas-search-architecture)
- **n8n**: MM, nest, Google Workspace 사이를 자동화한다. (fnj:note/n8n-overview)
- **CI/CD**: GitLab → nest blue/green. FE 는 lftp → cafe24, 또는 wrangler → Cloudflare Workers. (fnj:note/fnj-system-architecture, fnj:note/deploy-overview)
- **edu-account**: 시트를 관리 API 로 적재 → PG edu → 공개 `/edu/claude/*` 에서 조회한다. (fnj:note/decisions-fnj-edu-account)

---

## 5. 확인하지 못한 것

1. 강사 서류 제출(fnj-works-submit): 레포, BE 경로, 대상 사업, 사용자 흐름.
2. 강사 가입 /regist 의 단계별 흐름.
3. kioskpass 의 사용자 흐름과 납품 현장 운영 현황.
4. Play 키오스크 com.fnj.kiosk 가 여는 주소(소스), kiosk 웹앱의 실제 배포처.
5. 근태 QR 태블릿의 패키지와 판.
6. 구 근태 express(api.fnj.i234.me)를 실제로 폐기했는지.
7. 디지털 금융범죄 체험 콘텐츠의 지금 운영 여부(문서 기준일 2026-08).
8. socket(jumpinghigh), nest-backup :3131, svc-ocr 의 실제 사용처.
9. FNJ Works 모바일 앱의 정식 배포 계획.
10. edu-account 운영 번들의 현재 커밋(문서 스스로 미확인이라고 적음).
11. erp-monorepo, sisec, fnj-purge, fnj-ddr, fnj-scad, senior-admin, ai_gen_web, cr-works, dssak-safety-mailmerge 의 현재 상태.
12. registry.fnj.i234.me 502 가 지금도 그런지.
13. OpenSearch(CT135), svc-tools(CT136)의 vzdump 등록 여부. CT132 는 12-10 에 등록됐다.
14. 고객과 외부(학교·기관)가 쓰는 공개 웹사이트(fnj.or.kr 홈 등)의 구성. 이번에 읽은 문서에서는 다루지 않았다.
