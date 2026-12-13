# -*- coding: utf-8 -*-
"""ERP Map 앱에 현행 분류표를 넣어 viz/ERP_map.html 만들기

1) 현행 엑셀 → erp-map/seed.json (ERP Map 앱 형식: large·middle·small)
2) node erp-map/build.cjs → viz/ERP_map.html (내 PC 모드, 브라우저에 저장)

사용법: python scripts/build_erp_map.py [엑셀 경로]
Node.js가 있어야 2) 단계가 돕니다(없으면 seed.json만 만듦).
"""
import json, os, re, shutil, subprocess, sys
import openpyxl
from common import ROOT, current_xlsx, sheet_rows

USAGE = {'●': '2', '○': '1'}
WAYS = {'', '온라인', '오프라인', '온·오프라인'}


def s(v, n):
    v = '' if v is None else str(v).strip()
    return v[:n]


def main():
    xlsx = current_xlsx(sys.argv[1] if len(sys.argv) > 1 else None)
    ver = re.search(r'v\d+\.\d+', os.path.basename(xlsx)).group(0)
    wb = openpyxl.load_workbook(xlsx)
    large = [{'code': r['코드'], 'zone': r['영역'], 'name': r['대분류'], 'desc': s(r['하는 일'], 1500)}
             for r in sheet_rows(wb['대분류']) if r.get('대분류')]
    middle = [{'code': r['코드'], 'parent': r['코드'][:2], 'name': r['중분류'], 'desc': s(r['하는 일'], 1500)}
              for r in sheet_rows(wb['중분류'])]
    small, seen = [], set()
    for r in sheet_rows(wb['전체 분류표']):
        name = r['세분류']
        key = (r['코드'][:5], name.lower())
        if key in seen:  # 앱은 같은 중분류 안의 같은 이름을 막음
            name = f'{name} ({r["코드"]})'
        seen.add(key)
        # 앱에 없는 v6.0~ 열(현재 ERP·이관 방식·현장 요청)은 비고 앞에 붙여 보이게 함
        extra = ' · '.join(f'{k} {r[k]}' for k in ('현재 ERP', '이관 방식', '현장 요청') if r.get(k))
        note = ' / '.join(x for x in (extra, r.get('비고', '')) if x)
        small.append({
            'code': r['코드'], 'parent': r['코드'][:5], 'name': s(name, 90), 'desc': s(r['설명'], 1500),
            'group': s(r['적용 사업군'], 140), 'state': r['현재 상태'], 'source': s(r['지금 처리하는 곳'], 500),
            'phase': r['권장 단계'], 'note': s(note, 2000),
            'usage': ''.join(USAGE.get(r[k], '0') for k in ('국가사업', 'CX', '일반사업')),
            'way': r['교육 방식'] if r['교육 방식'] in WAYS else '', 'dev': '미지정', 'assignee': ''})
    seed = {'large': large, 'middle': middle, 'small': small}
    app = os.path.join(ROOT, 'erp-map')
    with open(os.path.join(app, 'seed.json'), 'w', encoding='utf-8') as f:
        json.dump(seed, f, ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(app, 'version.txt'), 'w', encoding='utf-8') as f:
        f.write(ver)
    print(f'{os.path.basename(xlsx)} → erp-map/seed.json (대 {len(large)} · 중 {len(middle)} · 소 {len(small)})')

    node = shutil.which('node')
    if not node:
        print('Node.js가 없어 ERP_map.html은 만들지 않았습니다.')
        return
    subprocess.run([node, os.path.join(app, 'build.cjs'), os.path.join(ROOT, 'viz', 'ERP_map.html')], check=True)
    print('→ viz/ERP_map.html')


if __name__ == '__main__':
    main()
