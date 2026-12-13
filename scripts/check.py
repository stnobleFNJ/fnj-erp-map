# -*- coding: utf-8 -*-
"""분류표 검사 — 오류가 있으면 끝 코드 1

검사: 코드 중복 · 상위 없는 코드 · 코드 형식 · 목록 밖 값 · 메뉴 코드 없음 · 개수 요약
사용법: python scripts/check.py [엑셀 경로]
"""
import re, sys
from collections import Counter
import openpyxl
from common import current_xlsx, sheet_rows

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
