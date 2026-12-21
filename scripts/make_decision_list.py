# -*- coding: utf-8 -*-
"""사내 결정 목록 — docs/결정/결정_목록.json

docs/결정/[0-9]*.md 의 머리말·지금 상황·제안·결정과, 마스터코드 검토본
(master-code/FNJ_ERP_마스터코드_검토.html)의 '관련 결정'을 읽어 JSON 하나로 만든다.
ERP Map의 '검토의견 입력' 화면이 이 파일을 빌드 때 넣어 보이고, 검토 의견은 DB(ERP_DECISION_REVIEW)에 쌓는다.
결정 파일을 고치면 이 스크립트를 다시 돌린 뒤 ERP Map을 다시 빌드한다. 결정 파일은 읽기만 한다.
"""
import glob, json, os, re
from common import ROOT

DEC = os.path.join(ROOT, 'docs', '결정')
OUT = os.path.join(DEC, '결정_목록.json')
REVIEW = os.path.join(ROOT, 'master-code', 'FNJ_ERP_마스터코드_검토.html')
# 이 페이지에서 뺄 결정(파일은 지우지 않음). 016·017은 원문 낱말 뜻 확인이라 결정 목록에서 제외(2026-12-15 요청)
SKIP = {'016', '017'}

# 결정 파일에 '무엇을 정하나'가 비어 있는 동안 쓰는 한 줄 설명
ASK = {
 '001': '연차를 회계연도(1월 1일) 기준으로 줄지, 입사일 기준으로 줄지',
 '002': '전년도에 남은 연차를 넘겨줄지, 미리 당겨 쓰게 할지',
 '003': '휴일에 일한 시간을 대휴로 몇 배 적립하고, 언제까지 쓰게 할지',
 '004': '경조사 휴가를 며칠 줄지(두 문서의 값이 다름)',
 '005': '출장 일비를 주는 기준 거리와 유류비 계산',
 '006': '사업장마다 다른 연장·휴일근로 계산을 하나로 맞출지',
 '007': '출퇴근을 무엇으로 기록하고, 지각을 어떻게 판정할지',
 '008': '반차의 시간대와 시간 단위 휴가 관리',
 '009': '문서 종류마다 기본 결재선을 어떻게 둘지',
 '010': '연장근로 주 12시간 한도를 어떻게 셀지',
 '011': '계약직·단시간·1년 미만 직원의 연차를 어떻게 정산할지',
 '012': '계열 법인(에이아이펀)과 겸직 인원을 ERP에서 어디까지 다룰지',
 '013': '단기인력을 ERP 근태에 넣을지, 넣으면 어디까지',
 '014': '월 마감 순서와 근무표 표기(화휴·기념일 등)의 뜻',
 '015': '강사 파견이 법적으로 근로자 파견인지, 용역·위탁인지',
 '016': "원문의 '착헌'이 무슨 뜻인지",
 '017': "원문의 'SML 구축'이 무슨 뜻인지",
 '018': '강사 수를 무엇을 기준으로 셀지',
 '019': '관계성지수와 강사 등급(S·A·B·C·휴면)의 기준값',
 '020': '제공 채널을 모든 기록에 붙는 공통 코드로 둘지',
 '021': '파트마다 기준정보를 책임질 주관 팀',
 '022': '회계·급여를 ERP에서 직접 처리할지, 외부 프로그램과 연동만 할지',
 '023': '분류표의 원본을 엑셀로 둘지, CSV·YAML로 둘지',
}
NOTE = {
 '006': '걸리는 곳이 가장 많은 근태 결정입니다.',
 '008': "C12의 사용 단위 중 '시간' 값을 이 결정 때문에 보류해 두었습니다.",
 '012': '기준 원장 세 개(법인·사업장·사람)가 걸려 있어 구조에 미치는 영향이 큽니다.',
 '015': "C10 고용·용역 관계의 '파견' 값을 이 결정 때문에 보류해 두었습니다.",
 '020': 'C18 제공 채널의 공통 적용을 이 결정 전까지 보류합니다.',
 '021': "마스터코드마다 '누가 값을 더하고 고치나'가 이 결정에 달려 있습니다.",
 '022': '걸리는 마스터가 가장 많은 결정입니다.',
}
FIRST = [('022', '회계 쪽 마스터 7개가 걸려 있습니다.'),
         ('012', '법인·사업장·사람 원장의 범위가 정해집니다.'),
         ('021', '마스터마다 값을 관리할 책임자가 생깁니다.'),
         ('006 · 014', '화폐박물관 근태 모듈을 개발하려면 먼저 정해져야 합니다.')]
GROUPS = [('근태·휴가 규정', '근태규정 정리의 결정 14가지', range(1, 15)),
          ('강사·교육 사업', '파트정의서의 확인할 것', range(15, 20)),
          ('구조·운영', '파트정의서 확인 · 저장소 설계', range(20, 40))]


def section(text, head):
    m = re.search(r'^## ' + head + r'\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    body = m.group(1).strip() if m else ''
    body = re.sub(r'\(출처 문서의 제안안\.[^)]*\)', '', body).strip()
    return '' if body in ('', '한두 문장.') else body


def read_decisions():
    out = []
    for f in sorted(glob.glob(os.path.join(DEC, '[0-9][0-9][0-9]_*.md'))):
        text = open(f, encoding='utf-8-sig').read()
        head = text.split('---')[1]
        meta = {k: v.strip() for k, v in re.findall(r'^([^:\n]+): *([^#\n]*)', head, re.M)}
        lines = lambda b: [re.sub(r'^-\s*', '', x).strip() for x in b.splitlines() if x.strip()]
        decided = dict(re.findall(r'^- (결정|결정한 날|결정한 사람|이유): *(.*)$', section(text, '결정'), re.M))
        if meta['번호'] in SKIP:
            continue
        out.append(dict(no=meta['번호'], title=meta['제목'], state=meta['상태'], part=meta.get('관련 파트', ''),
                        codes=meta.get('관련 코드', ''), who=meta.get('정할 사람', ''), due=meta.get('기한', ''),
                        src=meta.get('출처', ''), file=os.path.basename(f),
                        ask=section(text, '무엇을 정하나') or ASK.get(meta['번호'], ''),
                        now=lines(section(text, '지금 상황')), plan=section(text, '제안'),
                        decided={k: v for k, v in decided.items() if v.strip()}))
    return out


def master_links():
    try:
        s = open(REVIEW, encoding='utf-8').read()
        data = json.loads(re.search(r'id="data">(.*?)</script>', s, re.S).group(1))
    except (OSError, AttributeError, ValueError):
        return {}
    links = {}
    for g in data['groups']:
        for p in g['pending']:
            links.setdefault(p, []).append((g['id'], g['name']))
    return links


def build(decs, links):
    """ERP Map '검토의견 입력' 화면이 읽는 자료(build.cjs가 빌드 때 넣음)"""
    for d in decs:
        d['masters'] = links.get(d['no'], [])
        d['note'] = NOTE.get(d['no'], '')
    have = {d['no'] for d in decs}
    groups = [dict(name=n, src=src, nos=[f'{i:03d}' for i in rng if f'{i:03d}' in have]) for n, src, rng in GROUPS]
    return dict(groups=[g for g in groups if g['nos']], first=FIRST, decisions=decs)


if __name__ == '__main__':
    decs = read_decisions()
    assert decs, '결정 파일이 없습니다.'
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(build(decs, master_links()), f, ensure_ascii=False, indent=1)
    print(f'결정 {len(decs)}건 → {os.path.relpath(OUT, ROOT)}')
