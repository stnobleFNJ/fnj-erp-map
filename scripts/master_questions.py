# -*- coding: utf-8 -*-
"""마스터코드에서 확인해야 할 것 뽑기

master-code/master_code.csv · docs/결정/ · master-code/04_출처.md · docs/FNJ_통합ERP_근태규정정리_v1.0_요약.md를 읽어
아직 확정되지 않은 내용을 질문으로 만듭니다.

  master-code/check_questions.csv   ERP Map '마스터코드 설정 › 확인할 것'에 들어가는 질문 목록(빌드 때 넣음)
  master-code/05_확인할_것.md        사람이 읽고 출력하는 목록. check_answers.csv가 있으면 받은 응답도 함께 적음

질문 종류
  결정      관련 결정(docs/결정/)이 아직 확정되지 않음 → 어떻게 정할지
  근태      근태 규정 '결정 14가지'(docs/결정/ 001~014) · 법이 바뀌어 고칠 곳 · 가장 급한 다섯 가지
            → 근태 값은 결정 전까지 확정값이 아니므로, 결정과 반영 여부를 묻는 질문으로만 둠
  고칠 안   현재 상태 '고쳐야 함' → 고치는 안에 동의하는지
  값 확인   현재 상태 '없음'·'분류표에만 있음' 또는 확정 여부 '제안' → 값 목록이 맞는지
           (마스터 구분이 기준 원장·합침·코드 아님인 줄은 묻지 않음 — 06_전사_마스터코드.md)
  출처 확인 04_출처.md '다시 확인할 것' → 공식 출처로 확인한 값

질문 번호(키)는 묶음 이름·결정 번호로 만들어서, 표에 줄이 늘어도 이미 받은 응답과 어긋나지 않습니다.

사용법
  python scripts/master_questions.py          두 파일을 다시 만들고 개수를 보여 줌
  python scripts/master_questions.py --show   질문을 화면에 모두 출력
"""
import csv, glob, io, os, re, sys
from common import ROOT

MC = os.path.join(ROOT, 'master-code')
SRC = os.path.join(MC, 'master_code.csv')
OUT = os.path.join(MC, 'check_questions.csv')
ANS = os.path.join(MC, 'check_answers.csv')
MD = os.path.join(MC, '05_확인할_것.md')
DEC = os.path.join(ROOT, 'docs', '결정')
HR = os.path.join(ROOT, 'docs', 'FNJ_통합ERP_근태규정정리_v1.0_요약.md')
HEAD = ['키', '종류', '묶음', '질문', '지금 안', '선택지', '관련 결정', '물어볼 곳', '관련 코드']
CHOICE = {'결정': '제안대로 · 다르게 · 보류',
          '근태': '제안대로 · 다르게 · 보류',
          '고칠 안': '동의 · 다른 안 · 모름',
          '값 확인': '이대로 · 고쳐서 · 필요 없음 · 모름',
          '출처 확인': '확인함 · 다름 · 모름'}
ORDER = list(CHOICE)


def read(path):
    return list(csv.DictReader(io.StringIO(open(path, 'rb').read().decode('utf-8-sig'))))


def decisions():
    out = {}
    for f in glob.glob(os.path.join(DEC, '[0-9][0-9][0-9]_*.md')):
        t = open(f, encoding='utf-8').read()
        meta = dict(re.findall(r'^(번호|제목|상태|정할 사람|관련 코드|출처):\s*(.*?)\s*(?:#.*)?$', t, re.M))
        prop = re.search(r'^## 제안\s*\n(.*?)\n\s*\n', t, re.S | re.M)
        out[meta.get('번호', os.path.basename(f)[:3])] = {
            '제목': meta.get('제목', ''), '상태': meta.get('상태', ''), '정할 사람': meta.get('정할 사람', ''),
            '제안': prop.group(1).strip() if prop else '', '파일': os.path.basename(f),
            '관련 코드': meta.get('관련 코드', '').replace(' ', ' · '), '근태': '근태규정정리' in meta.get('출처', '')}
    return out


def recheck():
    t = open(os.path.join(MC, '04_출처.md'), encoding='utf-8').read()
    sec = re.search(r'^## 다시 확인할 것\s*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return [l[2:].strip() for l in (sec.group(1).splitlines() if sec else []) if l.startswith('- ')]


def hr_doc():
    """근태 규정 요약에서 '법이 바뀌어 고칠 곳' 표와 '가장 급한 다섯 가지'를 읽음"""
    t = open(HR, encoding='utf-8').read()
    sec = lambda h: (re.search(r'^## ' + h + r'\s*\n(.*?)(?=^## |\Z)', t, re.S | re.M) or [None, ''])[1]
    law = [[c.strip() for c in l.strip().strip('|').split('|')] for l in sec('법이 바뀌어 고칠 곳').splitlines()
           if l.startswith('|') and not l.startswith('|---') and '번호' not in l]
    urgent = [re.sub(r'^\d+\.\s*', '', l).strip() for l in sec('가장 급한 다섯 가지').splitlines() if re.match(r'^\d+\.', l)]
    return law, urgent


def build():
    rows, decs, qs = read(SRC), decisions(), []
    # 1) 결정: 마스터코드에 걸린 미결 결정
    linked = {}
    for r in rows:
        for part in re.split(r'\s*·\s*', r['관련 결정']):
            part = part.strip()
            if not part:
                continue
            m = re.fullmatch(r'\d{3}', part)
            linked.setdefault(m.group(0) if m else part, []).append(r['묶음'])
    for k, groups in sorted(linked.items(), key=lambda x: (not x[0].isdigit(), x[0])):
        d = decs.get(k)
        if d and d['상태'].startswith('확정'):
            continue
        if d:
            qs.append({'키': '결정:' + k, '종류': '근태' if d['근태'] else '결정', '묶음': ' · '.join(groups),
                       '질문': f"결정 {k} 「{d['제목']}」 — 어떻게 정할까요? 정해지면 걸리는 묶음의 값이 확정됩니다.",
                       '지금 안': d['제안'], '관련 결정': f"{k} ({d['상태'] or '미결'})", '물어볼 곳': d['정할 사람'],
                       '관련 코드': d['관련 코드']})
        else:  # 아직 결정 기록이 없는 것(예: '(새) 강사 소득 구분 기준')
            name = re.sub(r'^\(새\)\s*', '', k)
            qs.append({'키': '결정:' + name, '종류': '결정', '묶음': ' · '.join(groups),
                       '질문': f"「{name}」 — 어떻게 정할까요? 아직 결정 기록이 없습니다(/decide로 만들 것).",
                       '지금 안': '', '관련 결정': '기록 없음', '물어볼 곳': '', '선택지': '정함(응답에 적기) · 보류 · 모름'})
    # 1-2) 근태: 결정 14가지 중 마스터코드에 안 걸린 것 · 법이 바뀌어 고칠 곳 · 가장 급한 다섯 가지
    for k, d in sorted(decs.items()):
        if d['근태'] and k not in linked and not d['상태'].startswith('확정'):
            qs.append({'키': '결정:' + k, '종류': '근태', '묶음': '',
                       '질문': f"결정 {k} 「{d['제목']}」 — 어떻게 정할까요? 정해져야 근태 규칙표 값이 확정됩니다.",
                       '지금 안': d['제안'], '관련 결정': f"{k} ({d['상태'] or '미결'})", '물어볼 곳': d['정할 사람'],
                       '관련 코드': d['관련 코드']})
    law, urgent = hr_doc()
    for no, item, change, codes in (r[:4] for r in law if len(r) >= 4):
        qs.append({'키': '근태 법:' + no, '종류': '근태', '묶음': '',
                   '질문': f"[법 개정 {no}] {item} — 취업규칙·연차 달력·근태 규칙에 반영됐습니까? 반영 계획이나 막힌 점을 적어 주세요.",
                   '지금 안': change, '관련 결정': '', '물어볼 곳': '경영지원·노무사',
                   '관련 코드': codes.replace('·', ' · ') if re.search(r'[A-Z]{2}-', codes) else codes,
                   '선택지': '반영함 · 반영 중 · 아직 · 모름'})
    for i, item in enumerate(urgent, 1):
        qs.append({'키': f'근태 급함:{i}', '종류': '근태', '묶음': '',
                   '질문': f"[가장 급한 것 {i}] {item} — 지금 어떻게 처리하고 있습니까?",
                   '지금 안': '', '관련 결정': '', '물어볼 곳': '경영지원·사업장', '관련 코드': '',
                   '선택지': '처리함 · 처리 중 · 아직 · 모름'})
    # 2) 묶음마다: 고칠 안 / 값 확인
    for r in rows:
        g, st = r['묶음'], r['현재 상태']
        if st == '기준코드에 있음' and r['확정 여부'] != '제안':
            continue
        # 06_전사_마스터코드.md: 원장은 값 목록이 아니고, 합친 묶음은 합쳐진 곳에서 묻고, 코드 아님은 묻지 않음
        if r.get('마스터 구분') in ('기준 원장', '합침', '코드 아님'):
            continue
        q = {'묶음': g, '지금 안': r['값'], '관련 결정': r['관련 결정'], '물어볼 곳': r['주로 쓰는 영역']}
        if st == '고쳐야 함':
            q.update(키='고칠 안:' + g, 종류='고칠 안',
                     질문=f"「{g}」 — {r['근거']}. 이렇게 고치는 데 동의합니까? 다른 안이 있으면 적어 주세요.")
        elif st == '분류표에만 있음':
            q.update(키='값 확인:' + g, 종류='값 확인',
                     질문=f"「{g}」 값은 세분류 설명에만 있습니다. 아래 값을 기준코드로 올려도 됩니까? 빠지거나 필요 없는 값을 적어 주세요.")
        else:
            q.update(키='값 확인:' + g, 종류='값 확인',
                     질문=f"「{g}」 묶음을 새로 두려 합니다({r['근거']}). 값을 아래처럼 써도 됩니까? 빠지거나 필요 없는 값을 적어 주세요.")
        if '민감정보' in r['근거']:
            q['질문'] += ' 민감정보이므로 누가 볼 수 있어야 하는지도 적어 주세요.'
        qs.append(q)
    # 3) 출처 확인
    for i, line in enumerate(recheck(), 1):
        name = re.split(r'\s+—\s+', line)[0]
        qs.append({'키': '출처 확인:' + name, '종류': '출처 확인', '묶음': '', '질문': f'{line} — 공식 출처로 확인한 값과 출처를 적어 주세요.',
                   '지금 안': '', '관련 결정': '', '물어볼 곳': '경영지원'})
    for q in qs:
        q.setdefault('선택지', CHOICE[q['종류']])
    rank = lambda q: (ORDER.index(q['종류']),                                   # 종류 순서
                      0 if q['키'].startswith('결정:') else 1 if q['키'].startswith('근태 법') else 2,
                      q['키'] if q['종류'] == '근태' and q['키'].startswith('결정:') else '')  # 근태 결정은 번호 순
    qs.sort(key=rank)
    keys = [q['키'] for q in qs]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        sys.exit('질문 키가 겹칩니다: ' + ', '.join(sorted(dup)))
    return qs


def answers():
    if not os.path.exists(ANS):
        return {}
    out = {}
    for a in read(ANS):
        out.setdefault(a['키'], []).append(a)
    return out


def cell(v):
    return str(v or '').replace('|', '\\|').replace('\n', ' ')


def write(qs):
    buf = io.StringIO()
    w = csv.DictWriter(buf, HEAD, lineterminator='\r\n')
    w.writeheader()
    w.writerows({k: q.get(k, '') for k in HEAD} for q in qs)
    open(OUT, 'wb').write(('\ufeff' + buf.getvalue()).encode('utf-8'))
    ans = answers()
    got = sum(1 for q in qs if q['키'] in ans)
    lines = ['---', '상태: 초안          # 초안 · 검토 중 · 확정', f'질문: {len(qs)}개 · 응답 받은 질문: {got}개', '---', '',
             '# 마스터코드에서 확인해야 할 것', '',
             '`python scripts/master_questions.py`가 `master_code.csv`·`docs/결정/`·`04_출처.md`에서 뽑은 목록입니다. 직접 고치지 않습니다.',
             'ERP Map **마스터코드 설정 › 확인할 것**에서 같은 질문에 응답하면 서버 DB(`ERP_MASTER_ANSWER`)에 저장되고,',
             '`python scripts/master_inbox.py answers --save`로 받아 오면 아래 \'받은 응답\'에 들어갑니다.', '',
             '| 종류 | 개수 |', '|---|---|']
    lines += [f"| {k} | {sum(1 for q in qs if q['종류'] == k)} |" for k in ORDER if any(q['종류'] == k for q in qs)]
    n = 0
    for kind in ORDER:
        part = [q for q in qs if q['종류'] == kind]
        if not part:
            continue
        lines += ['', f'## {kind}', '']
        for q in part:
            n += 1
            name = q['키'].split(':', 1)[1]
            title = re.search(r'「(.*?)」', q['질문'])
            item = re.match(r'\[[^\]]+\]\s*(.*?)\s+—', q['질문'])
            if kind in ('결정', '근태') and name.isdigit() and title:
                name = f'{name} {title.group(1)}'
            elif item:
                name = f'{name} {item.group(1)}' if q['키'].startswith('근태 법') else item.group(1)
            lines.append(f"### {n}. {name}")
            lines.append('')
            lines.append(f"- 질문: {cell(q['질문'])}")
            if q['지금 안']:
                lines.append(f"- 지금 안: {cell(q['지금 안'])}")
            if q['묶음'] and kind in ('결정', '근태'):
                lines.append(f"- 걸리는 묶음: {cell(q['묶음'])}")
            if q['관련 결정'] and kind not in ('결정', '근태'):
                lines.append(f"- 관련 결정: {cell(q['관련 결정'])}")
            if q.get('관련 코드'):
                lines.append(f"- 관련 코드: {cell(q['관련 코드'])}")
            if q['물어볼 곳']:
                lines.append(f"- 물어볼 곳: {cell(q['물어볼 곳'])}")
            lines.append(f"- 고를 것: {q['선택지']}")
            have = ans.get(q['키'], [])
            if have:
                lines.append('- 받은 응답:')
                lines += [f"  - {a['응답일']} [{a['선택']}] {cell(a['응답'])}" for a in have]
            else:
                lines.append('- 받은 응답: (없음)')
            lines.append('')
    open(MD, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines).rstrip() + '\n')
    return got


def main():
    qs = build()
    write(qs)
    ans = answers()
    print(f"질문 {len(qs)}개 · " + ' · '.join(f"{k} {sum(1 for q in qs if q['종류'] == k)}" for k in ORDER)
          + f" · 응답 받은 질문 {sum(1 for q in qs if q['키'] in ans)}개")
    print('만듦: master-code/check_questions.csv, master-code/05_확인할_것.md')
    if '--show' in sys.argv:
        for i, q in enumerate(qs, 1):
            print(f"\n{i}. [{q['종류']}] {q['질문']}")
            if q['지금 안']:
                print(f"   지금 안: {q['지금 안']}")
            if q['물어볼 곳']:
                print(f"   물어볼 곳: {q['물어볼 곳']}")
            print(f"   고를 것: {q['선택지']}")


if __name__ == '__main__':
    main()
