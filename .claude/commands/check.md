---
description: 분류표를 data로 내보내고 검사한 뒤 결과를 알려 줌
---
1. `python scripts/export_data.py`를 실행합니다.
2. `python scripts/check.py`를 실행합니다.
3. 결과를 한국어로 짧게 알려 줍니다: 판, 대분류·중분류·세분류·메뉴 수, 오류(코드 중복, 상위 없는 코드, 메뉴 코드 없음, 목록 밖 값)와 경고.
4. `git diff --stat data/`로 지난 커밋과 달라진 줄 수를 덧붙입니다.
