# FNJ 통합 ERP 분류체계

에프엔제이 통합 ERP의 업무 분류(대분류 › 중분류 › 세분류)와 사업별 메뉴를 관리하는 저장소입니다.
기준본은 **v7.0**(대분류 19 · 중분류 158 · 세분류 648 · 메뉴 174)입니다.

## 폴더

| 폴더 | 무엇이 들어 있나 | Git에 올리나 |
|---|---|---|
| `taxonomy/` | 기준 엑셀 `FNJ_통합ERP_분류체계_v7.1.xlsx` — **원본은 이 파일 하나** | 올림 |
| `data/` | 엑셀에서 뽑은 CSV·JSON(변경 내용을 Git에서 줄 단위로 보려고) | 올림 |
| `viz/` | 분류체계 구조도(`index.html`)와 ERP Map(`ERP_map.html`) | `index_단독.html`만 빼고 올림 |
| `erp-map/` | ERP Map 앱 코드와 서버(원본 FNJ_ERP_Map v4.0), 분류 데이터는 현행 판 | 서버 데이터(`data/`)만 빼고 올림 |
| `master-code/` | ERP 필수 구분값(직원 구분·상태 등) 제안 정리본과 `master_code.csv` — 확정되면 기준코드 시트로 옮김 | 올림 |
| `docs/` | 판별 요약·바탕 자료 요약, 파트별 설계 문서(`설계/`), 결정 기록(`결정/`) | 올림 |
| `scripts/` | 내보내기·검사·시각화 만들기 스크립트 | 올림 |
| `raw/근태/` | 근태 로우 데이터(규정, 근무표, 집계표, 월마감, 연차·대휴 원장) | **안 올림** |
| `raw/회사문서/` | 회사 문서 로우 데이터(사규, 정관, 인증서, 조직도, 계약서 등) | **안 올림** |
| `raw/_민감/` | 주민번호·신분증·통장사본·인사기록이 든 파일 | **절대 안 올림** |

`raw/` 안의 파일은 `.gitignore`로 막혀 있습니다. 로우 데이터에서 뽑아 개인정보를 지운 결과만 `data/` 아래에 두고 올립니다.

## 처음 한 번

```bash
pip install openpyxl
git remote add origin <GitHub 저장소 주소>   # 비공개 저장소 권장
```

VS Code에서 이 폴더를 열면 추천 확장(Live Server, Excel Viewer, Python, Claude Code)을 설치하라고 안내합니다.

## 고치는 순서

1. `taxonomy/`의 엑셀을 고칩니다(대분류·중분류가 바뀌면 새 판 파일 `v8.0`, 세분류·설명만 바뀌면 `v7.1`).
2. `python scripts/export_data.py` — `data/`의 CSV·JSON을 다시 만듭니다.
3. `python scripts/check.py` — 코드 중복, 상위 없는 코드, 개수를 검사합니다.
4. `python scripts/build_viz.py` — 인터넷 없이 여는 시각화 사본 `viz/index_단독.html`을 만듭니다.
5. `python scripts/build_erp_map.py` — ERP Map에 현행 분류를 넣어 `viz/ERP_map.html`을 다시 만듭니다(Node.js 필요).
6. 커밋합니다. 엑셀 차이는 `data/*.csv` 변경으로 확인합니다.

VS Code에서는 `Ctrl+Shift+P` → `Tasks: Run Task`로 2~5를 실행할 수 있습니다.
Claude Code에서는 `/check`, `/export`, `/new-version` 명령을 씁니다(`.claude/commands/`).

## 시각화 보기

- **VS Code Live Server**: `viz/index.html`을 열고 `Go Live` → 페이지가 `taxonomy/`의 엑셀을 직접 읽고, 15초마다 바뀌었는지 확인합니다. 새 판(`v7.1`, `v8.0`)이 생기면 자동으로 넘어갑니다.
- **파일 하나로 보기**: `python scripts/build_viz.py` 뒤 `viz/index_단독.html`을 더블클릭합니다(메신저로 보내기 좋음).
- 페이지의 **엑셀 열기** 버튼으로 다른 판을 골라 볼 수도 있습니다.
- **ERP Map**: `viz/ERP_map.html`을 더블클릭(또는 Live Server에서 함께 열기). 구조도와 같은 현행 분류(v7.1)를 쓰며, 분류 탐색·전체 지도·사업별 비교·개발 관리 화면에서 검토 의견·개발 상태·담당자를 기록합니다. **시각화** 탭은 viz 구조도(구조도·마인드맵·원형·목록)를 그대로 안에 띄웁니다(웹서버로 열면 `viz/index.html`, 파일로 열면 `viz/index_단독.html` — 단독 사본은 `python scripts/build_viz.py`로 만듦). 여러 사람이 함께 쓰려면 `erp-map/Start-FNJ.cmd`로 서버를 띄웁니다(`erp-map/README_저장소.md`).
