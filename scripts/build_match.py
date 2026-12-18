# -*- coding: utf-8 -*-
"""마스터코드·공통코드 ↔ 운영 시스템(PG·레거시) 매칭 분석

읽는 것: master-code/common_code.json · master-code/FNJ_ERP_내부값_대조.csv
        docs/시스템현황/02-schema-pg.md · 03-schema-legacy.md · 04-attendance.md(mst 23묶음)
만드는 것: docs/시스템현황/05-코드매칭.md · docs/시스템현황/match.html (로컬에서 여는 단독 화면)

python scripts/build_match.py                      # 02-schema-pg.md(문서 실측본)로
python scripts/build_match.py --catalog <json>     # 운영 PG 카탈로그를 새로 받은 파일로(scripts/match_catalog.sql 결과)
python scripts/build_match.py --dump-catalog <json> # 지금 읽은 PG 구조를 카탈로그 파일 형식으로 내보냄(형식 확인용)
매칭 표(LINKS)는 사람이 판단해 적은 것이다. 문서 모드에서는 적은 표·칸이 스키마에 없으면 멈추고,
카탈로그 모드에서는 멈추지 않고 '사라진 칸'으로 알린다(운영에서 칸이 바뀌었다는 뜻).
"""
import argparse, csv, json, os, re, sys
from collections import OrderedDict, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYS = os.path.join(ROOT, 'docs', '시스템현황')
MC = os.path.join(ROOT, 'master-code')

def save(path, text):
    """임시 파일에 쓴 뒤 바꿔 끼움. 편집기·브라우저가 잠깐 붙잡고 있으면 몇 번 다시 시도"""
    import time
    tmp = path + '.tmp'
    open(tmp, 'w', encoding='utf-8').write(text)
    for i in range(10):
        try:
            os.replace(tmp, path); return
        except OSError:
            time.sleep(0.5)
    sys.exit(f'{path} 을(를) 바꾸지 못했습니다. 이 파일을 연 프로그램을 닫고 다시 돌리세요.')

# ---------- 1. 시스템 스키마 읽기 ----------
def parse_schema(path, default_schema=None):
    """'### `schema`' 아래 '**표** (표, 추정 N행)' + '- 칸:' 줄을 읽음"""
    tables, enums = OrderedDict(), defaultdict(dict)
    sch, tbl = default_schema, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        m = re.match(r'### `([\w/.-]+)`', line)
        if m:
            sch = default_schema or m.group(1); tbl = None; continue
        m = re.match(r'\*\*`?([\w$]+)`?\*\* \(([^)]*)\)', line)
        if m and sch:
            tbl = m.group(1)
            rows = re.search(r'추정 ([\d,]+)행', m.group(2))
            tables[(sch, tbl)] = {'schema': sch, 'table': tbl, 'kind': '뷰' if m.group(2).startswith('뷰') else '표',
                                  'rows': int(rows.group(1).replace(',', '')) if rows else None, 'cols': OrderedDict()}
            continue
        if line.startswith('- 칸:') and tbl and (sch, tbl) in tables:
            for name, typ in re.findall(r'`(\w+)(?: ([^`]*))?`', line):
                tables[(sch, tbl)]['cols'][name] = (typ or '').replace('🔑', '').strip()
            continue
        if line.startswith('enum:') and sch:
            for name, vals in re.findall(r'`(\w+)`\(([^)]*)\)', line):
                enums[sch][name] = [v.strip() for v in vals.split(',')]
    return tables, enums

ap = argparse.ArgumentParser()
ap.add_argument('--catalog'); ap.add_argument('--dump-catalog')
ARGS = ap.parse_args()
STRICT = not ARGS.catalog
WARN = []   # 카탈로그 모드에서 모은 알림(사라진 칸·새 mst 묶음 등)

pg_md = open(os.path.join(SYS, '02-schema-pg.md'), encoding='utf-8').read()
m = re.search(r'운영 `erp_iam` 카탈로그 (\S+?)[,.]', pg_md)
MEASURED = {'pg': m.group(1) if m else '', 'source': '02-schema-pg.md(문서 실측본)'}
CAT = None
if ARGS.catalog:
    CAT = json.load(open(ARGS.catalog, encoding='utf-8'))
    pg_tables, pg_enums = OrderedDict(), defaultdict(dict)
    for t in CAT['tables']:
        pg_tables[(t['schema'], t['table'])] = {'schema': t['schema'], 'table': t['table'], 'kind': t.get('kind', '표'),
                                                'rows': t.get('rows'), 'cols': OrderedDict((c, ty) for c, ty in t['cols'])}
    for sch, es in CAT.get('enums', {}).items():
        pg_enums[sch].update(es)
    MEASURED = {'pg': CAT.get('measured_at', ''), 'source': os.path.basename(ARGS.catalog) + '(운영 PG 카탈로그)'}
else:
    pg_tables, pg_enums = parse_schema(os.path.join(SYS, '02-schema-pg.md'))
if ARGS.dump_catalog:
    json.dump({'measured_at': MEASURED['pg'], 'db': 'erp_iam',
               'tables': [{'schema': t['schema'], 'table': t['table'], 'kind': t['kind'], 'rows': t['rows'], 'cols': list(t['cols'].items())} for t in pg_tables.values()],
               'enums': {k: v for k, v in pg_enums.items()}, 'mst_groups': None},
              open(ARGS.dump_catalog, 'w', encoding='utf-8'), ensure_ascii=False)
lg_tables, _ = parse_schema(os.path.join(SYS, '03-schema-legacy.md'), default_schema='legacy')
TABLES = OrderedDict(list(pg_tables.items()) + list(lg_tables.items()))

def resolve(ref):
    """'schema.표.칸' → (schema, 표 전체 이름, 칸). 표 이름은 FNJ_ 접두어·끝부분만 적어도 됨(그 스키마에서 하나일 때)"""
    sch, tbl, col = ref.split('.')
    cands = [k for k in TABLES if k[0] == sch and (k[1] == tbl or k[1] == 'FNJ_' + tbl)]
    if not cands:
        cands = [k for k in TABLES if k[0] == sch and k[1].endswith('_' + tbl)]
    if len(cands) != 1:
        if STRICT: sys.exit(f'표를 찾지 못함(또는 여럿): {ref} → {cands}')
        WARN.append(f'사라진 표: {ref}'); return None
    t = TABLES[cands[0]]
    if col not in t['cols']:
        if STRICT: sys.exit(f'칸이 없음: {ref} (있는 칸: {", ".join(list(t["cols"])[:40])})')
        WARN.append(f'사라진 칸: {ref}'); return None
    return cands[0][0], cands[0][1], col

def enum_of(sch, typ):
    """칸 타입이 'iam.account_status' 같은 enum이면 값 목록"""
    m = re.match(r'(\w+)\.(\w+)', typ or '')
    return pg_enums.get(m.group(1), {}).get(m.group(2)) if m else None

# mst 거울에 실린 근태 관련 23묶음(04-attendance.md 11절)
att = open(os.path.join(SYS, '04-attendance.md'), encoding='utf-8').read()
m = re.search(r'### 마스터 코드\(mst[^\n]*\n+.*?묶음: ([^\n]+?)\. 도메인 표', att, re.S)
MST_GROUPS = [x.strip() for x in m.group(1).split(' · ')] if m else []
if CAT and CAT.get('mst_groups'):
    MST_GROUPS = list(CAT['mst_groups'])   # 운영 mst.FNJ_MST_group.name
elif len(MST_GROUPS) != 23:
    sys.exit(f'mst 묶음 목록을 읽지 못함: {len(MST_GROUPS)}개')

# ---------- 2. 우리 코드 읽기 ----------
cc = json.load(open(os.path.join(MC, 'common_code.json'), encoding='utf-8'))
cross = list(csv.DictReader(open(os.path.join(MC, 'FNJ_ERP_내부값_대조.csv'), encoding='utf-8-sig')))

ITEMS = OrderedDict()   # id → 항목
masters = OrderedDict()
for r in cc['reserved']:
    masters.setdefault(r['no'], []).append(r)
for no, rs in masters.items():
    fields = []
    for r in rs:
        keys = [x for x in cross if x['마스터 번호'] == no and x['필드'] == r['field']]
        vals = [(x['표준 키'].split('.')[-1] if x['표준 키'] else '', x['표준값'], x['검토 상태']) for x in keys]
        if not vals:
            vals = [('', v, '') for v in r['values']]
        fields.append({'field': r['field'], 'codes': r['codes'], 'kind': r['kind'], 'values': vals})
    ITEMS[no] = {'id': no, 'side': '마스터', 'name': rs[0]['name'],
                 'cat': {'M': '전사 마스터(M)', 'C': '공통 마스터(C)', 'X': '보조 산출값(X)'}[no[0]],
                 'owner': '', 'ref': no, 'fields': fields,
                 'n': sum(len(f['values']) for f in fields)}
for g in cc['groups']:
    ITEMS[g['code']] = {'id': g['code'], 'side': '공통코드', 'name': g['name'], 'cat': g['category'],
                        'owner': g['owner'], 'ref': g['ref'],
                        'fields': [{'field': g['name'], 'codes': [g['code']], 'kind': '공통코드',
                                    'values': [(c['code'], c['name'], '' if c.get('use', 'Y') == 'Y' else '사용 안 함') for c in g['codes']]}],
                        'n': len(g['codes'])}

# ---------- 3. 매칭 표 (사람이 판단해 적음) ----------
# mst 묶음 이름 → 우리 코드
MST_MAP = {
    '4대보험 적용': ['INSURANCE_COVERAGE'], '결재 상태': ['C13'], '겸직 여부': ['DUAL_JOB'], '고용·지급 구분': ['C10'],
    '근무 사유': ['WORK_REASON'], '근무조': ['WORK_SHIFT'], '근태 검증 등급': ['CHECK_SEVERITY'], '근태·휴가': ['C12'],
    '급여 기준 항목': ['PAY_ITEM'], '보상 방식': ['COMPENSATION_TYPE'], '사람': ['M04'], '사업장': ['M02'],
    '사업장 날 구분': ['SITE_OPEN_TYPE', 'HOLIDAY_YN'], '역할·권한 범위': ['X04'], '연장·휴일근로 구분': ['OVERTIME_TYPE'],
    '연장근로 사후 확인': ['OVERTIME_CHECK'], '월 마감 상태': ['CLOSE_STATUS'], '인사 변동 종류': ['HR_CHANGE_TYPE'],
    '재직 상태': ['C11'], '조직·직무·직책': ['M03'], '퇴사 사유': ['RESIGN_REASON'], '휴직 종류': ['ABSENCE_TYPE'],
    'ERP 근태 대상': ['ATTEND_SCOPE'],
}
# 같은 뜻의 칸: (우리 id, '스키마.표.칸', 강도, 메모)  강도 2 = 같은 뜻 칸 / 3 = 부분·후보
L = [
 ('M01', 'org.ORG_legal_entity.code', 2, '법인 원장 표(운영 0행)'),
 ('M02', 'org.ORG_site.code', 2, '사업장 원장(운영 4행, 04 실측)'), ('M02', 'org.ORG_site.kind', 2, '사업장 유형'),
 ('M02', 'kioskpass.KP_institution.institution_code', 3, '키오스크 기관 = 과학관 사업장'),
 ('M03', 'org.ORG_unit.code', 2, '조직 단위(33)'), ('M03', 'org.ORG_unit.kind', 2, ''),
 ('M03', 'org.ORG_job_code.code', 2, '직급·직무 사전(20)'), ('M03', 'org.ORG_job_code.type', 2, ''),
 ('M03', 'org.ORG_assignment.position_code', 2, '배치·직책'), ('M03', 'org.ORG_employment.grade_code', 2, '직급'),
 ('M03', 'legacy.FNJ_teacher.department_position', 3, '레거시 직책 문자열'),
 ('M04', 'iam.IAM_person.status', 2, '인물 상태 enum'), ('M04', 'iam.IAM_person.type_code', 2, '인물 역할'),
 ('M04', 'iam.IAM_person_type.code', 2, '인물 유형 사전(3행)'), ('M04', 'legacy.FNJ_teacher.teacher_type', 3, '레거시 사람 구분'),
 ('M05', 'registry.REG_entity.kind', 2, '사업 원장(entity_kind: business·program·engagement)'),
 ('M05', 'registry.REG_entity.status', 2, '사업 상태 enum'), ('M05', 'eduops.EDU_project.code', 3, '교육 운영 사업 코드(11)'),
 ('M06', 'registry.REG_entity.kind', 3, 'entity_kind=client(발주처)'),
 ('M06', 'ins.INS_school_master.code', 3, '학교 마스터'),
 ('M08', 'fin.FIN_account.account_code', 2, '계정과목(운영 0행)'), ('M08', 'fin.FIN_account.accounting_code', 2, ''),
 ('M08', 'fin.FIN_purpose.purpose_code', 3, '용도 → 계정'),
 ('M09', 'registry.REG_engagement.kind', 2, 'engagement_kind(proposal·contract)'),
 ('M09', 'registry.REG_engagement.outcome', 3, '수주 결과'),
 ('M10', 'ins.INS_program.state', 2, 'program_state enum'), ('M10', 'eduops.EDU_course.target_type', 3, '과정'),
 ('M12', 'fin.FIN_payment_method.kind', 2, '지출 수단(35)'), ('M12', 'fin.FIN_payment_method.card_kind', 2, ''),
 ('M12', 'fin.FIN_card_issuer.issuer_code', 2, '카드사'),
 ('C03', 'registry.REG_engagement.stage', 2, '수행건 단계'),
 ('C04', 'ins.INS_instructor_profile.affiliation_type', 3, '강사 소속 유형(기관 유형과 쪼갬이 다름)'),
 ('C04', 'ins.INS_school_master.level', 3, '학교급'),
 ('C05', 'legacy.FNJ_teacher.desired_sido1', 3, '희망 지역(시·도)'),
 ('C06', 'eduops.EDU_class.school_level', 2, '대상 학교급'), ('C06', 'eduops.EDU_class.grade', 2, '학년'),
 ('C06', 'eduops.EDU_course.target_type', 3, ''),
 ('C07', 'eduops.EDU_class.main_delivery_mode', 2, '주 운영 방식'), ('C07', 'eduops.EDU_class.assist_delivery_mode', 2, ''),
 ('C07', 'eduops.EDU_class.class_mode', 2, ''), ('C07', 'eduops.EDU_class.module_type', 3, ''),
 ('C09', 'ins.INS_enrollment.role', 2, '사업 참여 역할'), ('C09', 'staffing.STF_role.assignee_kind', 2, '배정 역할 어휘'),
 ('C09', 'ins.INS_instructor_profile.kind', 3, 'instructor_kind(professional·school_staff)'),
 ('C10', 'org.ORG_employment.employment_type', 2, '고용 형태'), ('C10', 'legacy.FNJ_teacher.work_type_sub', 3, ''),
 ('C11', 'legacy.FNJ_teacher.teacher_state', 3, '레거시가 아직 직원 정본'),
 ('C12', 'hr.HR_vacation.vacation_type', 2, '휴가 종류(값)'), ('C12', 'hr.HR_vacation_type.type', 2, '휴가 종류 표(0행)'),
 ('C12', 'hr.HR_attendance.state', 2, "출퇴근 기록 유형 in·out"),
 ('C13', 'wf.WF_doc.status', 2, '결재 문서 상태'), ('C13', 'wf.WF_doc_step.state', 2, '결재 단계 상태'),
 ('C13', 'wf.WF_doc_step.step_role', 2, '결재선 단계 종류'),
 ('C14', 'wf.WF_doc.doc_type', 2, '문서 종류(expense·trip·weekly·overtime_*)'),
 ('C14', 'registry.REG_entity.kind', 3, 'entity_kind=doc_type'),
 ('C15', 'ins.INS_compliance_item.type', 3, 'sensitivity enum은 표 칸 미확인'),
 ('X04', 'iam.IAM_role_grant.scope_type', 2, 'scope_type enum'), ('X04', 'iam.IAM_role_grant.role', 2, 'attendance_editor·viewer 등'),
 ('X04', 'org.ORG_role_grant.role', 2, 'ERP 역할'),
 ('SALES_STAGE', 'registry.REG_engagement.stage', 2, ''), ('SALES_STAGE', 'registry.REG_engagement.outcome', 2, 'won·lost·pending·withdrawn'),
 ('SEND_CHANNEL', 'ntf.NTF_message.channel', 2, 'mm·push'), ('SEND_CHANNEL', 'ntf.NTF_delivery.channel', 2, ''),
 ('SEND_CHANNEL', 'wf.WF_notification.channel', 2, ''), ('SEND_CHANNEL', 'legacy.FNJ_MSG_Send.message_type', 3, '문자 발송(뿌리오)'),
 ('TEACHER_STATUS', 'ins.INS_enrollment.state', 2, 'enrollment_state enum'),
 ('TEACHER_STATUS', 'legacy.FNJ_teacher.teacher_state', 3, ''),
 ('LABOR_COST_TYPE', 'eduops.EDU_class_session.pay_category', 3, '차시 비목'),
 ('SITE_OPEN_TYPE', 'hr.HR_holiday.kind', 3, '공휴일 종류'), ('HOLIDAY_YN', 'hr.HR_holiday.kind', 2, ''),
 ('HOLIDAY_YN', 'hr.HR_overtime.day_kind', 2, '야근 날 구분'), ('OVERTIME_TYPE', 'hr.HR_overtime.day_kind', 2, ''),
 ('CLOSE_STATUS', 'hr.HR_month_close.state', 2, '월 마감 상태(0행)'),
 ('OVERTIME_CHECK', 'hr.HR_overtime.status', 3, ''),
 ('RESIGN_REASON', 'org.ORG_assignment.reason', 3, '배치 사유'),
 ('CLASS_STATUS', 'classroom.class_run.state', 2, '수업 한 번 상태'), ('CLASS_STATUS', 'classroom.class_room.state', 3, ''),
 ('DOC_CHECK_RESULT', 'ins.INS_compliance_record.status', 2, 'compliance_status enum'),
 ('DOC_CHECK_RESULT', 'ins.INS_doc_submission.status', 2, ''),
 ('ASSIGN_STATUS', 'staffing.STF_application.status', 2, '신청(4만 행)'), ('ASSIGN_STATUS', 'staffing.STF_assignment.end_reason', 3, ''),
 ('GENDER', 'kioskpass.KP_ticket_detail.gender', 2, ''), ('GENDER', 'legacy.PS_odinol_user.gender', 3, ''),
 ('REQUEST_STATUS', 'hr.HR_vacation.state', 2, 'pending·approved…'), ('REQUEST_STATUS', 'hr.HR_overtime.status', 2, 'open…'),
 ('REQUEST_STATUS', 'fin.FIN_bank_change.state', 3, ''),
 ('ESIGN_STATUS', 'iam.IAM_signature.status', 2, ''),
 ('LEARNER_ATTENDANCE', 'classroom.participant.status', 3, ''),
 ('PORTAL_USER_STATUS', 'iam.IAM_account.status', 3, ''),
 ('AI_REQUEST_STATUS', 'weekly.WEEKLY_ai_run.status', 3, '주간보고 AI 초안'),
 ('PROOF_TYPE', 'fin.FIN_expense_item.evidence_type', 2, '증빙 종류'), ('PROOF_TYPE', 'fin.FIN_expense_bundle.evidence_type', 2, ''),
 ('BANK_CODE', 'ins.INS_bank_master.code', 2, '은행 마스터(25행)'), ('BANK_CODE', 'ins.INS_bank_account.bank_code', 2, ''),
 ('BANK_CODE', 'fin.FIN_bank_change.bank_code', 2, ''),
 ('SIDO', 'ins.INS_school_master.office_code', 3, '교육청 코드'), ('SIDO', 'legacy.FNJ_teacher.desired_sido1', 3, ''),
 ('RETENTION_PERIOD', 'wf.WF_doc.retention_class', 2, '보존 등급'),
 ('FAMILY_RELATION', 'hr.HR_emergency_contact.relation', 2, '비상연락처 관계'),
 ('GRANT_EXPENSE_ITEM', 'eduops.EDU_class_session.pay_category', 3, ''),
 ('CLASS_PLAN_STATUS', 'eduops.EDU_class.status', 2, '수업 상태(379)'),
 ('CLASS_REQUEST_STATUS', 'eduops.EDU_class.intake_source', 3, ''),
 ('CONSULT_TYPE', 'consult.CST_program.code', 2, '상담 유형'), ('CONSULT_TYPE', 'consult.CST_session.program_code', 2, ''),
 ('CONSULT_RESULT', 'consult.CST_session.status', 3, ''),
 ('ACCOUNT_STATUS', 'iam.IAM_account.status', 2, 'account_status enum'),
]
# 코드처럼 보이지만 매칭 대상이 아닌 기술 칸
TECH = re.compile(r'^(http_status|result|join_code|idem_scope|code|status|source|kind|scope|method|content_type|result_status|result_code|oauth_state|stage|mode|type|state|role|channel)$')
CODEISH = re.compile(r'(status|state|kind|type|role|reason|category|stage|grade|level|mode|channel|purpose|scope|relation|provider|class|_code|gender|outcome)$', re.I)

links = defaultdict(list)
used = set()
for iid, ref, lv, note in L:
    if iid not in ITEMS:
        sys.exit(f'우리 코드에 없는 id: {iid}')
    hit = resolve(ref)
    if not hit:
        continue
    sch, tbl, col = hit
    t = TABLES[(sch, tbl)]
    typ = t['cols'][col]
    ev = enum_of(sch, typ)
    links[iid].append({'schema': sch, 'table': tbl, 'col': col, 'type': typ, 'level': lv, 'note': note,
                       'rows': t['rows'], 'enum': ev})
    used.add((sch, tbl, col))
for g, ids in MST_MAP.items():
    if g not in MST_GROUPS:
        if STRICT: sys.exit(f'mst 묶음 이름이 04 문서와 다름: {g}')
        WARN.append(f'mst 에서 빠진 묶음: {g}'); continue
    for iid in ids:
        links[iid].insert(0, {'schema': 'mst', 'table': 'FNJ_MST_value', 'col': 'code', 'type': '', 'level': 1,
                              'note': f'mst 묶음 「{g}」', 'rows': None, 'enum': None})

def norm(v): return re.sub(r'[^a-z0-9]', '', (v or '').lower())
for iid, ls in links.items():
    ours = {norm(c) for f in ITEMS[iid]['fields'] for c, _, _ in f['values'] if c}
    for x in ls:
        if x['enum']:
            hit = [v for v in x['enum'] if norm(v) in ours]
            x['enum_hit'] = hit

LEVEL = {1: '연결됨', 2: '같은 뜻 칸', 3: '후보', 0: '없음'}
for iid, it in ITEMS.items():
    ls = links.get(iid, [])
    it['level'] = min([x['level'] for x in ls]) if ls else 0
    it['links'] = ls

# 시스템에만 있는 코드 칸(우리 코드와 매칭 안 됨)
gaps = []
for (sch, tbl), t in TABLES.items():
    if t['kind'] == '뷰' or sch in ('mst', 'public'):
        continue
    for col, typ in t['cols'].items():
        if (sch, tbl, col) in used or col.endswith('_id') or col in ('http_status', 'result', 'join_code', 'idem_scope'):
            continue
        if CODEISH.search(col):
            gaps.append({'schema': sch, 'table': tbl, 'col': col, 'type': typ, 'enum': enum_of(sch, typ), 'rows': t['rows']})

# ---------- 4. 집계 ----------
cols_order = ['mst'] + [s for s in OrderedDict.fromkeys(k[0] for k in pg_tables) if s not in ('mst', 'public')] + ['legacy']
stat = defaultdict(lambda: defaultdict(int))
for it in ITEMS.values():
    stat[it['side']][it['level']] += 1
sch_cnt = defaultdict(int)
for it in ITEMS.values():
    for s in {x['schema'] for x in it['links']}:
        sch_cnt[s] += 1
active_cols = [s for s in cols_order if sch_cnt[s]]
schema_info = {}
for line in open(os.path.join(SYS, '02-schema-pg.md'), encoding='utf-8'):
    m = re.match(r'\| `(\w+)` \| ([^|]+) \| ([^|]+) \| ([^|]+) \|', line)
    if m:
        schema_info[m.group(1)] = {'group': m.group(2).strip(), 'tables': m.group(3).strip(), 'rows': m.group(4).strip()}
schema_info['legacy'] = {'group': '레거시 MariaDB', 'tables': str(len(lg_tables)), 'rows': '실측 아님'}

MST_UNMAPPED = [g for g in MST_GROUPS if g not in MST_MAP]
WARN += [f'새 mst 묶음(매칭 표에 없음): {g}' for g in MST_UNMAPPED]
data = {'measured': MEASURED, 'warn': WARN, 'mst_counts': (CAT or {}).get('mst_values') or {}, 'items': list(ITEMS.values()), 'cols': active_cols, 'schema': schema_info, 'gaps': gaps,
        'mst': MST_GROUPS, 'levels': LEVEL, 'enums': {s: e for s, e in pg_enums.items()},
        'counts': {'pg_tables': len(pg_tables), 'legacy_tables': len(lg_tables), 'links': sum(len(v) for v in links.values())}}

# ---------- 5. md 문서 ----------
def pct(a, b): return f'{a / b * 100:.0f}%' if b else '-'
md = []
A = md.append
mas = [i for i in ITEMS.values() if i['side'] == '마스터']; com = [i for i in ITEMS.values() if i['side'] == '공통코드']
A('# 마스터코드·공통코드 ↔ 운영 시스템 매칭 (2026-12-18)\n')
A('> `python scripts/build_match.py` 가 만든 문서입니다. 화면으로 보려면 같은 폴더의 `match.html` 을 브라우저로 여세요.')
A('> 근거: `master-code/common_code.json`(마스터 38·공통코드 72그룹)·`FNJ_ERP_내부값_대조.csv`, `02-schema-pg.md`(운영 PG 카탈로그 실측), `03-schema-legacy.md`(엔티티 정적 분석), `04-attendance.md`(mst 23묶음).')
A(f"> 운영 PG 기준: {MEASURED['pg']} ({MEASURED['source']})" + (' · 알림 ' + str(len(WARN)) + '건: ' + '; '.join(WARN) if WARN else ''))
A('> **매칭은 이름·뜻으로 판단한 것입니다.** 시스템의 varchar 칸에 실제로 어떤 값이 들어 있는지는 읽지 않았습니다(enum 칸만 값 비교).\n')
A('## 1. 한눈에\n')
A('| 구분 | 항목 | 연결됨(mst) | 같은 뜻 칸 | 후보 | 시스템에 없음 |')
A('|---|---|---|---|---|---|')
for side, lst in (('마스터', mas), ('공통코드', com)):
    s = stat[side]; n = len(lst)
    A(f'| {side} | {n} | {s[1]} ({pct(s[1], n)}) | {s[2]} ({pct(s[2], n)}) | {s[3]} ({pct(s[3], n)}) | {s[0]} ({pct(s[0], n)}) |')
A('')
A('- **연결됨**: nest 의 마스터 코드 거울 `mst` 스키마에 실려 시스템이 읽는 것(근태 관련 23묶음 → 우리 코드 24개).')
A('- **같은 뜻 칸**: 같은 뜻의 표·칸이 운영 DB 에 있지만, 그 칸이 우리 코드를 참조하지는 않는 것(값 표기가 서로 다를 수 있음).')
A('- **후보**: 관련 칸은 있으나 쪼갬이 다르거나 일부만 겹치는 것. 사람이 확인해야 함.')
A(f'- 시스템 쪽: 운영 PG 표·뷰 {len(pg_tables)}개, 레거시 엔티티 {len(lg_tables)}개 중 우리 코드와 이어진 칸 {len(used)}개. 코드처럼 쓰이지만 우리 코드에 없는 칸 {len(gaps)}개(4절).\n')
A('## 2. 코드가 시스템까지 가는 길\n')
A('```mermaid\nflowchart LR\n  R["fnj-erp-map 저장소<br/>master_code.csv · common_code.json"] -->|deploy.cjs| W["ERP Map 웹 공통코드 탭<br/>ERP_CODE · ERP_CODE_LOG<br/>(조회자도 고침, DB가 원본)"]\n  R -->|판 사본 prisma/master| M["nest mst 스키마<br/>group 23 · field 41 · value 155<br/>crosswalk 26 · release 1"]\n  M -->|생성 상수<br/>master-codes.generated.ts| D["도메인 표 hr · org · wf …<br/>(mst 에 FK 없음)"]\n  L["레거시 MariaDB<br/>FNJ_teacher 등"] -.->|crosswalk 26행| M\n  W -.->|자동 반영 없음| M\n```\n')
A('- 시스템이 실제로 읽는 마스터 코드는 `mst` 한 곳이고, **판 단위로 저장소에서 가져갑니다**(사람이 ERP 에서 고치지 않음).')
A('- ERP Map 의 공통코드 탭은 DB 가 원본이고 이제 조회자도 고칠 수 있습니다. **여기서 고친 값은 `mst` 로 자동으로 넘어가지 않습니다.** 저장소 파일(`common_code.json`)에 되돌려 넣고 판을 새로 실어야 시스템에 닿습니다.')
A('- 도메인 표는 `mst` 에 FK 를 걸지 않고 생성 상수로 씁니다. 그래서 칸 값과 코드가 어긋나도 DB 가 막지 않습니다.\n')
A('## 3. 항목별 매칭\n')
for side, lst in (('마스터', mas), ('공통코드', com)):
    A(f'### {side}\n')
    A('| 코드 | 이름 | 분류 | 값 | 매칭 | 시스템 칸 |')
    A('|---|---|---|---|---|---|')
    for it in lst:
        ls = '<br/>'.join(f"{'mst' if x['level'] == 1 else x['schema'] + '.' + x['table'].replace('FNJ_', '') + '.' + x['col']}"
                          f"{' (' + x['note'] + ')' if x['note'] else ''}" for x in it['links']) or '—'
        A(f"| `{it['id']}` | {it['name']} | {it['cat']} | {it['n']} | {LEVEL[it['level']]} | {ls} |")
    A('')
A('## 4. 시스템에만 있는 코드 칸 (우리 코드와 매칭 안 됨)\n')
A('코드처럼 쓰이는 칸(이름이 status·state·kind·type·role·reason 등) 가운데 우리 마스터·공통코드와 잇지 않은 것입니다. 대부분은 시스템 내부 상태(작업 큐·세션·로그)라 공통코드로 올릴 필요가 없지만, 업무 값이 섞여 있으면 공통코드 후보가 됩니다.\n')
A('| 스키마 | 칸 수 | 칸 (enum 이면 값) |')
A('|---|---|---|')
by = defaultdict(list)
for g in gaps:
    by[g['schema']].append(g)
for s, gs in by.items():
    A(f"| `{s}` | {len(gs)} | " + ', '.join(f"{g['table'].replace('FNJ_', '')}.{g['col']}" + (f"({'·'.join(g['enum'])})" if g['enum'] else '') for g in gs) + ' |')
A('')
A('## 5. enum 값 비교 (값을 알 수 있는 칸만)\n')
A('| 우리 코드 | 시스템 칸 | 시스템 값 | 우리 값과 같은 철자 |')
A('|---|---|---|---|')
for it in ITEMS.values():
    for x in it['links']:
        if x.get('enum'):
            A(f"| `{it['id']}` {it['name']} | {x['schema']}.{x['table'].replace('FNJ_', '')}.{x['col']} | {', '.join(x['enum'])} | {', '.join(x['enum_hit']) or '없음'} |")
A('')
A('## 6. 읽은 것')
A('')
A('1. **근태는 연결이 시작됐고 나머지는 아직입니다.** `mst` 에 실린 23묶음은 모두 근태·인사 쪽입니다. 사업·영업·재무·교육 쪽 코드는 같은 뜻의 칸은 있어도 코드로 이어지지 않았습니다.')
A('2. **값 표기가 다릅니다.** 시스템은 소문자 영어(`pending`·`approved`·`active`), 우리 공통코드는 대문자(`REQUESTED`·`APPROVED`·`ACTIVE`)이고 쪼갬도 다릅니다(예: 휴가 `pending→approved` 와 신청 상태 6단계). 이을 때는 crosswalk(대응표)가 필요합니다.')
A('3. **원본이 둘이 될 위험.** ERP Map 공통코드 탭(DB 원본)과 저장소 파일 → `mst`(판 원본)가 따로 움직입니다. 공통코드 탭에서 고친 내용을 저장소로 되돌리는 절차를 정해야 합니다.')
A('4. **원장 표는 있지만 비어 있는 곳**: `org.legal_entity`·`org.site`·`org.unit`·`org.job_code`(추정 0행, 04 실측으로는 site 4·unit 33·job_code 20), `fin.account`·`fin.purpose`(0행), `hr.vacation_type`(0행). 마스터를 싣기 좋은 시점입니다.')
A('5. **시스템에 아예 없는 영역**: 품목·재고 위치·개별 자산(M07·M11·C16·C17), 수납·재원·정산 판정(C19·C20·C22), 동의(C21), 세금·신고 코드 대부분. 분류표상 2·3단계 확장 영역과 겹칩니다.')
A('')
save(os.path.join(SYS, '05-코드매칭.md'), '\n'.join(md))

# ---------- 6. html ----------
tpl = open(os.path.join(ROOT, 'scripts', 'match_template.html'), encoding='utf-8').read()
html = tpl.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
save(os.path.join(SYS, 'match.html'), html)
print(f"항목 {len(ITEMS)}(마스터 {len(mas)} · 공통코드 {len(com)}) · 연결 {data['counts']['links']}줄 · 시스템 칸 {len(used)} · 미매칭 시스템 코드 칸 {len(gaps)}")
for side in ('마스터', '공통코드'):
    print(side, {LEVEL[k]: v for k, v in sorted(stat[side].items())})
for w in WARN: print('알림:', w)
print('→ docs/시스템현황/05-코드매칭.md, docs/시스템현황/match.html')
