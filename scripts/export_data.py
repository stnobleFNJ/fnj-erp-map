# -*- coding: utf-8 -*-
"""분류표 엑셀 → data/ (CSV 시트별 + taxonomy.json 트리)

사용법: python scripts/export_data.py [엑셀 경로]
엑셀은 수식 값이 아니라 입력값만 내보냅니다(개수 같은 수식 칸은 비움).
"""
import csv, json, os, sys, datetime
import openpyxl
from common import ROOT, current_xlsx, sheet_rows, FILL_VER

SHEETS = {  # 시트 이름 → 파일 이름
    '대분류': '01_대분류.csv', '중분류': '02_중분류.csv', '전체 분류표': '03_전체분류표.csv',
    '사업별 메뉴': '04_사업별메뉴.csv', '사업군': '05_사업군.csv', '사업군×대분류': '06_사업군x대분류.csv',
    '기준코드': '07_기준코드.csv', '사업 운영 흐름': '08_사업운영흐름.csv', '연동 목록': '09_연동목록.csv',
    '현장 요청': '10_현장요청.csv', '근태 규정 대조': '11_근태규정대조.csv',
}
HEADER_ROW = {'사업 운영 흐름': 5}


def clean(v):
    if isinstance(v, str) and v.startswith('='):
        return ''
    return v


def main():
    xlsx = current_xlsx(sys.argv[1] if len(sys.argv) > 1 else None)
    wb = openpyxl.load_workbook(xlsx)
    out = os.path.join(ROOT, 'data')
    os.makedirs(out, exist_ok=True)
    name = os.path.basename(xlsx)
    print('엑셀:', name)

    for sh, fn in SHEETS.items():
        if sh not in wb.sheetnames:
            continue
        rows = sheet_rows(wb[sh], HEADER_ROW.get(sh, 4))
        if sh == '사업별 메뉴':  # 아래 집계 줄 빼기
            rows = [r for r in rows if r.get('메뉴 코드')]
        if not rows:
            continue
        keys = [k for k in rows[0].keys() if k != '_fill']
        if sh in ('전체 분류표', '중분류', '대분류'):
            keys.append('추가된 판')
        with open(os.path.join(out, fn), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(keys)
            for r in rows:
                r['추가된 판'] = FILL_VER.get(r['_fill'], '')
                w.writerow([clean(r.get(k, '')) for k in keys])
        print(f'  {fn}: {len(rows)}행')

    # 트리 JSON
    l1 = {r['코드']: {'code': r['코드'], 'area': r['영역'], 'name': r['대분류'], 'desc': r['하는 일'], 'children': []}
          for r in sheet_rows(wb['대분류']) if r.get('대분류')}
    l2 = {}
    for r in sheet_rows(wb['중분류']):
        p = l1.get(r['코드'].split('-')[0])
        if not p:
            continue
        m = {'code': r['코드'], 'name': r['중분류'], 'desc': r['하는 일'], 'status': r.get('현재 상태', ''),
             'where': r.get('지금 처리하는 곳', ''), 'stage': r.get('권장 단계', ''), 'erp': r.get('현재 ERP', ''),
             'move': r.get('이관 방식', ''), 'ver': FILL_VER.get(r['_fill'], ''), 'children': []}
        p['children'].append(m)
        l2[m['code']] = m
    n3 = 0
    for r in sheet_rows(wb['전체 분류표']):
        m = l2.get('-'.join(r['코드'].split('-')[:2]))
        if not m:
            continue
        m['children'].append({
            'code': r['코드'], 'name': r['세분류'], 'desc': r['설명'], 'group': r['적용 사업군'],
            'status': r['현재 상태'], 'where': r['지금 처리하는 곳'], 'stage': r['권장 단계'], 'note': r['비고'],
            'biz': {'국가': r['국가사업'], 'CX': r['CX'], '일반': r['일반사업']}, 'mode': r['교육 방식'],
            'menu': r['사업별 메뉴'], 'erp': r.get('현재 ERP', ''), 'move': r.get('이관 방식', ''),
            'basis': r.get('운영 근거', ''), 'ask': r.get('현장 요청', ''), 'ver': FILL_VER.get(r['_fill'], '')})
        n3 += 1
    import re
    vm = re.search(r'v\d+\.\d+', name)
    doc = {'version': vm.group(0) if vm else '', 'source': name, 'built': datetime.date.today().isoformat(),
           'counts': {'l1': len(l1), 'l2': len(l2), 'l3': n3}, 'tree': list(l1.values())}
    with open(os.path.join(out, 'taxonomy.json'), 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f'  taxonomy.json: 대분류 {len(l1)} · 중분류 {len(l2)} · 세분류 {n3}')


if __name__ == '__main__':
    main()
