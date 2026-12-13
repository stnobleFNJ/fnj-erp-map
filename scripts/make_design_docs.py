# -*- coding: utf-8 -*-
"""설계·결정 문서 뼈대 만들기와 목록 갱신

- docs/설계/: 대분류마다 설계 문서가 없으면 양식으로 만들고 '4. 분류 코드'를 채움(있는 파일은 건드리지 않음)
- docs/결정/: 처음 정해 둔 미결 23건이 없으면 만듦(있는 파일은 건드리지 않음)
- 두 폴더 README의 '목록'을 파일 머리말을 읽어 다시 만듦

사용법: python scripts/make_design_docs.py   (먼저 export_data.py로 data/taxonomy.json을 만들어 둠)
"""
import datetime, json, os, re
from common import ROOT

DES = os.path.join(ROOT, 'docs', '설계')
DEC = os.path.join(ROOT, 'docs', '결정')
TODAY = datetime.date.today().isoformat()

# (제목, 관련 파트, 관련 코드, 정할 사람, 출처, 지금 상황, 제안)
DECISIONS = [
 ('연차 부여 기준', 'HR', 'HR-09-02 HR-09-07', '경영지원·노무사', '근태규정정리 결정 1', '대장과 달력의 계산이 서로 다름', '회계연도(1/1) 기준 유지, 퇴사할 때 입사일 기준과 비교해 정산'),
 ('전년도 잔여 연차 이월과 당겨쓰기', 'HR', 'HR-09-02 HR-09-05', '경영지원', '근태규정정리 결정 2', '이월·마이너스 기준 없음', '촉진 절차를 지킨 해는 소멸, 못 지킨 해만 이월·수당. 마이너스는 불허 또는 1일까지'),
 ('대휴 적립 비율과 기한', 'HR', 'HR-09-06 HR-10-05', '재무·노무사·근로자대표', '근태규정정리 결정 3', '1:1 시간으로 적립 중, 취업규칙은 가산(1.5배)', '규정대로 가산 비율(서면합의 확인), 시간 단위 적립, 기한 지나면 수당'),
 ('경조사 휴가 일수', 'HR', 'HR-09-01', '경영지원·노무사', '근태규정정리 결정 4', '취업규칙(2025)과 복지 운영표(2022)의 일수가 다름', '직원에게 유리한 값으로 표 하나, 배우자 출산휴가는 법정 휴가로 분리'),
 ('출장 일비 기준 거리와 유류비', 'FI HR', 'FI-05-05 HR-10-01', '재무', '근태규정정리 결정 5', '구간 경계가 모호함', '기준 30km, 구간 「이상~미만」, 유류비는 km당 단가 또는 일비 포함 명시'),
 ('사업장 연장·휴일근로 처리 통일', 'HR CX', 'HR-10-03 HR-10-05 CX-02', '사업장·노무사', '근태규정정리 결정 6', '사업장마다 계산·휴게 공제가 다름', '모든 사업장 같은 규칙, 공휴일 운영일은 수당 또는 휴일대체(노동절은 대체 불가)'),
 ('출퇴근 기록 수단과 지각 판정', 'HR', 'HR-04-01 HR-04-08', '경영지원·사업장', '근태규정정리 결정 7', '사업장 앱 4개·수기 출근부', '본사 모바일·PC, 사업장 현장 단말+모바일, 단기인력은 관리자 대리 입력'),
 ('반차 시간대와 시간 단위 휴가', 'HR', 'HR-09-08', '경영지원', '근태규정정리 결정 8', '시간 단위 연차 2027.6.10 시행', '오전·오후 반차 시각을 정하고 잔여를 시간으로 관리'),
 ('문서 유형별 결재선', 'HR GW', 'HR-10-06 GW-01-01', '대표이사', '근태규정정리 결정 9', '결재선 기준이 문서마다 다름', '문서 유형별 기본 결재선을 기준정보로, 사업장은 현장 매니저 → 본사 담당 → 대표이사'),
 ('주 12시간 세는 법', 'HR', 'HR-04-10 HR-04-11', '경영지원·노무사', '근태규정정리 결정 10', '주 12시간 넘긴 주 12건(4명)', '월~일을 한 주, 휴일근로 포함, 8시간 경고·12시간 차단'),
 ('계약직·단시간·1년 미만 직원 연차 정산', 'HR', 'HR-09-07', '노무사·재무', '근태규정정리 결정 11', '사업장 계약직 다수(73명 중 58명)', '계약 끝날 때 미사용분 수당, 단시간은 근로시간 비례'),
 ('계열 법인·겸직 인원 범위', 'MG HR FI', 'MG-05 HR-02', '대표이사·재무', '근태규정정리 결정 12 · 파트정의서 확인 9', '에이아이펀 범위 미정', '장부만 나눌지, 공동 수행·겸직·내부 거래까지 다룰지 정함'),
 ('단기인력의 ERP 근태 포함', 'HR CX', 'HR-04-12', '사업장·재무', '근태규정정리 결정 13', '단기인력은 수기 출근부', '넣되 계약·시급·편성·출퇴근만, 개인 서류는 민감정보 보관소'),
 ('월 마감 일정과 표기 뜻', 'HR', 'HR-04-06 HR-10-04', '재무·사업장', '근태규정정리 결정 14', "'화휴'·'기념일' 뜻이 정리되지 않음", '사업장 확정 → 본사 검토 → 잠금, 표기 뜻을 근무 코드표에'),
 ('강사 파견의 법적 성격', 'TP HR', 'TP-02 TP-07', '노무사', '파트정의서 확인 1', "원문은 '강사파견업'", '근로자 파견이 아니라 용역·위탁 수행 인력인지 노무 검토'),
 ("원문 '착헌'의 뜻", 'TP', 'TP', '교육사업 담당', '파트정의서 확인 2', '찾아가는 학교 컨설팅(찾컨)으로 읽음', '담당자 확인'),
 ("원문 'SML 구축'의 뜻", 'ED KM', 'ED KM', '교육사업 담당', '파트정의서 확인 3', 'LMS 오기인지 별도 시스템인지 모름', '담당자 확인'),
 ('강사 수를 세는 기준', 'TP', 'TP-01 TP-05', '교육운영팀', '파트정의서 확인 4', '회사소개서 896명, 2026년 6월 조사 1,183명', '승인·활동·사업 범위 중 기준을 정함'),
 ('관계성지수·강사 등급 기준값', 'TP', 'TP-05', '교육운영팀', '파트정의서 확인 5', '점수 구성과 S·A·B·C·휴면 기준은 안', '기준값을 정하고 몇 달 운영 뒤 조정'),
 ('채널을 모든 기록의 공통 코드로 둘지', 'SY CH', 'SY-08 CH-01', '경영지원', '파트정의서 확인 6', 'v7.0에서 제공 채널은 SY-08, 대외 발신은 CH로 나눔', '공통 코드로 두면 채널별 매출·이용 집계가 바로 나옴'),
 ('파트별 주관 팀', '전체', '전체', '대표이사', '파트정의서 확인 7', '파트마다 기준정보 책임 팀이 없음', '원문 조직(콘텐츠팀·SW교육팀·교육지원팀·교육운영팀·공공교육·TTC) 기준으로 지정'),
 ('회계·급여 처리 방식', 'FI HR', 'FI-01 HR-05', '재무', '파트정의서 확인 8', '외부 회계 프로그램 사용 중', 'ERP에서 직접 처리할지 연동만 할지 정함'),
 ('분류표 원본 형식(엑셀 ↔ CSV·YAML)', '전체', '전체', '분류표 담당', '저장소 설계(2026-12-13)', '지금은 엑셀이 원본, data/는 뽑은 결과', 'Git에서 설계를 이어 가면 CSV·YAML을 원본으로, 엑셀은 만들어 내는 방식이 차이 보기에 유리'),
]


def front(path):
    """머리말(--- 사이) 읽기"""
    with open(path, encoding='utf-8') as f:
        s = f.read()
    m = re.match(r'---\n(.*?)\n---', s, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                out[k.strip()] = v.split('#')[0].strip()
    return out


def safe(name):
    """파일 이름: 글자·숫자·가운뎃점·_·- 만 남김"""
    name = name.replace('&', 'n').replace('↔', '·').replace('/', '·')
    return re.sub(r'[^\w·\-]', '', name)


def design_docs(tax):
    tmpl = open(os.path.join(DES, '_양식_파트설계.md'), encoding='utf-8').read()
    made = 0
    for a in tax['tree']:
        path = os.path.join(DES, f"{a['code']}_{safe(a['name'])}.md")
        if os.path.exists(path):
            continue
        n3 = sum(len(m['children']) for m in a['children'])
        rows = ['| 코드 | 중분류 | 세분류 | 현재 상태 | 현재 ERP | 이관 | 단계 |', '|---|---|---|---|---|---|---|']
        for m in a['children']:
            rows.append(f"| {m['code']} | {m['name']} | {len(m['children'])} | {m['status']} | {m['erp']} | {m['move']} | {m['stage']} |")
        rows.append('')
        for m in a['children']:
            rows.append(f"<details><summary>{m['code']} {m['name']} — {m['desc']}</summary>\n")
            for l in m['children']:
                rows.append(f"- `{l['code']}` {l['name']} — {l['desc']} ({l['status']} · {l['erp'] or '-'} · {l['move'] or '-'})")
            rows.append('\n</details>\n')
        s = tmpl
        s = s.replace('코드: XX', f"코드: {a['code']}").replace('파트: 이름', f"파트: {a['name']}")
        s = s.replace('기준 분류표: v7.0', f"기준 분류표: {tax['version']}").replace('고친 날: YYYY-MM-DD', f'고친 날: {TODAY}')
        s = s.replace('# XX 이름 — 설계', f"# {a['code']} {a['name']} — 설계")
        s = s.replace('> 이 파트가 하는 일을 한 문장으로.', f"> {a['desc']}\n>\n> 영역: {a['area']} · 중분류 {len(a['children'])} · 세분류 {n3}")
        s = s.replace('## 4. 분류 코드 (분류표 v7.0)', f"## 4. 분류 코드 (분류표 {tax['version']})")
        s = s.replace('<!-- scripts/make_design_docs.py가 채운 표. 분류표가 바뀌면 직접 맞춥니다 -->',
                      '<!-- scripts/make_design_docs.py가 처음 만들 때 채운 표. 분류표가 바뀌면 직접 맞춥니다 -->\n\n' + '\n'.join(rows))
        rel = [f"{i:03d} {d[0]}" for i, d in enumerate(DECISIONS, 1) if a['code'] in d[1].split() or d[1] == '전체']
        if rel:
            s = s.replace('- [ ] `docs/결정/` 번호와 한 줄', '\n'.join(f'- [ ] 결정 {r}' for r in rel))
        open(path, 'w', encoding='utf-8').write(s)
        made += 1
    return made


def decision_docs():
    tmpl = open(os.path.join(DEC, '_양식_결정.md'), encoding='utf-8').read()
    made = 0
    for i, (title, part, codes, who, src, now, prop) in enumerate(DECISIONS, 1):
        no = f'{i:03d}'
        if any(f.startswith(no + '_') for f in os.listdir(DEC)):
            continue
        s = tmpl
        s = s.replace('번호: 000', f'번호: {no}').replace('제목: ', f'제목: {title}', 1)
        s = s.replace('관련 파트: ', f'관련 파트: {part}', 1).replace('관련 코드: ', f'관련 코드: {codes}', 1)
        s = s.replace('정할 사람: ', f'정할 사람: {who}', 1).replace('출처: ', f'출처: {src}', 1)
        s = s.replace('# 000 제목', f'# {no} {title}')
        s = s.replace('## 지금 상황\n- ', f'## 지금 상황\n- {now}')
        s = s.replace('(출처 문서의 제안안. 확정 전까지는 제안일 뿐입니다.)', f'{prop}\n\n(출처 문서의 제안안. 확정 전까지는 제안일 뿐입니다.)')
        open(os.path.join(DEC, f'{no}_{safe(title)}.md'), 'w', encoding='utf-8').write(s)
        made += 1
    return made


def rebuild_index(folder, cols):
    readme = os.path.join(folder, 'README.md')
    s = open(readme, encoding='utf-8').read()
    head = s.split('## 목록')[0]
    rows = ['| 파일 | ' + ' | '.join(cols) + ' |', '|' + '---|' * (len(cols) + 1)]
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.md') or f.startswith('_') or f == 'README.md':
            continue
        fm = front(os.path.join(folder, f))
        rows.append(f'| [{f[:-3]}]({f}) | ' + ' | '.join(fm.get(c, '') for c in cols) + ' |')
    open(readme, 'w', encoding='utf-8').write(head + '## 목록\n<!-- scripts/make_design_docs.py가 파일 머리말을 읽어 다시 만듭니다 -->\n\n' + '\n'.join(rows) + '\n')
    return len(rows) - 2


def main():
    tax = json.load(open(os.path.join(ROOT, 'data', 'taxonomy.json'), encoding='utf-8'))
    a = design_docs(tax)
    b = decision_docs()
    n1 = rebuild_index(DES, ['코드', '파트', '상태', '기준 분류표', '담당', '고친 날'])
    n2 = rebuild_index(DEC, ['번호', '제목', '상태', '관련 코드', '정할 사람', '기한'])
    print(f'설계 문서 새로 {a}개 (전체 {n1}) · 결정 기록 새로 {b}개 (전체 {n2})')


if __name__ == '__main__':
    main()
