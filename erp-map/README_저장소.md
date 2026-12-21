# erp-map — FNJ ERP Map 앱 (저장소판)

`FNJ_ERP_Map_v4.0`의 앱 코드를 그대로 가져오고, 분류 데이터(`seed.json`)만 현행 분류표(v7.0)로 바꾼 것입니다.
앱 자체 설명(권한, 서버 실행, 엑셀·백업)은 같은 폴더의 `README.md`(원본 v4.0 설명)를 따릅니다.

| 파일 | 설명 |
|---|---|
| `seed.json` | `python scripts/build_erp_map.py`가 현행 엑셀로 만듦 — 직접 고치지 않음 |
| `version.txt` | seed를 만든 분류표 판(예: v7.0). 화면 판 표시·브라우저 저장 이름·백업 파일 이름에 씀 |
| `build.cjs` | 원본을 고쳐 판 번호를 반영하고 `viz/ERP_map.html`로 내보냄 |
| `db.cjs` | 데이터베이스 `data/FNJ_ERP.sqlite`를 만들고 읽고 씀. `node db.cjs`로 단독 실행하면 DB를 만들고 개수를 보여 줌 |
| `server.cjs` | 원본에서 저장 부분만 바꿈 — 분류 전체를 JSON 한 칸에 넣던 것을 아래 `ERP_` 표에 나눠 읽고 씀 |
| `test.cjs` | 저장한 내용이 `ERP_` 표에 들어가는지도 확인 |
| `data/` | `FNJ_ERP.sqlite`(계정·이력 포함) — **Git에 올리지 않음** |
| `web/` | 같은 앱의 웹판(PHP + MySQL) — cafe24 `erp_map` 폴더에 올림. 아래 '웹판' 참고 |

## 데이터베이스 `data/FNJ_ERP.sqlite`
처음 열 때 비어 있으면 `seed.json`(현행 분류표)으로 채웁니다. 예전 서버 파일 `data/fnj.sqlite`가 있으면 그 내용과 계정을 대신 옮겨 옵니다(예전 파일은 그대로 둠). 이미 채워진 DB는 다시 채우지 않습니다.

| 표 | 내용 |
|---|---|
| `ERP_LARGE` · `ERP_MIDDLE` · `ERP_SMALL` | 대·중·세분류. 세분류의 `usage`(국가사업·CX·일반사업 3자리, 2 ● / 1 ○ / 0 없음)는 `usage_national`·`usage_cx`·`usage_general` 열로도 나뉨 |
| `ERP_LOG` | 변경·제안·검토 의견 기록(한 건 전체는 `entry` 열에 JSON) |
| `ERP_PENDING` | 승인 대기 중인 제안 번호 |
| `ERP_USERS` | 계정(비밀번호는 암호화해 저장) |
| `ERP_MASTER_INPUT` | '마스터코드 설정' 탭의 입력(값 추가·고침·새 묶음, 입력한 사람, 상태: 검토 대기·반영·반려, 결정 메모). 반영 여부는 저장소에서 `scripts/master_inbox.py`가 동기화 키로 정함 |
| `ERP_MASTER_ANSWER` | '마스터코드 설정 › 확인할 것' 질문에 받은 응답(질문 키, 고른 것, 응답, 응답한 사람·때). 로그인한 사람 누구나 응답. 저장소로는 `scripts/master_inbox.py answers --save`로 받아 감 |
| `ERP_CODE_GROUP` · `ERP_CODE` | '공통코드(Dictionary) 관리' 탭의 그룹과 값. 값은 `UNIQUE(group_code, code)`, 지우지 않고 `use_yn`을 N으로 둠 |
| `ERP_CODE_LOG` | 공통코드를 누가 언제 어떻게 바꿨는지(앞뒤 값 JSON) |
| `ERP_META` | `rev`(변경 번호), `version`(채운 분류표 판), 채운 출처·시각 |
| `ERP_V_SMALL` | 보기 전용 — 세분류에 대·중분류 이름과 ●○ 표시를 붙인 한글 열 이름 표 |

- 화면으로 보기: `Start-FNJ.cmd` → http://127.0.0.1:47821/ (서버가 이 DB를 읽어 보여 줌)
- 표로 보기: DB Browser for SQLite 같은 SQLite 도구로 `data/FNJ_ERP.sqlite`를 엶. 서버가 켜져 있을 때는 읽기만 합니다.
- 분류표가 새 판으로 바뀌어도 DB는 저절로 바뀌지 않습니다. 새 판으로 시작하려면 서버를 끄고 `data/`를 따로 보관한 뒤 다시 실행합니다.

## 쓰는 법
- **내 PC에서**: `viz/ERP_map.html`을 Chrome·Edge로 엽니다. 편집 내용은 그 브라우저에 저장됩니다(v4.0 파일과 저장 공간이 따로라 섞이지 않음).
- **여러 사람이**: 이 폴더에서 `Start-FNJ.cmd`(또는 `node server.cjs`) → http://127.0.0.1:47821/
  - 이미 v4.0 서버를 쓰던 `data/fnj.sqlite`가 있으면 그 데이터를 `FNJ_ERP.sqlite`로 옮겨 엽니다. v7.0으로 시작하려면 서버를 끄고 `data/`를 따로 보관한 뒤 다시 실행합니다.

## 웹판 (cafe24, https://fnjdev.cafe24.com/erp_map/)
로컬판과 **화면·표·규칙이 같습니다.** 화면은 같은 `app.js`를 쓰고(서버 주소를 `api/`로 상대 주소로 부름), 표 이름·열은 `db.cjs`와 같은 `ERP_…`입니다.

| 로컬판 | 웹판 | 같게 맞출 것 |
|---|---|---|
| `server.cjs` (Node) | `web/api.php` | 요청·응답·오류 문구 |
| `core.js` 검사·반영 | `web/_lib/model.php` | 고치면 둘 다 고침 |
| `db.cjs` (SQLite) | `web/_lib/store.php` (MySQL) | 표 이름·열 |
| `dict.cjs` (공통코드) | `web/_lib/dict.php` | 표·검사 규칙·오류 문구 |

- 웹판에만 있는 표: `ERP_SESSIONS`(로그인 세션), `ERP_ATTEMPTS`(로그인 실패 횟수). 로컬판은 이 둘을 메모리에 둡니다.
- `ERP_DUTY`(업무 책임자·대체자·개발 담당·기한): 설계 산출물의 **정책 결정대장**에서 결정·대분류·중분류마다 배정합니다. 편집자 이상이 고치고 조회자는 보기만 하며, 고칠 때마다 한 줄씩 쌓습니다(지금 값은 마지막 줄). 비운 칸은 위 분류의 값을 따르고, 세분류는 `ERP_SMALL.assignee`(개발 관리의 담당자)를 씁니다. 사람 이름은 여기에만 두고 저장소에 적지 않습니다.
- `ERP_DECISION_MARK`(검토가 끝났는지 사람이 바꾼 판단): 상태는 `review.js`가 의견을 읽어 저절로 정합니다(완료·진행). 검토의견 입력과 정책 결정대장이 이 파일과 이 표를 함께 써서 늘 같게 보입니다. 편집자 이상이 이유를 적고 바꿀 수 있고, 새 의견이 오면 풀립니다.
- `ERP_DECISION_REVIEW`(사내 결정 검토 의견): '마스터코드 검토' > 근거등록 > 사내 결정의 **입력하기** → **검토의견 입력** 화면에서 저장합니다. 로그인한 사람 누구나 남기고, 검토자 계정·이름·권한·시각을 함께 쌓으며 고치거나 지우지 않습니다. 결정 목록은 `docs/결정/결정_목록.json`(`python scripts/make_decision_list.py`가 만듦, 016·017은 뺌)을 빌드 때 넣습니다. 저장소로는 동기화 키로 `masterinbox`의 `reviews`를 받아 갑니다.
- **회원관리**(오른쪽 위, 관리자 계정에만 보임): 일반 회원(편집자·조회자) 계정 등록, 사용 중지·재개. 관리자 계정은 여기서 만들지 않습니다.
- 로그인 세션은 아무 조작이 없으면 **20분** 뒤 풀립니다(`server.cjs`의 `IDLE_MS`, `web/api.php`의 `SESSION_IDLE_MS`). 사람이 쓴 요청마다 20분 연장되고, 25초마다 하는 자동 새로고침은 최근 30초 안에 클릭·입력·스크롤이 없으면 연장하지 않습니다.
- 처음 열 때 MySQL에 표가 없으면 만들고 `seed.json`(현행 판)으로 채웁니다. 로컬 DB 내용은 옮기지 않습니다.
- 첫 관리자 계정: `…/erp_map/?setup=<설정 키>`로 들어가면 그 브라우저에서만 계정 만들기 화면이 열립니다. 설정 키는 `web/_lib/config.php`의 `setup_key`에 있습니다.
- 올리기: `node erp-map/web/deploy.cjs <계정 정보 파일>` — `config.php`가 없으면 계정 정보로 만들고(**Git에 안 올림**), 화면을 로컬판과 같게 만들어 FTP로 올립니다.
- 비밀번호 저장 방식이 달라서(로컬 scrypt, 웹 bcrypt) 계정은 따로 만듭니다.
- **시각화 탭**: 로컬판 `GET /viz`(server.cjs)와 웹판 `viz.php`가 로그인한 사람에게만 viz 단독 사본(엑셀을 넣어 둔 구조도·마인드맵·원형·목록)을 줍니다. 올리기 전에 `python scripts/build_viz.py`로 `viz/index_단독.html`을 만들어 두면 `deploy.cjs`가 `_lib/viz.html`로 올립니다. 그림 도구는 CDN(cdnjs·jsdelivr)에서 받습니다.
- **공통코드(Dictionary) 관리 탭**: 성별·신청 상태처럼 고르기만 하는 값을 로그인한 사람 누구나(조회자 포함) 바로 고치고 더합니다(내 PC판은 보기만). 2026-12-18부터 조회자도 고칠 수 있게 바꿨습니다. 처음 값과 '만들면 안 되는 마스터' 목록은 `master-code/common_code.json`(`python scripts/build_common_code.py`가 만듦)이며, DB에 없는 그룹만 통째로 더하고(같은 이름 그룹이 있으면 건너뜀) 이미 있는 그룹·값은 건드리지 않습니다. 이미 있는 값을 고칠 때는 같은 파일의 `patches`(일괄 수정)를 DB마다 한 번만 넣는데, 바꾸기 전 값이 그대로인 칸만 바꾸고 이력에 남깁니다(적용 표시는 `ERP_CODE_LOG`의 `_PATCH` 줄). 그 뒤에는 DB가 원본입니다. 종류는 진행 상태·판정·등급·사유·종류·구분·신고·외부 코드·공용값 6개입니다. 전사 마스터(M01~M12·C01~C23)와 이름·코드가 같은 그룹은 서버가 막습니다.
- **코드 반영 분포도**(머리글 맨 위 버튼, 로그인 필요): `docs/시스템현황/match.html`(`python scripts/build_match.py`가 만듦)을 로컬판 `GET /match`·웹판 `match.php`가 줍니다. 마스터·공통코드가 운영 시스템(mst 거울·PG 칸·enum·레거시)에 어디까지 이어졌는지 보입니다. **현행화 진행** 버튼은 ① 웹판 공통코드(DB)를 그 자리에서 다시 읽어 매칭을 다시 그리고 ② '운영 PG 다시 읽기' 요청을 `ERP_MATCH_REQUEST`에 '대기'로 남깁니다(대기 중이면 하나만). 운영 PG는 사내망에만 있으므로 ②는 사내망 PC에서 처리합니다: nest 조회 틀로 `scripts/match_catalog.sql`을 `--db=erp_iam`(읽기만)으로 돌려 json으로 저장 → `python scripts/refresh_match.py --catalog <json>`(대기 요청 확인 → 다시 만들기 → `deploy.cjs --only=match` → 요청을 완료·실패로). `--catalog` 없이 돌리면 `02-schema-pg.md` 기준으로 다시 만듭니다.
- **설계 산출물**(머리글 맨 위 버튼, 로그인 필요): `docs/설계/`(전사 산출물·파트 설계)·`docs/결정/`·`data/04_사업별메뉴.csv`를 한 화면으로 봅니다. 로컬판 `GET /design`은 요청마다 원본을 다시 읽으므로 문서를 고치고 새로고침하면 바뀝니다. 웹판 `design.php`는 배포할 때 만든 사본(`_lib/design.html`)이라 `node erp-map/web/deploy.cjs <계정 정보 파일> --only=design`으로 올려야 문서 변경이 보입니다. 분류·공통코드의 이름과 결정 검토 의견은 두 판 모두 ERP Map DB에서 25초마다 받아, 기준판(엑셀)과 달라진 코드를 '바뀜'으로 표시합니다(본문 글은 고치지 않음). 그림 도구(Mermaid 11.17.2)는 CDN(jsdelivr)에서 받고, `vendor/marked.cjs`(12.0.2, MIT)가 md를 화면으로 바꿉니다. 서버 없이 볼 사본: `node erp-map/design.cjs <출력 경로>`.
- **공통코드 입력·수정한 사람**: 값 표에 '입력'(처음 넣은 사람·때)과 '최근 수정'(마지막 고친 사람·때) 칸, 변경 이력의 '누가'에 아이디를 함께 보입니다. 엑셀 내려받기에도 입력한 사람·때가 들어갑니다.
- **모듈개발 탭**: 빌드(`build.cjs`) 때 `module-dev/<id>.json`(과 `<id>.schema.sql`)을 페이지에 넣습니다. 모듈의 필수 데이터·프로세스·마스터코드 연계(마스터코드 지금 값과 나란히)·검증·권한·미결정을 보이고, AI 개발 명세(.md)·명세 데이터(.json)·테이블 초안(.sql)을 브라우저에서 만들어 내려받게 합니다. 서버 저장은 없고, 새 묶음 제안은 마스터코드 입력(`ERP_MASTER_INPUT`)으로 올립니다. 자세한 것은 `module-dev/README.md`.
- **새 판 데이터 반영**: 웹판 DB는 처음 한 번만 `seed.json`으로 채웁니다. 새 판을 올린 뒤 기존 DB에 반영하려면 관리자가 화면의 '데이터 → 엑셀 일괄 반영'으로 새 판 엑셀을 넣습니다(검토 의견·개발 상태는 유지).

## 원본과 다른 점
- 분류: v4.0(18 · 143 · 522) → v7.1(19 · 158 · 648, 현재 상태는 FNJ Campus 점검값). 채널·대외 발신(CH) 등 포함
- 앱에 칸이 없는 v6.0 이후 열(현재 ERP·이관 방식·현장 요청)은 소분류 비고 앞에 붙여 보이게 했습니다.
- 앱 화면의 엑셀 일괄 업데이트는 v7.0 '전체 분류표'도 그대로 읽습니다(앞 15열 순서가 같음).
