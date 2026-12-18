# -*- coding: utf-8 -*-
"""근태 운영 앱 목업(화폐박물관·로봇인공지능과학관) 만들기

python scripts/build_timekeeping.py [-v]
  → timekeeping/timekeeping.html       실제 이름 그대로 (Git에 올리지 않음)
  → timekeeping/timekeeping_가림.html  이름을 '과학관 R01'처럼 가린 것 (급여 금액은 남음 — 역시 Git에 올리지 않음)

읽는 자료(모두 읽기만 함)
  화폐박물관: ../_cdr/화폐박물관_근태운영앱/…목업_v1.0.html 안의 자료 + 급여대장·연차사용내역(대조용)
  과학관    : raw/_다희매니저_전달자료/ 의 11월 근무표·연장근로 현황표·단기인력 근로 현황표·기성산출내역서
주민번호·계좌·전화번호 칸은 읽지 않는다. 이 파일에는 사람 이름을 적지 않는다.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'raw' / '_다희매니저_전달자료'
MM_HTML = ROOT.parent / '_cdr' / '화폐박물관_근태운영앱' / '화폐박물관_근태운영앱_목업_v1.0.html'
MM_PAY = RAW / '프로세스' / '2026_11월분 급여대장_화폐박물관.xlsx'
MM_LEAVE = RAW / '근태 참고 자료' / '화폐박물관' / '화폐박물관_연차사용내역_26년11월.xlsx'
RA = RAW / '근태 참고 자료' / '서울로봇인공지능과학관' / '11월마감자료'
RA_SCH = RA / '2-1.26년월간근무표_11월.xlsx'
RA_OT = RA / '3-1.연장근로 및 휴일 근무 현황표_11월.xlsx'
RA_SHORT = RA / '4.단기인력 구성표.xlsx'
RA_PAY = RAW / '프로세스' / '2. 2026 RAIM_기성산출내역서(11월).xlsx'
OUT = ROOT / 'timekeeping'
MON, ND = '2026-11', 30


def day(d): return f'{MON}-{d:02d}'
def book(p, **k): return openpyxl.load_workbook(p, data_only=True, **k)
def iso(v): return v.strftime('%Y-%m-%d') if isinstance(v, (dt.date, dt.datetime)) else None
def won(n): return f'{round(n):,}원'
def num(v): return v if isinstance(v, (int, float)) else 0
def g(n): return f'{n:g}'


def ledger_dates(ws, r, c1, c2):
    """원장 한 사람(날짜 줄 r, 값 줄 r+1) → [(날짜, 값 또는 None)]"""
    out = []
    for c in range(c1, c2 + 1):
        v, n = ws.cell(r, c).value, ws.cell(r + 1, c).value
        if isinstance(v, (dt.date, dt.datetime)):
            d = iso(v)
        else:
            m = re.match(r'\s*(\d+)월\s*(\d+)일', str(v or ''))
            if not m:
                continue
            d = f'2026-{int(m[1]):02d}-{int(m[2]):02d}'
        out.append((d, n if isinstance(n, (int, float)) else None))
    return out


# ───────── 화폐박물관 ─────────
def museum():
    t = MM_HTML.read_text(encoding='utf-8')
    pick = lambda n: json.loads(re.search(rf'^const {n}=(.*);$', t, re.M)[1])
    M, seed, act = pick('M'), pick('SEED'), pick('ACT')
    # 공통코드 수정 v1.0: 퇴사 LEAVE→RESIGN(재직 상태의 휴직 LEAVE와 겹침), 퇴사 사유 OTHER→ETC. 원본 목업은 그대로 두고 여기서 바꿈
    RENAME = {'MC_CHANGE_TYPE': {'LEAVE': 'RESIGN'}, 'MC_LEAVE_REASON': {'OTHER': 'ETC'}}
    for k, m in RENAME.items():
        for v in M[k]['values']:
            v['code'] = m.get(v['code'], v['code'])
    for c in seed.get('changes', []):
        c['type'] = RENAME['MC_CHANGE_TYPE'].get(c.get('type'), c.get('type'))
        if c.get('reason'):
            c['reason'] = RENAME['MC_LEAVE_REASON'].get(c['reason'], c['reason'])
    for k in ('version', 'month'):
        seed.pop(k, None)
    name = {e['name']: e for e in seed['emps']}
    label = {v['code']: v['label'] for v in M['MC_GRADE']['values']}
    iss = []

    def add(i, item, a, b, effect, go='pay', al='앱 자료', bl='원본'):
        iss.append(dict(id='src:MM:' + i, item=item, a=a, b=b, al=al, bl=bl, effect=effect, go=go))

    wb = book(MM_PAY)
    for k, rows in ((0, range(5, 14)), (1, range(6, 9))):
        ws = wb.worksheets[k]
        for r in rows:
            nm, gr = ws.cell(r, 5).value, str(ws.cell(r, 4).value).strip()
            e = name.get(nm)
            if not e:
                add(f'pay-{k}-{r}', '급여대장에만 있는 사람', '없음', nm, '앱 직원 목록에 넣어야 함', 'master')
                continue
            if label[e['grade']] != gr:
                add('grade-' + e['id'], f'{nm} 직무 이름', label[e['grade']], gr, '급여대장에 찍히는 직무가 달라짐', 'master', bl='급여대장')
            if k == 0 and iso(ws.cell(r, 1).value) != e['hire']:
                add('hire-' + e['id'], f'{nm} 입사일', e['hire'], iso(ws.cell(r, 1).value), '일할 계산·연차 발생', 'master', bl='급여대장')
    ws = book(MM_LEAVE).worksheets[0]
    for r in range(7, 16):
        e = name.get(ws.cell(r, 1).value)
        if not e:
            continue
        p = seed['priorLeave'][e['id']]
        used = p['used'] + sum({'ANNUAL': 1, 'HALF_AM': .5, 'HALF_PM': .5}.get(a.get('actual'), 0) for k, a in seed['att'].items() if k.startswith(e['id'] + '|'))
        sg, su = num(ws.cell(r, 32).value), num(ws.cell(r, 33).value)
        if (p['grant'] + 1, used) != (sg, su):
            add('leave-' + e['id'], f"{e['name']} 연차(11월 말)", f"발생 {g(p['grant'] + 1)} · 사용 {g(used)}", f'발생 {g(sg)} · 사용 {g(su)}', '연차 잔여·퇴사 정산', 'leave', bl='연차사용내역')
    hw = sum(a.get('actual') == 'HWAHYU' for a in seed['att'].values())
    add('hwahyu', "'화휴' 표기의 뜻", f'{hw}건, 공제 없이 계산 중', '뜻·유급 여부가 자료에 없음', '무급이면 급여가 줄어듦(근태 결정 14번)', 'master')
    n = sum(bool(a.get('sample')) for a in seed['att'].values())
    add('sample', '단기 출퇴근 시각', f'{n}건이 10:00~17:00 예시값', '출근부 사진·PDF에만 있음', '근무시간·주휴 판정', 'payS')

    cols = [('F', '기본급'), ('G', '직책수당'), ('H', '업무수당'), ('I', '연장수당'), ('J', '휴일수당'), ('K', '연차수당'), ('L', '식대'), ('M', '지급합계'),
            ('N', '국민연금', 1), ('O', '건강보험', 1), ('P', '장기요양', 1), ('Q', '고용보험'), ('R', '소득세', 1), ('S', '지방소득세', 1), ('T', '공제합계'), ('U', '차인지급액')]
    sc = [('n', '근무일'), ('F', '기본급'), ('G', '식대'), ('H', '주휴수당'), ('I', '휴일수당'), ('J', '지급합계'), ('K', '소득세'), ('L', '지방소득세'), ('M', '공제합계'), ('N', '차인지급액')]
    cfg = dict(tab='화폐박물관', name='한국은행 화폐박물관', mgr='E01', me='E04', legacy='fnj-mm-app-v1', shortCode='W4', cover=True, staffBy='DUTY',
               offLabel='화휴·휴무', calNote='1·2·3·4 근무조 · 연차 · 화휴 · 휴관(월)', leaveName='연차', leaveNote='부여 기간 2026.06.01~2027.05.31 · 매월 1일 발생',
               sheetReg='급여대장 [화폐박물관]', sheetShort='급여대장 [화폐-단기]', shortIn='10:00', shortOut='17:00', day=28,
               reasonByDuty={'WEEKEND_AIDE': 'WEEKEND_SUPPORT', 'EXHIBIT_AIDE': 'EXHIBIT_SUPPORT'}, regCols=cols, shortCols=sc,
               foot='데이터: 2026년 11월 실제 스케줄·출근부·연차사용내역·급여대장 값입니다. 일부 단기인력의 출퇴근 시각은 예시값입니다. 주민등록번호·계좌는 넣지 않았습니다.')
    rule = dict(hourlyBase='BASE', stdHours=209, otRate=1.5, prorate=30, meal=200000, empIns=0.9, unpaidCol=False, shortMode='HOURLY', shortWage=11000, shortHours=6, shortDaily=0,
                shortMeal=10000, weeklyHol=True, weekMin=15, bizTax=3, localTax=0.3, retire=False, weekLimit=12, closedDow=1, payDate='2026-12-11')
    return dict(cfg=cfg, rule=rule, master=M, seed=seed, act=act, issues=iss)


# ───────── 로봇인공지능과학관 ─────────
def V(code, label, **a):
    return dict(code=code, label=label, attrs=a) if a else dict(code=code, label=label)


def W(code, label, desc, work, paid='PAID', leave=0, comp=0, is_work=False, **k):
    return V(code, label, desc=desc, work_day=work, paid=paid, leave_deduct=leave, comp_deduct=comp, is_work=is_work, **k)


ZONES = [('GARDEN', '로봇 AI 정원', 2), ('NIGHT', '야간운영 지원', 5), ('F3_SHOW', '3층 상설전시 지원', 8), ('F3_ATELIER', '3층 상주·아뜰리에', 11), ('F1', '1층 상주지원', 14)]
RA_COLS = [('F', '기본급'), ('G', '직책수당'), ('K', '연차수당'), ('I', '연장수당'), ('J', '휴일수당'), ('B', '성과급', 1), ('A', '조정수당', 1), ('D', '무급휴가'), ('L', '식대'), ('M', '지급합계'),
           ('N', '국민연금', 1), ('O', '건강보험', 1), ('P', '장기요양', 1), ('Q', '고용보험'), ('R', '소득세', 1), ('S', '지방소득세', 1), ('O2', '건강 정산', 1), ('P2', '요양 정산', 1),
           ('R2', '소득세 정산', 1), ('S2', '지방세 정산', 1), ('T', '공제합계'), ('U', '차인지급액'), ('Z', '퇴직 충당금'), ('X', '우수사원수당(별도)', 1)]
RA_SCOLS = [('n', '근무일'), ('F', '기본급'), ('J', '지급합계'), ('PN', '국민연금', 'N'), ('HI', '건강보험', 'O'), ('LC', '장기요양', 'P'), ('EI', '고용보험'), ('K', '소득세'), ('L', '지방소득세'), ('M', '공제합계'), ('N', '차인지급액')]


def raim_master(mm):
    M = json.loads(json.dumps(mm['master']))
    work = [W(f'W{i}', str(i), f'{n} 근무', 1, is_work=True, duty=d) for i, n, d in (
        (1, '관리자', 'ADMIN'), (2, '해설', 'DOCENT'), (3, '교육', 'EDU'), (4, '기획', 'PLAN'), (5, '안내', 'GUIDE'), (6, '테크니션', 'TECH'), (7, '디자인', 'DESIGN'))]
    work += [W('WS', '단기', '단기인력 근무', 1, is_work=True, duty='SHORT_AIDE'),
             W('EXTRA', '추가', '휴관일·휴무일 추가 근무(대휴와 짝)', 1, is_work=True),
             W('ANNUAL', '월차', '월차 1일', 0, leave=1),
             W('HALF', '반차', '월차 0.5일(오전·오후 구분 없음)', .5, leave=.5, is_work=True),
             W('FLEX', '시차', '시간 단위 휴가(원장에서 0.25일 차감)', .75, leave=.25, is_work=True),
             W('FLEX2', '시차2', '시간 단위 휴가(원장에서 0.25일 차감)', .75, leave=.25, is_work=True),
             W('COMP', '대휴', '추가 근무 보상휴가', 0, comp=1),
             W('TRIP', '출장', '출장', 1, is_work=True), W('EDU_DAY', '교육', '직무 교육', 1, is_work=True),
             W('OFFICIAL', '공가', '공가', 0), W('FAMILY', '경조사', '경조사 휴가', 0),
             W('SICK', '병가', '병가(유급 여부는 자료에 없음)', 0, 'UNDECIDED'),
             W('MENS', '생휴', '생리휴가(무급)', 0, 'UNPAID'), W('ABSENT', '결근', '무단 결근', 0, 'UNPAID'),
             W('OFF', '휴무', '정기 휴무(월요일 휴관 포함)', 0, 'NONE')]
    put = lambda k, v: M[k].__setitem__('values', v)
    put('MC_WORK_CODE', work)
    put('MC_SITE', [V('RAIM01', '서울로봇인공지능과학관', closed_weekday='MON')])
    put('MC_EMP_TYPE', [V('REGULAR', '정규(4대보험)', payroll_sheet='11월급여내역'), V('SHORT', '단기', payroll_sheet='11월급여내역(단기)'), V('EXT', '지원(급여 제외)')])
    put('MC_GRADE', [V(c, l, position_allow=p, duty_allow=0, emp_type=t, pay_label=pl) for c, l, p, t, pl in (
        ('GM', '매니저', 200000, 'REGULAR', '매니저'), ('DOCENT_LEAD', '해설팀장', 200000, 'REGULAR', '해설사'),
        ('PLAN_LEAD', '기획팀장', 200000, 'REGULAR', '해설사'), ('EDU_LEAD', '교육팀장', 200000, 'REGULAR', '해설사'),
        ('DOCENT', '해설사', 0, 'REGULAR', '해설사'), ('TECH', '테크니션', 0, 'REGULAR', '시설관리'),
        ('DESIGNER', '디자이너', 0, 'REGULAR', '홍보디자인'), ('SHORT_AIDE', '단기', 0, 'SHORT', '단기'), ('SUPPORT', '지원', 0, 'EXT', '-'))])
    put('MC_DUTY', [V(c, l, min_staff=0, shift_code=s) for c, l, s in (
        ('ADMIN', '관리', 'W1'), ('DOCENT', '해설', 'W2'), ('EDU', '교육', 'W3'), ('PLAN', '기획', 'W4'), ('GUIDE', '안내', 'W5'), ('TECH', '테크니션', 'W6'), ('DESIGN', '디자인', 'W7'), ('SHORT_AIDE', '단기지원', 'WS'))])
    M['MC_WORK_REASON'] = dict(name='배치 구역(단기)', used_in='attendance_day.work_reason', values=[V(c, l) for c, l, _ in ZONES])
    put('MC_LEAVE_REQ_TYPE', [V(c, l, to_work_code=c) for c, l in (('ANNUAL', '월차'), ('HALF', '반차'), ('FLEX2', '시차2'), ('COMP', '대휴'), ('OFFICIAL', '공가'), ('FAMILY', '경조사'), ('MENS', '생휴'))])
    put('MC_LEAVE_TYPE', [V('ANNUAL', '월차'), V('COMP', '대휴'), V('HOURS', '시간 적립(연장근무누적)'), V('OFFICIAL', '공가')])
    vr = M['MC_VALIDATION_RULE']
    vr['values'] = [v for v in vr['values'] if v['code'] not in ('V03', 'V03B')]
    for v in vr['values']:
        v['label'] = {'V14': '급여 처리 미정 코드 사용', 'V04': '월차 잔여 음수'}.get(v['code'], v['label'])
    put('MC_PAY_ITEM', [V('BASE_PAY', '기본급(월)', scope='EMPLOYEE'), V('POSITION_ALLOW', '직책수당', scope='GRADE'), V('MEAL_MONTHLY', '식대(월, 비과세)', scope='SITE'),
                        V('DAILY_WAGE', '단기 일당', scope='SITE'), V('MONTHLY_STD_HOURS', '월 소정근로시간', scope='SITE'), V('RETIRE_RESERVE', '퇴직금 충당금', scope='SITE')])
    src = {'F': 'pay_rule BASE_PAY × 재직일/30', 'G': 'MC_GRADE.position_allow', 'K': '퇴사자 leave 잔여', 'I': 'overtime_request(OVERTIME, PAY, CONFIRMED)', 'J': 'overtime_request(HOLIDAY, PAY, CONFIRMED)',
           'D': 'attendance_day 무급 코드(생휴·결근)', 'L': 'MEAL_MONTHLY × 재직일/30', 'M': 'floor10(기본급~식대)', 'Q': 'floor10(과세표준×0.9%)', 'T': '공제 항목 합', 'U': 'M − T', 'Z': '지급합계 합 ÷ 12'}
    ssrc = {'n': 'attendance_day WS', 'F': '일당 × 근무일수(attendance_day WS)', 'J': '기본급 합', 'EI': 'floor10(J×0.9%) — 4대보험 가입자', 'K': 'floor10(J×3%) — 사업소득자', 'L': 'floor10(J×0.3%) — 사업소득자', 'M': '공제 항목 합', 'N': 'J − 공제'}
    hq = lambda c: len(c) > 2
    col = [V('R_' + c, l, sheet='11월급여내역', source=s, kind='AUTO') for c, l, s in (('ORG', '소속', 'MC_SITE'), ('ITEM', '항목', 'MC_GRADE.pay_label'), ('NAME', '이름', 'employee.name'), ('DAYS', '근무일·산정 일수', 'employee.hire_date·퇴사일'))]
    col += [V('R_' + c[0], c[1], sheet='11월급여내역', source='본사 입력' if hq(c) else src[c[0]], kind='HQ_INPUT' if hq(c) else 'AUTO') for c in RA_COLS]
    col += [V('S_' + c[0], c[1], sheet='11월급여내역(단기)', source='본사 입력(4대보험 가입자)' if hq(c) else ssrc[c[0]], kind='HQ_INPUT' if hq(c) else 'AUTO') for c in RA_SCOLS]
    put('MC_PAYROLL_COL', col)
    return M


def raim(mm):
    iss = []

    def add(i, item, al, a, bl, b, effect, go='pay'):
        iss.append(dict(id='src:RAIM:' + i, item=item, a=a, b=b, al=al, bl=bl, effect=effect, go=go))

    M = raim_master(mm)
    work = M['MC_WORK_CODE']['values']
    code_of = {v['label']: v['code'] for v in work}
    ded = {v['code']: v['attrs']['leave_deduct'] for v in work}
    grades = {v['label']: v for v in M['MC_GRADE']['values']}
    duty_of = {v['attrs']['shift_code']: v['code'] for v in M['MC_DUTY']['values']}

    # 11월 근무표 (30일은 12월 시트에 있음)
    wb = book(RA_SCH)
    s11, s12 = wb['근무스케줄(11월)'], wb['근무스케줄(12월)']
    assert s11.cell(3, 13).value == 1 and s11.cell(3, 41).value == 29 and s12.cell(3, 7).value == 30, '근무표 열 위치가 바뀌었습니다'
    people, att = [], {}
    for r in range(5, 22):
        eid, cnt = f'R{r - 4:02d}', {}
        for d in range(1, ND + 1):
            lab = str(s11.cell(r, 12 + d).value if d < 30 else s12.cell(r, 7).value).strip()
            c = code_of.get(lab)
            assert c, f'모르는 근무 표기: {lab} ({r}행 {d}일)'
            att[f'{eid}|{day(d)}'] = dict(plan=c, actual=c)
            if c[0] == 'W':
                cnt[c] = cnt.get(c, 0) + 1
        people.append(dict(id=eid, name=s11.cell(r, 6).value.strip(), title=re.sub(r'\s', '', str(s11.cell(r, 4).value)), main=max(cnt, key=cnt.get), total=s11.cell(r, 52).value))
    by = {p['name']: p for p in people}

    # 월차 원장
    lv, hire, ledger = wb['월차'], {}, {}
    for r in range(3, 42, 2):
        nm = lv.cell(r, 2).value
        hire[nm] = iso(lv.cell(r, 1).value)
        ledger[nm] = dict(bal=lv.cell(r, 3).value, grant=lv.cell(r, 4).value, use=ledger_dates(lv, r, 5, 16))

    # 기성산출내역서: 급여내역 + 보험료
    pb = book(RA_PAY)
    pay, ins, wages, cost = pb['11월급여내역'], pb['보험료(요율)'], pb['11월임금자료'], pb['원가계산서(총괄표)']
    I = {ins.cell(r, 3).value: r for r in range(18, 39)}
    payrows = {pay.cell(r, 3).value: r for r in [*range(5, 22), *range(24, 28)]}
    emps, prior, hq, act, ot, changes, bank = [], {}, {}, {}, [], [], {}

    def hq_of(nm):
        v = lambda c: num(ins.cell(I[nm], c).value)
        return dict(R=v(6), S=v(7), N=v(8), O=v(9), P=v(10), O2=v(13), P2=v(14), R2=v(15), S2=v(16))

    def act_of(r): return dict(gross=pay.cell(r, 16).value, net=pay.cell(r, 22).value)

    for p in people:
        r, i, nm = payrows.get(p['name']), p['id'], p['name']
        e = dict(id=i, name=nm, type='REGULAR', grade=grades[p['title']]['code'], duty=duty_of[p['main']], hire=hire.get(nm) or day(1), contractEnd=None, base=0, leaveDate=None)
        emps.append(e)
        if r is None:
            e['type'] = 'EXT'
            add('ext-' + i, f"{nm} ({p['title']} 인력)", '근무표', '11월 근무 있음', '급여내역', '이름 없음', '급여 대상이 아니면 그대로, 맞으면 급여가 빠진 것', 'master')
            continue
        h = {**hq_of(nm), 'X': num(pay.cell(r, 23).value), 'B': num(pay.cell(r, 11).value), 'A': num(pay.cell(r, 12).value)}
        hq[i], act[i], e['base'] = h, act_of(r), pay.cell(r, 6).value
        a, b = grades[p['title']]['attrs']['position_allow'], num(pay.cell(r, 7).value)
        if a != b:
            add('pos-' + i, f'{nm} 직책수당', '직급 기준', won(a), '급여내역', won(b), '지급합계', 'master')
        if h['O2'] or h['R2']:
            e['leaveDate'] = day(30)
            changes.append(dict(id='PC-' + i, emp=i, type='RESIGN', eff=day(30), last=day(30), reason='ETC', memo='자료로 추정(퇴사 정산·12월 근무표에 이름 없음)', status='APPROVED'))
            add('leave-' + i, f'{nm} 퇴사 처리', '급여내역', '건강보험·소득세 퇴사 정산 있음', '인사 변동 기록', '퇴사일을 적은 자료가 없음', '앱에는 11/30 퇴사로 넣음(추정) — 퇴사일 확인 필요', 'close')

    for nm, r in payrows.items():   # 급여내역에만 있는 정규
        if r >= 24 or nm in by:
            continue
        m, i, days = re.match(r'(\d+)/(\d+)', pay.cell(r, 4).value), f'R{len(emps) + 1:02d}', pay.cell(r, 5).value
        start = f'2026-{int(m[1]):02d}-{int(m[2]):02d}'
        emps.append(dict(id=i, name=nm, type='REGULAR', grade='DOCENT', duty='DOCENT', hire=start, contractEnd=None, base=round(pay.cell(r, 6).value / days * 30), leaveDate=None))
        hq[i], act[i], prior[i] = {**hq_of(nm), 'X': 0, 'B': 0, 'A': 0}, act_of(r), dict(grant=0, used=0)
        changes.append(dict(id='PC-' + i, emp=i, type='HIRE', eff=start, reason=None, memo='급여내역 근무일에서 옮김', status='APPROVED'))
        add('new-' + i, f'{nm} (신규)', '급여내역', f'{pay.cell(r, 4).value} {days}일 급여', '근무표', '이름·근무코드 없음', '근무 근거 없이 급여가 나감 — 근무표에 채우면 V01이 사라짐', 'app:sch')

    # 단기인력 — 연락처 열(X)부터는 읽지 않음
    ws = next(w for w in book(RA_SHORT, read_only=True).worksheets if w.title == '11월 근로 현황표')
    works, total = {}, None
    for row in ws.iter_rows(min_row=4, max_row=40, max_col=18, values_only=True):
        if isinstance(row[0], dt.datetime):
            for c, _, k in ZONES:
                if row[k]:
                    works.setdefault(row[k].strip(), []).append((row[0].day, c, *[('0' + t)[-5:] for t in re.findall(r'\d+:\d+', row[k + 1])]))
        elif total is None and any(num(x) for x in row):
            total = row
    for j, (nm, ds_) in enumerate(works.items(), 1):
        r, i, n = payrows[nm], f'T{j:02d}', len({x[0] for x in ds_})
        emps.append(dict(id=i, name=nm, type='SHORT', grade='SHORT_AIDE', duty='SHORT_AIDE', hire=day(1), contractEnd=None, base=0, leaveDate=None, insured=bool(ins.cell(I[nm], 8).value)))
        hq[i], act[i] = hq_of(nm), act_of(r)
        if n != len(ds_):
            add('dup-' + i, f'{nm} 같은 날 두 구역', '근로 현황표', '하루에 두 번 적힘', '앱', '하루 한 번만 저장', '근무일수', 'app:short')
        for d, c, a, b in ds_:
            att[f'{i}|{day(d)}'] = {'plan': 'WS', 'actual': 'WS', 'in': a, 'out': b, 'brk': 60, 'reason': c, 'cover': None, 'conf': 'R01', 'proxy': True, 'sample': False}
        paid = pay.cell(r, 5).value
        if paid != n:
            add('days-' + i, f'{nm} 단기 근무일수', '근로 현황표', f'{n}일', '급여내역', f'{paid}일', f'일당 {won(pay.cell(r, 6).value / paid)} × {abs(n - paid)}일 차이', 'app:short')
    for c, l, k in ZONES:   # 현황표 아래 합계 줄과 실제 칸 수
        n, t = sum(x[1] == c for v in works.values() for x in v), num(total[k + 2]) / 7 if total else 0
        if n != t:
            add('zone-' + c, f'{l} 근무 건수', '칸을 센 값', f'{n}건', '현황표 합계 줄', f'{g(t)}건', '합계 수식 범위가 모자란 것으로 보임', 'app:short')

    # 연장근로: 자료에 사람별 11월 합계만 있음
    ows = book(RA_OT)['연장근로 현황표(11월)']
    pivot = {ows.cell(r, 12).value: ows.cell(r, 13).value for r in range(5, 15)}
    for r in range(6, 16):
        nm, h = ows.cell(r, 4).value, ows.cell(r, 9).value
        i = by[nm]['id']
        ot.append({'id': 'OT-' + i, 'emp': i, 'date': MON, 'lump': True, 'type': 'OVERTIME', 'from': '', 'to': '', 'comp': 'PAY', 'status': 'CONFIRMED', 'memo': '11월 합계(날짜별 내역은 PDF 신청서에 있음)', 'actualMin': round(h * 60)})
        if pivot.get(nm) != h:
            add('ot-' + i, f'{nm} 연장근로 시간', '현황표 명단', f'{g(h)}시간', '현황표 오른쪽 합계표', f'{g(pivot.get(nm, 0))}시간', '급여내역은 명단 시간으로 계산됨 — 합계표 새로 고침 필요', 'pay')

    for p in people:   # 월차 잔여 다시 계산
        L, i = ledger.get(p['name']), p['id']
        if not L:
            continue
        before = sum(1 if n is None else n for d, n in L['use'] if d < day(1))
        prior[i] = dict(grant=L['grant'] - 1, used=before)
        calc = L['grant'] - before - sum(ded[a['actual']] for k, a in att.items() if k.startswith(i + '|'))
        if abs(calc - L['bal']) > 1e-9:
            late, blank = [d for d, _ in L['use'] if d > day(30)], [d for d, n in L['use'] if n is None]
            why = f'원장이 12월 예정 {len(late)}건을 미리 뺌' if late else f"원장 {', '.join(d[5:] for d in blank)} 사용일수 칸이 비어 있음" if blank else '원장 값 확인 필요'
            add('bal-' + i, f"{p['name']} 월차 잔여(11월 말)", '근무표로 계산', f'{g(calc)}일', '월차 원장', f"{g(L['bal'])}일", why, 'leave')

    bk = wb['연장근무누적']   # 시간 적립
    for r in range(3, 39, 2):
        p = by.get(bk.cell(r, 2).value)
        if not p:
            continue
        s = lambda a, b: sum(num(bk.cell(r + 1, c).value) for c in range(a, b))
        acc, use, src = s(3, 20), -s(20, 29), num(bk.cell(r, 29).value)
        bank[p['id']] = dict(acc=acc, use=use, src=src)
        if abs(acc - use - src) > 1e-9:
            add('bank-' + p['id'], f"{p['name']} 시간 적립 잔여", '적립 − 사용', f'{g(acc - use)}시간', '연장근무누적 시트', f'{g(src)}시간', '대휴·시간 휴가로 쓸 수 있는 시간', 'leave')
        if src < 0:
            add('bankneg-' + p['id'], f"{p['name']} 시간 적립이 모자람", '연장근무누적 시트', f'{g(src)}시간', '있어야 할 값', '0시간 이상', '쌓인 것보다 더 썼음', 'leave')
    for p in people:
        if p['total'] != 29:
            add('row-' + p['id'], f"{p['name']} 근무표 일수 합계", '근무표 합계 칸', f"{g(p['total'])}일", '있어야 할 값', '29일', "근무표 집계 수식이 세지 않는 표기('시차'·'시차2'·'생휴')가 있음", 'app:sch')

    # 기성산출내역서 안에서 서로 다른 값
    a, b = wages.cell(11, 11).value, pay.cell(22, 11).value
    if a != b:
        add('bonus', '성과급(우수사원수당)', '임금자료', won(a), '급여내역 성과급 칸', won(b), f'급여내역은 실지급액에 안 넣고 옆 칸에 {won(pay.cell(22, 23).value)} — 지급·세금 처리 방법 확인', 'pay')
    a, b = wages.cell(5, 7).value, len(works)
    if a != b:
        add('headcount', '단기 인원', '임금자료', f'{a}명', '급여내역·현황표', f'{b}명', '인원 합계도 그만큼 어긋남', 'payS')
    a, b = num(ins.cell(9, 9).value), sum(num(ins.cell(r, 9).value) for r in range(35, 39))
    if a != b:
        add('ins-short', '단기 건강보험료', '보험료 직종별 표', won(a), '보험료 개인별 표', won(b), '직종별 표의 건강보험 합계가 그만큼 적음', 'payS')
    a, b = cost.cell(22, 6).value, round(cost.cell(22, 5).value / cost.cell(36, 5).value * 100, 1)
    if a != b:
        add('ratio', '건강보험료 구성비', '원가계산서', f'{g(a)}%', '금액으로 계산', f'{g(b)}%', '발주처에 내는 표라 먼저 고칠 것', 'pay')
    add('title', '직급 이름', '근무표', '해설팀장·기획팀장·교육팀장·테크니션·디자이너', '급여내역', '해설사·해설사·해설사·시설관리·홍보디자인', '직급을 하나로 정하고 급여 항목은 따로 연결', 'master')
    add('flex', "'시차'와 '시차2'", '근무표', '두 가지로 적음', '월차 원장', '둘 다 0.25일 차감', '같은 뜻이면 코드 하나로 합칠 것', 'master')
    add('otday', '연장근로 날짜', '현황표', '사람별 11월 합계만 있음', '개인별 신청서(PDF)', '날짜별 내역', '주 12시간 점검(V07)을 과학관은 할 수 없음', 'app:appr')
    add('contract', '계약 종료일', '근무표·월차·급여내역', '없음', '앱', '비워 둠', '계약 만료 점검(V09)이 돌지 않음 — 기준정보에서 입력', 'master')
    add('minstaff', '직무별 최소 인원', '받은 자료', '기준 없음', '앱', '0명으로 둠', '인원 부족 경고(V10)가 나오지 않음 — 기준정보에서 입력', 'master')

    cfg = dict(tab='로봇인공지능과학관', name='서울로봇인공지능과학관', mgr='R01', me='R03', shortCode='WS', cover=False, staffBy='CODE', offLabel='휴무',
               calNote='1 관리자 · 2 해설 · 3 교육 · 4 기획 · 5 안내 · 6 테크니션 · 7 디자인', leaveName='월차', leaveNote='입사일 기준 한 달마다 1일 발생',
               sheetReg='급여내역 [정규]', sheetShort='급여내역 [단기]', shortIn='09:30', shortOut='17:30', day=28, reasonByDuty={}, regCols=RA_COLS, shortCols=RA_SCOLS,
               foot='데이터: 2026년 11월 근무표(30일은 12월 시트)·월차·연장근무누적·연장근로 현황표·단기인력 근로 현황표·기성산출내역서 값입니다. 계약 종료일과 최소 인원은 자료에 없어 비워 두었습니다. 주민등록번호·계좌·연락처는 넣지 않았습니다.')
    rule = dict(hourlyBase='BASE_POS_MEAL', stdHours=209, otRate=1.5, prorate=30, meal=200000, empIns=0.9, unpaidCol=True, shortMode='DAILY', shortWage=0, shortHours=7, shortDaily=90000,
                shortMeal=0, weeklyHol=False, weekMin=15, bizTax=3, localTax=0.3, retire=True, weekLimit=12, closedDow=1, payDate='')
    req = [dict(id=f"LR-{k.replace('|2026-', '-')}", emp=k[:3], type=a['actual'], date=k[4:], status='APPROVED', by='R01', memo='근무표에서 옮김') for k, a in att.items() if a['actual'] in ('ANNUAL', 'HALF', 'FLEX2')]
    seed = dict(emps=emps, att=att, priorLeave=prior, bank=bank, hq=hq, leaveReq=req, ot=ot, changes=changes, close=dict(status='DRAFT', history=[]), audit=[])
    return dict(cfg=cfg, rule=rule, master=M, seed=seed, act=act, issues=iss)


def main():
    mm = museum()
    data = dict(MM=mm, RAIM=raim(mm))
    tpl = (OUT / 'template.html').read_text(encoding='utf-8')
    assert tpl.count('/*DATA*/null') == 1
    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    assert not re.search(r'\d{6}-?[1-4]\d{6}|01\d-\d{3,4}-\d{4}', txt), '주민번호·전화번호로 보이는 값이 있습니다'
    save = lambda f, s: (OUT / f).write_text(tpl.replace('/*DATA*/null', s), encoding='utf-8', newline='\n')
    save('timekeeping.html', txt)
    names = [(e['name'], f"{'화폐' if s == 'MM' else '과학관'} {e['id']}") for s, d in data.items() for e in d['seed']['emps']]
    for n, m in names:
        txt = txt.replace(n, m)
    assert not any(n in txt for n, _ in names)
    save('timekeeping_가림.html', txt)
    for s, d in data.items():
        print(s, '· 직원', len(d['seed']['emps']), '· 근무 칸', len(d['seed']['att']), '· 원본끼리 다른 곳', len(d['issues']))
        if '-v' in sys.argv:
            for i in d['issues']:
                print('  ', i['id'], '|', i['item'], '|', i['al'], i['a'], '|', i['bl'], i['b'], '|', i['effect'])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
