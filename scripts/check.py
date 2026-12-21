# -*- coding: utf-8 -*-
"""분류표 검사 — 오류가 있으면 끝 코드 1

검사: 코드 중복 · 상위 없는 코드 · 코드 형식 · 목록 밖 값 · 메뉴 코드 없음 · 개수 요약
      · 결정 문서와 ERP Map 결정 목록(결정_목록.json)이 같은지, 결정마다 적용과 개발 칸이 채워졌는지
사용법: python scripts/check.py [엑셀 경로]
"""
import csv, json, os, re, sys
from collections import Counter
import openpyxl
from common import current_xlsx, sheet_rows
from make_decision_list import DEC, OUT, build, master_links, read_decisions, section

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = ['적용 대상', '예외', '시행일', '소급', '막는 기능', '멈출 개발', '먼저 할 개발', '확인할 시험', '묶인 질문']

ALLOWED = {
    '현재 상태': {'운영 중', '일부', '신규'},
    '권장 단계': {'1단계 통합', '2단계 핵심', '3단계 확장'},
    '국가사업': {'●', '○', ''}, 'CX': {'●', '○', ''}, '일반사업': {'●', '○', ''},
    '교육 방식': {'온라인', '오프라인', '온·오프라인', ''},
    '현재 ERP': {'있음·AI창구', '있음', '일부', '없음', ''},
    '이관 방식': {'유지', '보강', '흡수', '연동', '신규', ''},
}


def main():
    xlsx = current_xlsx(sys.argv[1] if len(sys.argv) > 1 else None)
    wb = openpyxl.load_workbook(xlsx)
    err, warn = [], []
    l1 = [r['코드'] for r in sheet_rows(wb['대분류']) if r.get('대분류')]
    l2 = [r['코드'] for r in sheet_rows(wb['중분류'])]
    l3 = sheet_rows(wb['전체 분류표'])
    menus = {r['메뉴 코드'] for r in sheet_rows(wb['사업별 메뉴']) if r.get('메뉴 코드')}

    for name, codes in (('대분류', l1), ('중분류', l2), ('세분류', [r['코드'] for r in l3])):
        for c, n in Counter(codes).items():
            if n > 1:
                err.append(f'{name} 코드 중복: {c} ({n}번)')
    for c in l2:
        if not re.fullmatch(r'[A-Z]{2}-\d{2}', c): err.append(f'중분류 코드 형식: {c}')
        if c[:2] not in l1: err.append(f'중분류의 대분류 없음: {c}')
    s2 = set(l2)
    for r in l3:
        c = r['코드']
        if not re.fullmatch(r'[A-Z]{2}-\d{2}-\d{2}', c): err.append(f'세분류 코드 형식: {c}')
        if c[:5] not in s2: err.append(f'세분류의 중분류 없음: {c}')
        for k, ok in ALLOWED.items():
            if k in r and r[k] not in ok: err.append(f'{c} {k} 값이 목록 밖: {r[k]!r}')
        if r.get('사업별 메뉴') and r['사업별 메뉴'] not in menus: err.append(f'{c} 메뉴 코드 없음: {r["사업별 메뉴"]}')
        if not r.get('사업별 메뉴'): warn.append(f'{c} 대표 메뉴 비어 있음')
    empty = [c for c in l2 if not any(r['코드'].startswith(c + '-') for r in l3)]
    for c in empty: warn.append(f'세분류 없는 중분류: {c}')

    # 결정 문서를 고치고 목록을 다시 만들지 않으면 ERP Map이 옛 내용을 보임
    with open(OUT, encoding='utf-8') as f:
        if json.load(f) != json.loads(json.dumps(build(read_decisions(), master_links()))):
            err.append('결정 문서와 결정_목록.json이 다름 → python scripts/sync_map.py')

    # 결정마다 정책 결정대장(A5)에 쓰는 칸이 있고 코드·질문이 실제로 있는지
    codes = {r['코드'] for r in l3}
    asks = {r['키'] for r in csv.DictReader(open(os.path.join(ROOT, 'master-code', 'check_questions.csv'), encoding='utf-8-sig'))}
    with open(os.path.join(ROOT, 'module-dev', 'attendance.json'), encoding='utf-8') as f:
        asks |= {'근태 모듈 ' + o['id'] for o in json.load(f)['open']}
    linked = Counter()
    for d in read_decisions():
        with open(os.path.join(DEC, d['file']), encoding='utf-8-sig') as f:
            a = dict(re.findall(r'^- ([^:\n]+): *(.*)$', section(text := f.read(), '적용과 개발'), re.M))
        for k in APPLY:
            if not a.get(k, '').strip(): err.append(f"결정 {d['no']}: '적용과 개발'의 {k} 칸이 비었음")
        got = section(text, '검토 의견 반영')
        if got and not re.search(r'^- 여기까지 담음: *\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\S*(Z|[+-]\d\d:\d\d)$', got, re.M):
            err.append(f"결정 {d['no']}: '검토 의견 반영'의 여기까지 담음에 시각이 없음")
        for c in a.get('막는 기능', '').split():
            if c != '없음' and c not in codes: err.append(f"결정 {d['no']}: 없는 기능 코드 {c}")
        for q in a.get('묶인 질문', '').split(' · '):
            linked[q.strip()] += 1
            if q.strip() not in asks | {'없음', ''}: err.append(f"결정 {d['no']}: 없는 질문 {q}")
    err += [f'질문 {q}이(가) 결정 {n}건에 묶임' for q, n in linked.items() if n > 1 and q not in ('없음', '')]

    print(f'엑셀: {xlsx.split("/")[-1].split(chr(92))[-1]}')
    print(f'대분류 {len(l1)} · 중분류 {len(l2)} · 세분류 {len(l3)} · 메뉴 {len(menus)}')
    for k in ('현재 상태', '권장 단계', '현재 ERP', '이관 방식'):
        print(f'  {k}: ' + ' · '.join(f'{a} {b}' for a, b in Counter(r.get(k, '') for r in l3).most_common()))
    for w in warn[:20]: print('경고:', w)
    if len(warn) > 20: print(f'경고 {len(warn) - 20}건 더 있음')
    for e in err: print('오류:', e)
    print('결과:', '오류 없음' if not err else f'오류 {len(err)}건')
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
