# -*- coding: utf-8 -*-
"""시각화 단독 사본 만들기 — 엑셀을 페이지 안에 넣어 파일 하나로 열리게 함

viz/index.html 은 Live Server·웹서버에서 taxonomy/ 의 엑셀을 직접 읽으므로 이 스크립트가 필요 없습니다.
인터넷 없이 더블클릭으로 보거나 메신저로 보낼 때 viz/index_단독.html 을 만듭니다(Git에는 안 올림).

사용법: python scripts/build_viz.py [엑셀 경로]
"""
import base64, json, os, sys
from common import ROOT, current_xlsx


def main():
    xlsx = current_xlsx(sys.argv[1] if len(sys.argv) > 1 else None)
    with open(os.path.join(ROOT, 'viz', 'template.html'), encoding='utf-8') as f:
        html = f.read()
    with open(xlsx, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    name = os.path.basename(xlsx)
    html = html.replace('/*__XLSX_NAME__*/""', json.dumps(name, ensure_ascii=False))
    html = html.replace('/*__XLSX_B64__*/""', '"' + b64 + '"')
    out = os.path.join(ROOT, 'viz', 'index_단독.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'{name} → viz/index_단독.html')


if __name__ == '__main__':
    main()
