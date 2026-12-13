# erp-map — FNJ ERP Map 앱 (저장소판)

`FNJ_ERP_Map_v4.0`의 앱 코드를 그대로 가져오고, 분류 데이터(`seed.json`)만 현행 분류표(v7.0)로 바꾼 것입니다.
앱 자체 설명(권한, 서버 실행, 엑셀·백업)은 같은 폴더의 `README.md`(원본 v4.0 설명)를 따릅니다.

| 파일 | 설명 |
|---|---|
| `seed.json` | `python scripts/build_erp_map.py`가 현행 엑셀로 만듦 — 직접 고치지 않음 |
| `version.txt` | seed를 만든 분류표 판(예: v7.0). 화면 판 표시·브라우저 저장 이름·백업 파일 이름에 씀 |
| `build.cjs` | 원본을 고쳐 판 번호를 반영하고 `viz/ERP_map.html`로 내보냄 |
| `db.cjs` | 데이터베이스 `data/FNJ_ERP.sqlite`를 만들고 읽고 씀. `node db.cjs`로 단독 실행하면 DB를 만들고 개수를 보여 줌 |
| `server.cjs` | 원본에서 저장 부분만 바꿈 — 분류 전체를 JSON 한 칸에 넣던 것을 아래 `FNJ_ERP_` 표에 나눠 읽고 씀 |
| `test.cjs` | 저장한 내용이 `FNJ_ERP_` 표에 들어가는지도 확인 |
| `data/` | `FNJ_ERP.sqlite`(계정·이력 포함) — **Git에 올리지 않음** |

## 데이터베이스 `data/FNJ_ERP.sqlite`
처음 열 때 비어 있으면 `seed.json`(현행 분류표)으로 채웁니다. 예전 서버 파일 `data/fnj.sqlite`가 있으면 그 내용과 계정을 대신 옮겨 옵니다(예전 파일은 그대로 둠). 이미 채워진 DB는 다시 채우지 않습니다.

| 표 | 내용 |
|---|---|
| `FNJ_ERP_LARGE` · `FNJ_ERP_MIDDLE` · `FNJ_ERP_SMALL` | 대·중·세분류. 세분류의 `usage`(국가사업·CX·일반사업 3자리, 2 ● / 1 ○ / 0 없음)는 `usage_national`·`usage_cx`·`usage_general` 열로도 나뉨 |
| `FNJ_ERP_LOG` | 변경·제안·검토 의견 기록(한 건 전체는 `entry` 열에 JSON) |
| `FNJ_ERP_PENDING` | 승인 대기 중인 제안 번호 |
| `FNJ_ERP_USERS` | 계정(비밀번호는 암호화해 저장) |
| `FNJ_ERP_META` | `rev`(변경 번호), `version`(채운 분류표 판), 채운 출처·시각 |
| `FNJ_ERP_V_SMALL` | 보기 전용 — 세분류에 대·중분류 이름과 ●○ 표시를 붙인 한글 열 이름 표 |

- 화면으로 보기: `Start-FNJ.cmd` → http://127.0.0.1:47821/ (서버가 이 DB를 읽어 보여 줌)
- 표로 보기: DB Browser for SQLite 같은 SQLite 도구로 `data/FNJ_ERP.sqlite`를 엶. 서버가 켜져 있을 때는 읽기만 합니다.
- 분류표가 새 판으로 바뀌어도 DB는 저절로 바뀌지 않습니다. 새 판으로 시작하려면 서버를 끄고 `data/`를 따로 보관한 뒤 다시 실행합니다.

## 쓰는 법
- **내 PC에서**: `viz/ERP_map.html`을 Chrome·Edge로 엽니다. 편집 내용은 그 브라우저에 저장됩니다(v4.0 파일과 저장 공간이 따로라 섞이지 않음).
- **여러 사람이**: 이 폴더에서 `Start-FNJ.cmd`(또는 `node server.cjs`) → http://127.0.0.1:47821/
  - 이미 v4.0 서버를 쓰던 `data/fnj.sqlite`가 있으면 그 데이터를 `FNJ_ERP.sqlite`로 옮겨 엽니다. v7.0으로 시작하려면 서버를 끄고 `data/`를 따로 보관한 뒤 다시 실행합니다.

## 원본과 다른 점
- 분류: v4.0(18 · 143 · 522) → v7.0(19 · 158 · 648). 채널·대외 발신(CH) 등 포함
- 앱에 칸이 없는 v6.0 이후 열(현재 ERP·이관 방식·현장 요청)은 소분류 비고 앞에 붙여 보이게 했습니다.
- 앱 화면의 엑셀 일괄 업데이트는 v7.0 '전체 분류표'도 그대로 읽습니다(앞 15열 순서가 같음).
