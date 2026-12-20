# FNJ 서비스·DB 스키마 정리 (2026-12-18)

| 파일 | 내용 | 근거 |
|---|---|---|
| `01-services.md` | 서비스 32건의 구조·대상·프로세스·상태. 공통 인프라(진입점·호스트·슬롯·인증), 서비스 간 데이터 흐름, 확인 못 한 것 14건 | 사내지식 문서 29건 |
| `02-schema-pg.md` | ERP PostgreSQL `erp_iam`(운영): 스키마 21개(+public), 표·뷰 221개, 칸 2,523개, PK·FK·UNIQUE, enum, 스키마 간 FK, 운영·스테이징 차이 | **운영 DB 카탈로그 실측**(읽기 전용) + nest `prisma/DOMAINS.md` |
| `03-schema-legacy.md` | 레거시 MariaDB(cafe24 fnjdev·fnjdigital·kiosk): 엔티티 108개 | nest TypeORM 엔티티 정적 분석. **DB 실측 아님** |
| `04-attendance.md` | **근태 업무 전체**: 15개 프로세스(출퇴근 위치·QR, 리포트, 수기·수정·이력, 휴가, 야근, 월 마감, 공휴일, 권한, 카드, 모바일 홈, 비상연락처, 이관)마다 화면·API·읽고 쓰는 표·칸을 함께. 결정·미결 안건·사고·장부, PG 표 24개 칸 정의 | 3개 레포 코드 + 운영 PG 집계 실측(2026-12-18) + 사내지식 문서 30여 건 |
| `05-코드매칭.md` · `match.html` | 마스터 38·공통코드 72그룹과 운영 시스템(mst 거울·PG 칸·enum·레거시)의 매칭 단계(연결됨·같은 뜻 칸·후보·없음), 시스템에만 있는 코드 칸, enum 값 비교. `match.html` 은 브라우저로 여는 단독 화면 | 위 02~04 + `master-code/` 를 `python scripts/build_match.py` 로 묶음. **이름·뜻으로 판단한 매칭이며 varchar 칸의 실제 값은 읽지 않음** |
| `06-erd.md` · `erd.html` · `erd-분류배정.csv` | 전체 시스템 ERD(개발자용) — **분류표 기준**: 대분류 사이 연결, 모듈(중분류)별 표 배정과 분류표 '현재 ERP' 어긋남(⚠), 대분류별 ERD(모듈 = 열), 마스터·공통코드 칸(★ 마스터 키 = 코드 원장 표의 키는 강조, 코드 칸은 늘 표시), 레거시 ↔ 새 시스템 다리. `erd.html` 은 표를 눌러 연결을 따라가는 단독 화면 | 02·03 + 분류표 `data/` + 표→모듈 배정 CSV(초안, 사람이 고침) + 코드↔칸 대응표 `scripts/code_links.py`(05 와 같은 표)를 `python scripts/build_erd.py` 로 묶음. **FK 는 실측, 값 참조(점선)는 칸 이름 규칙으로 찾은 추정, 레거시는 코드 기준** |

## 한 장 요약

- **사용자 진입점 세 갈래**: Cloudflare `*.fnj.works`(ERP Campus, 교안, KB, MCP) · cafe24 `fnj.or.kr`(근태 앱, 레거시 PHP, 키오스크 웹) · NAS NPM `*.fnj.i234.me`(API, GitLab, Mattermost, n8n).
- **백엔드는 nest 하나**(VM101, 운영 :3100 / 스테이징 :3101). ERP, 근태, 상담, 키오스크, 교안 수업 등이 모두 한 프로세스에서 돈다.
- **저장소 두 개**: 신규 도메인은 PG(CT134, 스키마 21개, 슬롯마다 DB가 따로 있다). 레거시 MariaDB(cafe24)는 스테이징·운영·로컬이 **같은 라이브 DB**를 쓴다.
- 행 수가 많은 스키마(추정치): staffing 약 10만, hr 약 5.4만, classroom 약 1.8만, kioskpass 약 1만.

## 실측하면서 확인한 것

- 운영 PG 업무 스키마는 21개다(+public). 사내지식 아키텍처 문서에는 16개로 적혀 있었다(2026-11-11 기준). 그 뒤 agent_auth, classroom, dxcheck, mcp, mst, survey 가 늘었다.
- `mst`(마스터 코드 거울)는 운영에 이미 있다(표 6개). 그런데 레포 `DOMAINS.md` 에는 상태가 `dev`(스테이징에만 있음)로 적혀 있다.
- 메신저 PoC `msg` 는 스테이징에만 있다(표 8개). 운영에만 있는 표는 없다.

## 문서끼리 어긋나는 점 (사내지식, 정리 필요)

1. ERP 화면 주소: 아키텍처 문서는 `fnj.or.kr/administrator` 라고 적었다. infra-nest 문서는 12-13부터 `fnj.works/campus` 로 302 전환한다고 적었다.
2. SWA: 한 문서는 2026-10-09 제거 완료라고 적었다. infra-nest(12-17)는 아직 이미지 구성에 있다고 적었다.
3. CT132 백업: 한 문서는 12-10부터 백업 대상이라고 적었다. 다른 문서 셋은 아직 "미등록"이라고 적었다.
4. 구 근태 express(`api.fnj.i234.me`)는 2026-10-19 결정으로 "결정권자 직접 지시 때만 중지"이고, 지금 떠 있는지는 확인되지 않았다. 근태 앱의 `.env` 에는 아직 남아 있다(실제 호출은 nest 만, `04-attendance.md` 12절).
5. consult 문서의 "운영 슬롯 = dev", "마이그레이션 수동" 은 낡은 서술이다. 지금은 CI 가 마이그를 실행한다.
6. NAS 검색 문서는 `/nas` 슬래시 명령을 안내한다. 그런데 이 명령은 12-04에 폐기됐다.

## 범위 밖으로 둔 것

- MariaDB 실측: 자격이 nest `.env`(GitLab Secure Files)에만 있다. 이 파일은 디스크로 받지 않았다.
- `lesson_corpus`(교안 DB): 공용 러너가 erp_iam 계열만 받는다. 레포의 `prisma/lesson/schema.prisma`(db pull 결과)로 대신 볼 수 있다.
