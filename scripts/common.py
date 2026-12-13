# -*- coding: utf-8 -*-
"""공통: 현행 분류표 엑셀 찾기와 시트 읽기."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAX = os.path.join(ROOT, 'taxonomy')


def ver_key(path):
    m = re.search(r'v(\d+)\.(\d+)', os.path.basename(path))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def current_xlsx(arg=None):
    """인자로 받은 파일, 없으면 taxonomy/ 안에서 판 번호가 가장 높은 엑셀."""
    if arg:
        return os.path.abspath(arg)
    files = [f for f in glob.glob(os.path.join(TAX, 'FNJ_통합ERP_분류체계_v*.xlsx'))
             if not os.path.basename(f).startswith('~$')]
    if not files:
        raise SystemExit('taxonomy/ 에 분류체계 엑셀이 없습니다.')
    return max(files, key=ver_key)


def sheet_rows(ws, header_row=4):
    """4행 머리글, 5행부터 자료. 코드 칸(A열)이 빈 행은 건너뜀."""
    hdr = []
    for c in range(1, ws.max_column + 1):
        v = ws.cell(header_row, c).value
        hdr.append(str(v).split('\n')[0].strip() if v is not None else None)
    out = []
    for r in range(header_row + 1, ws.max_row + 1):
        a = ws.cell(r, 1).value
        if a is None or str(a).strip() == '':
            continue
        row = {}
        for i, h in enumerate(hdr):
            if not h:
                continue
            v = ws.cell(r, i + 1).value
            row[h] = '' if v is None else (str(v).strip() if not isinstance(v, (int, float)) else v)
        fill = ws.cell(r, 1).fill.fgColor.rgb if ws.cell(r, 1).fill and ws.cell(r, 1).fill.fill_type else None
        row['_fill'] = fill[-6:].upper() if isinstance(fill, str) else ''
        out.append(row)
    return out


FILL_VER = {'FFF2CC': 'v3.0', 'E2EFDA': 'v4.0', 'DDEBF7': 'v5.0', 'E4DFEC': 'v6.0', 'FCE4EC': 'v7.0'}
