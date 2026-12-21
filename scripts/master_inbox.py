# -*- coding: utf-8 -*-
"""마스터코드 웹 입력 받아 보기와 반영 여부 정하기

ERP Map의 '마스터코드 설정' 탭에서 편집자 이상이 넣은 입력(값 추가·고침·새 묶음)은
서버 DB(ERP_MASTER_INPUT)에 '검토 대기'로 저장됩니다. 반영 여부는 여기(저장소)에서 정합니다.

사용법
  python scripts/master_inbox.py list [--all] [--src web|local]
  python scripts/master_inbox.py decide <번호> 반영|반려 [--note 메모] [--no-apply] [--src web|local]
  python scripts/master_inbox.py answers [--save] [--src web|local]
  python scripts/master_inbox.py reviews [--all] [--src web|local]

  --src web   cafe24 웹판(기본). 주소·키는 erp-map/web/_lib/config.php(Git에 안 올림)에서 읽음
  --src local 로컬 서버(Start-FNJ.cmd). 키는 erp-map/data/sync.key(서버가 처음 켤 때 만듦)
  반영        master-code/master_code.csv에 넣은 뒤 서버 상태를 '반영'으로 바꿈(--no-apply면 표는 그대로)
              값 추가 → 그 묶음 값 끝에 ' · '로 더함 / 고침 → 그 묶음 값을 바꿈 / 새 묶음 → 줄을 더함(현재 상태 '없음', 확정 여부 '제안')
  반려        서버 상태만 '반려'로 바꿈(메모를 남기면 웹에 보임)

  answers     '확인할 것' 질문(master-code/check_questions.csv)에 받은 응답을 질문별로 보여 줌
              --save면 master-code/check_answers.csv(응답자 이름은 빼고 날짜·선택·응답만)로 저장하고
              master_questions.py로 05_확인할_것.md에 응답을 채움

  reviews     '검토의견 입력'에 쌓인 의견 가운데 결정 문서에 아직 안 담은 것을 보여 줌(--all이면 모두)
              문서에 담은 뒤 '검토 의견 반영'의 '여기까지 담음'에 출력된 시각을 적음

반영한 뒤에는 python scripts/build_erp_map.py → node erp-map/web/deploy.cjs <계정 정보 파일> 로 다시 올려야 웹 목록에 보입니다.
"""
import argparse, csv, io, json, os, re, sys, urllib.error, urllib.request
from common import ROOT

CSV = os.path.join(ROOT, 'master-code', 'master_code.csv')
CONFIG = os.path.join(ROOT, 'erp-map', 'web', '_lib', 'config.php')
LOCAL_KEY = os.path.join(os.environ.get('FNJ_DATA') or os.path.join(ROOT, 'erp-map', 'data'), 'sync.key')


def server(src):
    if src == 'local':
        if not os.path.exists(LOCAL_KEY):
            sys.exit('erp-map/data/sync.key가 없습니다. 로컬 서버(Start-FNJ.cmd)를 한 번 켜세요.')
        port = os.environ.get('FNJ_PORT', '47821')
        return f'http://127.0.0.1:{port}/', open(LOCAL_KEY, encoding='utf-8').read().strip()
    if not os.path.exists(CONFIG):
        sys.exit('erp-map/web/_lib/config.php가 없습니다. deploy.cjs로 한 번 올리면 만들어집니다.')
    text = open(CONFIG, encoding='utf-8').read()
    key = re.search(r"'sync_key'\s*=>\s*'([^']+)'", text)
    host = re.search(r"'hosts'\s*=>\s*\[\s*'([^']+)'", text)
    if not key or not host:
        sys.exit('config.php에 sync_key·hosts가 없습니다. node erp-map/web/deploy.cjs <계정 정보 파일>로 다시 올리면 더해집니다.')
    return f'https://{host.group(1)}/erp_map/', key.group(1)


def call(src, action, body=None):
    base, key = server(src)
    req = urllib.request.Request(base + 'api/' + action, method='POST' if body is not None else 'GET',
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'X-FNJ-App': 'erp-map', 'X-FNJ-Key': key, 'Content-Type': 'application/json',
                                          'User-Agent': 'fnj-master-inbox'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get('error', '')
        except Exception:
            msg = ''
        sys.exit(f'서버 응답 {e.code}: {msg}')


def show(x):
    print(f"#{x['id']} [{x['status']}] {x['kind']} · {x['group']}  ({x['byName']}, {x['created'][:10]})")
    print(f"    값: {x['value']}")
    if x.get('reason'):
        print(f"    이유·근거: {x['reason']}")
    extra = ' · '.join(v for v in (x.get('area'), x.get('codes')) if v)
    if extra:
        print(f'    영역·코드: {extra}')
    if x.get('decision'):
        print(f"    결정 메모: {x['decision']}")


def read_csv():
    raw = open(CSV, 'rb').read().decode('utf-8-sig')
    nl = '\r\n' if '\r\n' in raw else '\n'
    rows = list(csv.DictReader(io.StringIO(raw)))
    return raw, nl, list(rows[0].keys()), rows


def write_csv(nl, head, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=head, lineterminator=nl)
    w.writeheader()
    w.writerows(rows)
    open(CSV, 'wb').write(('﻿' + buf.getvalue()).encode('utf-8'))


def apply(x):
    """입력 하나를 master_code.csv에 넣음. 바꾸기 전 내용을 돌려줌(서버 반영이 실패하면 되돌림)"""
    raw, nl, head, rows = read_csv()
    tag = f"웹 입력 #{x['id']}"
    row = next((r for r in rows if r['묶음'] == x['group']), None)
    note = lambda r: r.update({'근거': ' / '.join(v for v in (r['근거'], tag + (': ' + x['reason'] if x.get('reason') else '')) if v)})
    if x['kind'] == '새 묶음':
        if row:
            sys.exit(f"'{x['group']}' 묶음이 이미 있습니다. --no-apply로 상태만 정하거나 표를 직접 고치세요.")
        new = {k: '' for k in head}
        new.update({'묶음': x['group'], '값': x['value'], '주로 쓰는 영역': x.get('area', ''), '분류 코드': x.get('codes', ''),
                    '현재 상태': '없음', '확정 여부': '제안'})
        note(new)
        rows.append(new)
    else:
        if not row:
            sys.exit(f"'{x['group']}' 묶음이 표에 없습니다. 새 묶음이면 --no-apply로 반려하거나 표를 직접 고치세요.")
        if x['kind'] == '값 추가':
            have = re.split(r'\s+·\s+', row['값'])
            add = [v.strip() for v in re.split(r'\s+·\s+|\n', x['value']) if v.strip() and v.strip() not in have]
            if add:
                row['값'] = ' · '.join([row['값']] + add) if row['값'] else ' · '.join(add)
        else:  # 고침
            row['값'] = x['value']
        for k, col in (('area', '주로 쓰는 영역'), ('codes', '분류 코드')):
            if x.get(k) and not row[col]:
                row[col] = x[k]
        note(row)
    write_csv(nl, head, rows)
    return raw


def answers(o):
    import master_questions as mq
    got = call(o.src, 'masterinbox').get('answers', [])
    qs = mq.build()
    known = {q['키'] for q in qs}
    by = {}
    for a in sorted(got, key=lambda a: a['id']):
        by.setdefault(a['key'], []).append(a)
    print(f"응답 {len(got)}건 · 응답 받은 질문 {sum(1 for q in qs if q['키'] in by)}/{len(qs)}개")
    for i, q in enumerate(qs, 1):
        for n, a in enumerate(by.get(q['키'], [])):
            if n == 0:
                print(f"\n{i}. [{q['종류']}] {q['질문']}")
            print(f"   - {a['created'][:10]} {a['byName']} [{a['choice'] or '-'}] {a['answer']}")
    lost = [k for k in by if k not in known]
    if lost:
        print('\n지금 질문 목록에 없는 키의 응답(질문이 바뀌었거나 사라짐): ' + ', '.join(lost))
    if o.save:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator='\r\n')
        w.writerow(['키', '질문', '선택', '응답', '응답일'])
        text = {q['키']: q['질문'] for q in qs}
        for a in sorted(got, key=lambda a: a['id']):
            w.writerow([a['key'], text.get(a['key'], '(목록에 없음)'), a['choice'], a['answer'], a['created'][:10]])
        open(mq.ANS, 'wb').write(('\ufeff' + buf.getvalue()).encode('utf-8'))
        mq.write(qs)
        print('\n저장: master-code/check_answers.csv · 05_확인할_것.md에 응답을 채웠습니다.')


def reviews(o):
    from datetime import datetime
    from make_decision_list import DEC, read_decisions, section
    when = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00'))
    got, n = call(o.src, 'masterinbox').get('reviews', []), 0
    for d in read_decisions():
        with open(os.path.join(DEC, d['file']), encoding='utf-8-sig') as f:
            m = re.search(r'^- 여기까지 담음: *(\S+)', section(f.read(), '검토 의견 반영'), re.M)
        new = [r for r in sorted(got, key=lambda r: r['id'])
               if r['no'] == d['no'] and (o.all or not m or when(r['created']) > when(m.group(1)))]
        if new:
            print(f"\n{d['no']} {d['title']}  docs/결정/{d['file']}")
        for r in new:
            n += 1
            print(f"   - {r['created']} [{r['choice'] or '-'}] {r['opinion']}")
    print(f"\n의견 {len(got)}건 가운데 {'보인 것' if o.all else '문서에 아직 안 담은 것'} {n}건")


def main():
    ap = argparse.ArgumentParser(description='마스터코드 웹 입력 받아 보기와 반영 여부 정하기')
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('list'); a.add_argument('--all', action='store_true'); a.add_argument('--src', default='web', choices=['web', 'local'])
    d = sub.add_parser('decide'); d.add_argument('id', type=int); d.add_argument('status', choices=['반영', '반려'])
    d.add_argument('--note', default=''); d.add_argument('--no-apply', action='store_true'); d.add_argument('--src', default='web', choices=['web', 'local'])
    s = sub.add_parser('answers'); s.add_argument('--save', action='store_true'); s.add_argument('--src', default='web', choices=['web', 'local'])
    r = sub.add_parser('reviews'); r.add_argument('--all', action='store_true'); r.add_argument('--src', default='web', choices=['web', 'local'])
    o = ap.parse_args()
    if o.cmd == 'reviews':
        return reviews(o)
    if o.cmd == 'answers':
        return answers(o)
    inputs = call(o.src, 'masterinbox')['inputs']
    if o.cmd == 'list':
        todo = [x for x in inputs if o.all or x['status'] == '검토 대기']
        print(f"웹 입력 {len(inputs)}건 · 검토 대기 {sum(x['status'] == '검토 대기' for x in inputs)}건")
        for x in sorted(todo, key=lambda x: x['id']):
            show(x)
        return
    x = next((i for i in inputs if i['id'] == o.id), None)
    if not x:
        sys.exit(f'#{o.id} 입력이 없습니다.')
    if x['status'] != '검토 대기':
        sys.exit(f"#{o.id}는 이미 '{x['status']}'입니다.")
    before = apply(x) if o.status == '반영' and not o.no_apply else None
    try:
        call(o.src, 'masterdecide', {'id': o.id, 'status': o.status, 'note': o.note})
    except SystemExit:
        if before is not None:
            open(CSV, 'wb').write(('﻿' + before).encode('utf-8'))
            print('서버 반영에 실패해 master_code.csv를 되돌렸습니다.')
        raise
    show({**x, 'status': o.status, 'decision': o.note})
    print(f"→ '{o.status}'{'으로' if o.status == '반영' else '로'} 정했습니다." + (' master_code.csv에 넣었습니다. build_erp_map.py → deploy.cjs로 다시 올리세요.' if before is not None else ''))


if __name__ == '__main__':
    main()
