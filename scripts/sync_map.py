# -*- coding: utf-8 -*-
"""설계·결정 문서를 고친 뒤 ERP Map과 맞추기 — 한 번에 돌림

1) make_design_docs.py    두 폴더 README의 목록
2) make_decision_list.py  ERP Map '검토의견 입력' 화면의 결정 목록
3) erp-map/build.cjs      viz/ERP_map.html(내 PC판)
4) check.py               분류표와 결정 목록이 맞는지 검사
설계 산출물 화면(/design)은 요청받을 때 문서를 바로 읽으므로 따로 만들 것이 없음.
로컬 서버가 켜져 있었다면 결정 목록은 서버를 다시 켜야 보이고, 웹판은 erp-map/web/deploy.cjs로 올려야 바뀜(이 스크립트는 올리지 않음).

사용법: python scripts/sync_map.py
"""
import os, subprocess, sys
from common import ROOT

env = dict(os.environ, PYTHONUTF8='1')
for cmd in ([sys.executable, 'scripts/make_design_docs.py'], [sys.executable, 'scripts/make_decision_list.py'],
            ['node', 'erp-map/build.cjs'], [sys.executable, 'scripts/check.py']):
    print('·', ' '.join(cmd[1:]), flush=True)
    if subprocess.run(cmd, cwd=ROOT, env=env).returncode:
        sys.exit('멈춤: ' + cmd[1])
print('끝. 웹판에 반영하려면 배포가 필요합니다(node erp-map/web/deploy.cjs).')
