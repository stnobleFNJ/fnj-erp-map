# -*- coding: utf-8 -*-
"""코드 반영 분포도 현행화 — 웹의 '현행화 진행' 요청을 받아 처리

ERP Map 코드 반영 분포도(match.php)에서 '현행화 진행'을 누르면
  ① 그 자리에서 웹판 공통코드(DB)를 다시 읽어 매칭을 다시 그리고
  ② 운영 PG 다시 읽기 요청을 서버 DB(ERP_MATCH_REQUEST)에 '대기'로 남깁니다.
운영 PG는 사내망에만 있어 웹이 직접 읽지 못하므로, ②는 사내망 PC에서 이 스크립트로 처리합니다.

사용법
  python scripts/refresh_match.py [--catalog <json>] [--src web|local] [--force] [--no-deploy] [--cred <계정 정보 파일>]

  --catalog  scripts/match_catalog.sql 을 nest 조회 틀로 운영 PG(--db=erp_iam)에서 돌려 저장한 json.
             없으면 운영 PG를 새로 읽지 않고 docs/시스템현황/02-schema-pg.md(문서 실측본)로 다시 만듭니다.
  --src      web(기본, cafe24) | local(로컬 서버). 동기화 키는 master_inbox.py 와 같은 곳에서 읽음
  --force    대기 중인 요청이 없어도 다시 만들고 올림
  --no-deploy  cafe24에 올리지 않음(로컬 서버는 파일을 바로 읽으므로 올릴 필요 없음)

하는 일: 대기 요청 확인 → build_match.py → (web) deploy.cjs --only=match → 요청을 '완료'(실패면 '실패')로 바꿈
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT
import master_inbox   # server()·call() — 동기화 키로 부르기

ap = argparse.ArgumentParser()
ap.add_argument('--catalog'); ap.add_argument('--src', default='web', choices=['web', 'local'])
ap.add_argument('--force', action='store_true'); ap.add_argument('--no-deploy', action='store_true')
ap.add_argument('--cred', default=os.path.join(ROOT, 'data', 'fnjdev_cafe24계정정보.txt'))
a = ap.parse_args()

reqs = master_inbox.call(a.src, 'matchinbox')['requests']
if not reqs and not a.force:
    print('대기 중인 현행화 요청이 없습니다. (--force 면 그래도 다시 만듭니다)')
    sys.exit(0)
for r in reqs:
    print(f"요청 #{r['id']} {r['byName']} {r['created'][:16].replace('T', ' ')}")
if not a.catalog:
    print('알림: --catalog 가 없어 운영 PG를 새로 읽지 않습니다. 02-schema-pg.md(문서 실측본) 기준으로 다시 만듭니다.')


def done(status, note):
    if reqs:
        r = master_inbox.call(a.src, 'matchdone', {'id': max(x['id'] for x in reqs), 'status': status, 'note': note[:500]})
        print(f"요청 {r.get('n', 0)}건 → {status}")


try:
    cmd = [sys.executable, os.path.join(ROOT, 'scripts', 'build_match.py')] + (['--catalog', a.catalog] if a.catalog else [])
    env = dict(os.environ, PYTHONIOENCODING='utf-8')   # 하위 python 출력이 콘솔 인코딩(cp949)으로 나오지 않게
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', env=env)
    print((out.stdout or '').strip())
    if out.returncode:
        raise RuntimeError('build_match.py 실패: ' + (out.stderr or out.stdout).strip()[-300:])
    html = open(os.path.join(ROOT, 'docs', '시스템현황', 'match.html'), encoding='utf-8').read()
    D = json.loads(re.search(r'const D=(.*?);\n', html).group(1))
    note = f"PG 기준 {D['measured']['pg']} ({D['measured']['source']})" + (f" · 알림 {len(D['warn'])}건: " + '; '.join(D['warn']) if D['warn'] else '')
    if a.src == 'web' and not a.no_deploy:
        if not os.path.exists(a.cred):
            raise RuntimeError('계정 정보 파일이 없습니다: ' + a.cred)
        dep = subprocess.run(['node', os.path.join(ROOT, 'erp-map', 'web', 'deploy.cjs'), a.cred, '--only=match'],
                             cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        print((dep.stdout or '').strip())
        if dep.returncode:
            raise RuntimeError('deploy.cjs 실패: ' + (dep.stderr or dep.stdout).strip()[-300:])
        note = '분포도 다시 올림 · ' + note
    done('완료', note)
except Exception as e:
    print('실패:', e)
    done('실패', str(e))
    sys.exit(1)
