"""'공통코드(Dictionary) 관리' 탭의 처음 값과 마스터 충돌 목록을 만듭니다.

python scripts/build_common_code.py
  master-code/FNJ_ERP_내부값_대조.csv → master-code/common_code.json

- groups  : 처음 넣을 그룹과 값. 이미 있는 파트 코드(P)·근태 전용(H)은 코드값을 그대로 옮기고,
            설계 문서에만 있던 상태값과 설계 가이드의 성별을 더합니다.
- reserved: 전사 마스터(M·C)와 계산·설정(X). 같은 이름의 그룹을 이 탭에서 만들지 못하게 막는 데 씁니다.
표가 비어 있을 때 한 번만 들어가고, 그 뒤에는 화면에서 고친 값이 원본입니다.
"""
import csv
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'master-code', 'FNJ_ERP_내부값_대조.csv')
OUT = os.path.join(ROOT, 'master-code', 'common_code.json')

STATE, REASON, KIND, SHARED = '진행 상태', '사유', '업무 분류', '공용값'
# 표준 키 앞부분 → (그룹 코드, 종류)
MOVE = {
    'P01.value': ('SALES_STAGE', STATE), 'P02.recommendation': ('BID_OPINION', KIND), 'P02.decision': ('BID_DECISION', KIND),
    'P03.value': ('PROCURE_ROUTE', KIND), 'P04.value': ('CONTRACT_METHOD', KIND), 'P05.value': ('PLACE_TYPE', KIND),
    'P06.value': ('ASSET_ROLE', KIND), 'P07.value': ('CONTENT_FORMAT', KIND), 'P07.device': ('CONTENT_DEVICE', KIND),
    'P08.value': ('SEND_CHANNEL', KIND), 'P09.value': ('NOTICE_TARGET', KIND), 'P10.value': ('SEND_PURPOSE', KIND),
    'P11.value': ('ABSENCE_TYPE', REASON), 'P12.value': ('DUAL_JOB', KIND), 'P13.scheme': ('INSURANCE_TYPE', KIND),
    'P13.coverage': ('INSURANCE_COVERAGE', KIND), 'P14.value': ('NATIONALITY_TYPE', KIND), 'P15.value': ('VULNERABLE_TYPE', KIND),
    'P16.value': ('DISABILITY_TYPE', KIND), 'P17.value': ('WORK_SHIFT', KIND), 'P18.value': ('ATTEND_SCOPE', KIND),
    'P19.value': ('TEACHER_STATUS', STATE), 'P20.value': ('LABOR_COST_TYPE', KIND), 'P21.value': ('SCHOOL_PRIORITY', KIND),
    'P22.state': ('CLASS_STATUS', STATE), 'P23.result': ('DOC_CHECK_RESULT', STATE), 'P24.state': ('ASSIGN_STATUS', STATE),
    'H01.opening': ('SITE_OPEN_TYPE', KIND), 'H01.holiday': ('HOLIDAY_YN', KIND), 'H02.reason': ('WORK_REASON', REASON),
    'H03.ot_type': ('OVERTIME_TYPE', KIND), 'H04.compensation': ('COMPENSATION_TYPE', KIND), 'H05.change_type': ('HR_CHANGE_TYPE', KIND),
    'H06.leave_reason': ('RESIGN_REASON', REASON), 'H07.close_state': ('CLOSE_STATUS', STATE), 'H08.pay_item': ('PAY_ITEM', KIND),
    'H09.execution_state': ('OVERTIME_CHECK', STATE), 'H10.severity': ('CHECK_SEVERITY', SHARED),
}
# 새 그룹: (코드, 이름, 종류, 분류 코드, 설명, [(값 코드, 이름)])
NEW = [
    ('GENDER', '성별', SHARED, 'HR-02-01', '설계 가이드 예시. 선택지는 실제 정책에 맞춰 정해야 함', [('M', '남성'), ('F', '여성'), ('U', '미응답')]),
    ('USE_YN', '예·아니오', SHARED, 'SY-01-03', '제안. 두 값만 있는 칸에서 같이 씀', [('Y', '예'), ('N', '아니오')]),
    ('REQUEST_STATUS', '신청 상태', STATE, 'HR-04-03', '휴가·연장 신청(근태 화면의 값). 결재 문서는 마스터 C13 결재 상태를 씀',
     [('REQUESTED', '신청'), ('APPROVED', '승인'), ('CONFIRMED', '실적 확인'), ('REJECTED', '반려'), ('CANCELED', '취소')]),
    ('ESIGN_STATUS', '전자서명 상태', STATE, 'GW-04-01', '설계 문서 GW·SY·HR에 따로 적힌 값을 하나로(HR 문서에는 거절이 없음)',
     [('SENT', '보냄'), ('VIEWED', '열람'), ('SIGNED', '서명 완료'), ('DECLINED', '거절'), ('EXPIRED', '만료')]),
    ('PURCHASE_STATUS', '구매 진행 상태', STATE, 'GA-01-01', '설계 문서 GA',
     [('REQUESTED', '요청'), ('APPROVED', '승인'), ('QUOTED', '견적'), ('ORDERED', '발주'), ('RECEIVED', '입고'), ('INSPECTED', '검수'), ('PAID', '지급')]),
    ('LEARNER_ATTENDANCE', '학습자 출결', STATE, 'ED-05-02', '설계 문서 ED. 직원 근태는 마스터 C12를 씀',
     [('PRESENT', '출석'), ('LATE', '지각'), ('EARLY', '조퇴'), ('ABSENT', '결석'), ('EXCUSED', '공결')]),
    ('WORK_ORDER_STATUS', '작업 지시 상태', STATE, 'PD-02-01', '설계 문서 PD',
     [('ORDERED', '지시'), ('WORKING', '작업 중'), ('DONE', '완료'), ('HOLD', '보류')]),
    ('ISSUE_STATUS', '이슈 상태', STATE, 'DV-01-05', '설계 문서 DV',
     [('OPEN', '접수'), ('PROGRESS', '진행'), ('DEPLOYED', '배포'), ('DONE', '완료')]),
    ('PORTAL_USER_STATUS', '포털 사용자 상태', STATE, 'SY-02-03', '설계 문서 SY',
     [('INVITED', '초대'), ('JOINED', '가입'), ('ACTIVE', '사용'), ('DORMANT', '휴면'), ('LEFT', '탈퇴')]),
    ('LESSON_DOC_STATUS', '교안 상태', STATE, 'KM-01-01', '설계 문서 KM',
     [('DRAFT', '작성 중'), ('REVIEW', '검토'), ('PUBLISHED', '발행'), ('PAUSED', '쉬기')]),
    ('AI_REQUEST_STATUS', 'AI 요청 상태', STATE, 'AI-03-07', '설계 문서 AI',
     [('RECEIVED', '받음'), ('RUNNING', '처리 중'), ('READY', '결과 나옴'), ('APPROVED', '승인'), ('REJECTED', '반려')]),
]
# 법령·신고 서식에 정해진 값과 현장에서 바로 쓰는 값(2026-12-18 웹 조사). 근거는 설명 칸에 적음.
# 나라에서 정한 번호가 있으면 그 번호를 코드로 씀(신고 파일·은행 이체 파일에 그대로 나가도록).
# (코드, 이름, 종류, 분류 코드, 설명, [(값 코드, 이름, 값 설명)])
LAW = [
    ('EI_LOSS_REASON', '고용보험 상실 사유', REASON, 'HR-05-02',
     '고용보험 피보험자격 상실신고의 사유 번호(고용보험법 제15조). 사실과 다르게 신고하면 과태료. 퇴사 사유(RESIGN_REASON)는 사내 분류, 이 값은 신고용. 세부 번호는 근로복지공단 코드표로 한 번 더 맞춰 볼 것', [
         ('11', '개인 사정 자진퇴사', '전직·학업 등 개인 사정'), ('12', '회사 사정 자진퇴사', '사업장 이전·근로조건 변동·임금체불 등으로 스스로 그만둠'),
         ('22', '폐업·도산', '폐업·도산·공사 중단'), ('23', '경영상 필요 퇴사', '경영상 필요에 따른 해고·권고사직·명예퇴직'),
         ('26', '근로자 귀책 퇴사', '징계해고·근로자 귀책 권고사직·계약해지'), ('31', '정년', '정년퇴직'),
         ('32', '계약기간 만료', '기간제 계약 만료·공사 종료'), ('41', '고용보험 비적용', '적용 제외·임의 적용 대상이 됨'), ('42', '이중고용', '다른 사업장에서 피보험자격 취득')]),
    ('WORK_HOUR_REDUCTION', '근로시간 단축 종류', REASON, 'HR-09-09',
     '법으로 신청할 수 있는 근로시간 단축. 단축 시간·기간 같은 값은 근태 규정 결정 뒤에 정함', [
         ('PREGNANCY', '임신기 단축', '근로기준법 제74조 제7항'), ('CHILDCARE', '육아기 단축', '남녀고용평등법 제19조의2'),
         ('FAMILY_CARE', '가족돌봄 단축', '남녀고용평등법 제22조의3'), ('OWN_HEALTH', '본인 건강 단축', '남녀고용평등법 제22조의3'),
         ('RETIRE_PREP', '은퇴 준비 단축', '55세 이상. 남녀고용평등법 제22조의3'), ('STUDY', '학업 단축', '남녀고용평등법 제22조의3')]),
    ('MANDATORY_TRAINING', '법정 의무교육', KIND, 'HR-07-01',
     '해마다 챙겨야 하는 법정 교육. 수료증·참석자 명단 같은 증빙은 3년 보관. 대상·시간은 사업장 규모에 따라 다름', [
         ('SAFETY', '산업안전보건교육', '산업안전보건법 제29조'), ('HARASSMENT', '직장 내 성희롱 예방교육', '남녀고용평등법 제13조'),
         ('DISABILITY_AWARE', '장애인 인식개선교육', '장애인고용촉진법 제5조의2'), ('PENSION', '퇴직연금 교육', '근로자퇴직급여보장법 제32조. 퇴직연금 가입자'),
         ('PRIVACY', '개인정보보호 교육', '개인정보보호법 제28조. 개인정보 취급자')]),
    ('ACCIDENT_TYPE', '사고 발생 형태', KIND, 'HR-08-04',
     '직원 산재와 관람객 안전사고에 같이 씀. 산업안전보건공단 「산업재해 기록·분류에 관한 기술지원규정」 부록1 분류와 맞춰 볼 것', [
         ('FALL_FROM', '떨어짐', ''), ('SLIP', '넘어짐', ''), ('BUMP', '부딪힘', ''), ('STRUCK', '물체에 맞음', ''),
         ('COLLAPSE', '무너짐', ''), ('CAUGHT', '끼임', ''), ('CRUSHED', '깔림·뒤집힘', ''), ('CUT', '절단·베임·찔림', ''),
         ('ELECTRIC', '감전', ''), ('FIRE', '화재·폭발', ''), ('TEMPERATURE', '이상온도 접촉', '화상·동상'),
         ('TRAFFIC', '교통사고', ''), ('ILLNESS', '업무상 질병', ''), ('ETC', '기타', '')]),
    ('ACCIDENT_LEVEL', '사고 보고 등급', KIND, 'CX-06-03',
     '보고 의무가 갈리는 기준. 박물관·과학관처럼 여러 사람이 쓰는 시설의 관람객 사고는 중대재해처벌법의 중대시민재해도 확인', [
         ('FIRST_AID', '현장 처치', '응급처치로 끝남'), ('HOSPITAL', '병원 이송', '병원 진료가 필요했음'),
         ('REPORTABLE', '산업재해조사표 대상', '사망 또는 3일 이상 휴업한 산재. 한 달 안에 조사표 제출(산업안전보건법 제57조)'),
         ('SERIOUS', '중대재해', '사망 1명 이상, 6개월 이상 치료할 부상 2명 이상 등. 지체 없이 보고(산업안전보건법 제54조)')]),
    ('PROOF_TYPE', '지출 증빙 종류', KIND, 'FI-05-03',
     '건당 3만 원(부가세 포함)을 넘는 지출은 적격증빙 4가지 중 하나를 받아야 함(법인세법 제116조). 못 받으면 2% 가산세. 증빙은 5년 보관', [
         ('TAX_INVOICE', '세금계산서', '적격증빙'), ('INVOICE', '계산서', '적격증빙. 면세 거래'),
         ('CARD', '신용카드 매출전표', '적격증빙. 체크카드 포함'), ('CASH_RECEIPT', '지출증빙용 현금영수증', '적격증빙'),
         ('SIMPLE', '간이영수증', '적격증빙 아님. 3만 원 이하'), ('WITHHOLDING', '원천징수영수증', '인건비·강사료'),
         ('TRANSFER', '계좌이체 확인', '적격증빙 아님. 따로 소명 자료 필요'), ('ETC', '기타 증빙', '')]),
    ('VAT_TYPE', '부가세 과세 유형', KIND, 'FI-02-01',
     '매출·매입 건마다 붙임. 교육 용역은 면세가 될 수 있어(부가가치세법 제26조) 계약마다 확인', [
         ('TAXABLE', '과세', '10%'), ('ZERO', '영세율', '0%'), ('EXEMPT', '면세', '계산서 발급'), ('NONE', '과세 대상 아님', '')]),
    ('TAX_INVOICE_AMEND', '수정세금계산서 사유', REASON, 'FI-02-04',
     '부가가치세법 시행령 제70조. 사유에 따라 작성일자와 발급 기한이 다름. 사유를 잘못 고르면 가산세', [
         ('ERROR', '기재사항 착오', '당초 작성일자'), ('OTHER_ERROR', '착오 외 사유', '사업자등록번호 잘못 적음 등. 확정신고기한 다음 날부터 1년 안'),
         ('AMOUNT', '공급가액 변동', '변동일자로 작성, 다음 달 10일까지'), ('RETURN', '환입', '환입일자로 작성, 다음 달 10일까지'),
         ('CANCEL', '계약 해제', '해제일자로 작성, 다음 달 10일까지'), ('LOCAL_LC', '내국신용장 사후 개설', '개설일 다음 달 10일까지'),
         ('DOUBLE', '착오에 의한 이중발급', '당초 작성일자'), ('NOT_TARGET', '면세 등 발급 대상 아님', '당초 작성일자'),
         ('RATE', '세율 착오', '당초 작성일자')]),
    ('BIZ_INCOME_CODE', '사업소득 업종 코드', KIND, 'FI-02-02',
     '강사료를 사업소득(3.3%)으로 줄 때 지급명세서에 적는 국세청 업종 코드. 다른 업종 코드는 필요할 때 국세청 코드로 더함', [
         ('940903', '학원강사·강사', '고용관계 없이 강의 실적으로 받는 강사'), ('940909', '기타 자영업', '')]),
    ('OTHER_INCOME_CODE', '기타소득 구분 코드', KIND, 'FI-02-02',
     '일시적인 강연료·원고료를 기타소득으로 줄 때 지급명세서에 적는 국세청 소득 구분. 71~74 같은 다른 번호는 홈택스 코드표로 확인해 더함', [
         ('76', '강연료 등', '고용관계 없이 일시적으로 제공한 강연·심사·자문'), ('75', '원고료 등', '저작·원고'),
         ('62', '그 밖의 필요경비 있는 기타소득', ''), ('60', '필요경비 없는 기타소득', ''), ('68', '비과세 기타소득', '')]),
    ('BANK_CODE', '은행 코드', SHARED, 'SY-01-04',
     '금융결제원 공동망 은행 코드 3자리. 급여·강사료 이체 파일과 계좌 등록에 씀. 앞자리 0까지 그대로 씀', [
         ('002', 'KDB산업은행', ''), ('003', 'IBK기업은행', ''), ('004', 'KB국민은행', ''), ('007', 'Sh수협은행', ''),
         ('011', 'NH농협은행', ''), ('012', '지역 농·축협', '단위농협. 농협은행과 다름'), ('020', '우리은행', ''), ('023', 'SC제일은행', ''),
         ('027', '한국씨티은행', ''), ('031', 'iM뱅크', '옛 대구은행'), ('032', '부산은행', ''), ('034', '광주은행', ''), ('035', '제주은행', ''),
         ('037', '전북은행', ''), ('039', '경남은행', ''), ('045', '새마을금고', ''), ('048', '신협', ''), ('071', '우체국', ''),
         ('081', '하나은행', ''), ('088', '신한은행', ''), ('089', '케이뱅크', ''), ('090', '카카오뱅크', ''), ('092', '토스뱅크', '')]),
    ('SIDO', '시·도', SHARED, 'SY-01-03',
     '행정표준코드 시·도 2자리. 교육 장소·실적 보고를 시·도별로 묶을 때 씀. 사내 권역(C05)과 따로', [
         ('11', '서울특별시', ''), ('26', '부산광역시', ''), ('27', '대구광역시', ''), ('28', '인천광역시', ''), ('29', '광주광역시', ''),
         ('30', '대전광역시', ''), ('31', '울산광역시', ''), ('36', '세종특별자치시', ''), ('41', '경기도', ''), ('43', '충청북도', ''),
         ('44', '충청남도', ''), ('46', '전라남도', ''), ('47', '경상북도', ''), ('48', '경상남도', ''), ('50', '제주특별자치도', ''),
         ('51', '강원특별자치도', '2023-06 옛 42에서 바뀜'), ('52', '전북특별자치도', '2024-01 옛 45에서 바뀜')]),
    ('RETENTION_PERIOD', '서류 보존 기간', KIND, 'SY-04-03',
     '문서마다 붙여 언제까지 두고 언제 지울지 정함. 법보다 긴 사내 기준이 있으면 그것을 따름. 개인정보는 기간이 끝나면 바로 파기(개인정보보호법 제21조)', [
         ('Y3', '3년', '근로자명부·근로계약서·임금대장·휴가 서류(근로기준법 제42조), 법정 교육 증빙'),
         ('Y5', '5년', '세금계산서·영수증 등 증빙(국세기본법 제85조의3), 전표(상법 제33조)'),
         ('Y10', '10년', '회계장부·중요 서류(상법 제33조)'), ('PURPOSE', '목적 달성까지', '동의받은 목적이 끝나면 파기'),
         ('PERMANENT', '영구', '사내 규정으로 정할 것')]),
    ('VISA_TYPE', '체류자격', KIND, 'HR-02-01',
     '외국인 직원·강사를 쓸 때 확인. 체류자격마다 할 수 있는 일이 다름(출입국관리법 제18조). 실제 취업 가능 여부는 하이코리아에서 사람마다 확인', [
         ('E-1', '교수', ''), ('E-2', '회화지도', '허가받은 기관에서만 강의'), ('E-7', '특정활동', ''),
         ('D-2', '유학', '시간제 취업 허가 필요'), ('D-10', '구직', '취업 제한'), ('F-2', '거주', ''), ('F-4', '재외동포', '단순노무 등 일부 제한'),
         ('F-5', '영주', ''), ('F-6', '결혼이민', ''), ('H-2', '방문취업', '허용 업종 제한')]),
    ('FAMILY_RELATION', '가족 관계', SHARED, 'HR-02-01',
     '경조사 휴가·가족돌봄 휴가·연말정산 부양가족에 같이 씀. 연말정산 관계 코드(국세청)와 맞출 때는 국세청 서식으로 확인', [
         ('SPOUSE', '배우자', ''), ('CHILD', '자녀', ''), ('PARENT', '부모', ''), ('SPOUSE_PARENT', '배우자의 부모', ''),
         ('GRANDPARENT', '조부모', ''), ('GRANDCHILD', '손자녀', ''), ('SIBLING', '형제자매', ''), ('ETC', '기타', '')]),
    ('GRANT_EXPENSE_ITEM', '보조사업 비목', KIND, 'FI-08-03',
     '국가사업 사업비를 비목별로 쓰고 정산할 때 씀(보조금법 제27조). e나라도움 예산 목 번호는 국고보조금 통합관리지침과 사업별 지침으로 맞출 것', [
         ('PERSONNEL', '인건비', ''), ('OPERATING', '운영비', ''), ('TRAVEL', '여비', ''), ('BUSINESS', '업무추진비', ''),
         ('RND', '연구개발비', ''), ('TANGIBLE', '유형자산', ''), ('INTANGIBLE', '무형자산', ''), ('ETC', '기타', '')]),
]
# 이미 옮겨 온 그룹에 법 근거로 더하는 값(새 DB에만 들어감)
EXTRA = {
    'ABSENCE_TYPE': [('MILITARY', '병역 휴직', '입영·소집 기간. 병역법 제74조'),
                     ('INJURY', '업무상 부상 요양', '요양 기간과 그 뒤 30일은 해고 금지. 근로기준법 제23조')],
}
# 가이드에 예시로 나오지만 이미 마스터가 있는 그룹 코드·이름
ALIAS = {
    'C11.employment_status': (['EMP_STATUS'], ['재직상태']),
    'C03.phase': (['PROJECT_STATUS', 'PROJECT_PHASE'], ['프로젝트 상태', '수행건 상태', '사업 진행 단계']),
    'M12.instrument_type': (['PAYMENT_TYPE'], ['결제 유형', '결제 수단']),
    'C13.approval': (['APPROVAL_STATUS'], []),
    'C10.relation': (['EMPLOYMENT_TYPE'], ['고용 형태']),
    'M09.contract_kind': (['CONTRACT_TYPE'], ['계약 유형']),
}
norm = lambda s: re.sub(r'[\s·_./()-]', '', s).lower()


def main():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    fields = {}
    for x in rows:
        fields.setdefault(x['표준 키'].rsplit('.', 1)[0], []).append(x)
    groups, reserved = [], []
    many = {x['묶음'] for x in rows if len({y['필드'] for y in rows if y['묶음'] == x['묶음']}) > 1}   # 칸이 둘 이상인 묶음만 그룹 이름에 칸 이름을 붙임
    for key, xs in fields.items():
        no, name, field, owner = xs[0]['마스터 번호'], xs[0]['묶음'], xs[0]['필드'], xs[0]['주관 기능']
        vals = {}
        for x in xs:
            vals.setdefault(x['표준 키'].rsplit('.', 1)[1], x)
        if no[0] in 'MCX':
            codes, names = ALIAS.get(key, ([], []))
            full = name if norm(name) == norm(field) else f'{name} {field}'
            # 묶음 이름과 '묶음+필드' 이름을 막음. '단위'·'현재 상태'처럼 흔한 필드 이름만으로는 막지 않음
            reserved.append({'no': no, 'name': name, 'field': field, 'kind': xs[0]['유형'],
                             'codes': sorted({key.split('.')[1].upper(), *codes}), 'names': sorted({name, full, *names}),
                             'values': [v['표준값'] for v in vals.values()]})
            continue
        code, kind = MOVE[key]   # 새 묶음이 생기면 여기서 KeyError — MOVE에 더할 것
        groups.append({'code': code, 'name': f'{name} · {field}' if name in many and norm(name) != norm(field) else name, 'desc': '', 'category': kind,
                       'owner': owner, 'ref': no,
                       'codes': [{'code': c.upper(), 'name': v['표준값'], 'use': 'N' if v['검토 상태'] == '보류' else 'Y',
                                  'desc': ' · '.join(filter(None, ['보류 — 확인한 뒤 사용' if v['검토 상태'] == '보류' else '', v['적용 조건']]))[:500]}
                                 for c, v in vals.items()]})
        groups[-1]['codes'] += [{'code': c, 'name': n, 'use': 'Y', 'desc': d} for c, n, d in EXTRA.get(code, [])]
    for code, name, kind, owner, desc, values in NEW:
        groups.append({'code': code, 'name': name, 'desc': desc, 'category': kind, 'owner': owner, 'ref': '',
                       'codes': [{'code': c, 'name': n, 'use': 'Y', 'desc': ''} for c, n in values]})
    for code, name, kind, owner, desc, values in LAW:
        assert len(desc) <= 500 and all(len(d) <= 500 for *_, d in values), code
        groups.append({'code': code, 'name': name, 'desc': desc, 'category': kind, 'owner': owner, 'ref': '',
                       'codes': [{'code': c, 'name': n, 'use': 'Y', 'desc': d} for c, n, d in values]})
    owners = {r[0] for r in csv.reader(open(os.path.join(ROOT, 'data', '03_전체분류표.csv'), encoding='utf-8-sig'))}
    assert all(g['owner'] in owners for g in groups), [g['code'] for g in groups if g['owner'] not in owners]
    # 스스로 충돌하지 않는지 확인
    codes, names = [g['code'] for g in groups], [norm(g['name']) for g in groups]
    assert len(set(codes)) == len(codes) and len(set(names)) == len(names), '그룹이 겹침'
    for r in reserved:
        assert not set(r['codes']) & set(codes), (r['no'], r['codes'])
        assert not {norm(n) for n in r['names']} & set(names), (r['no'], r['names'])
    for g in groups:
        cs = [c['code'] for c in g['codes']]
        assert len(set(cs)) == len(cs) and all(re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,39}', c) for c in cs), g['code']
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'groups': groups, 'reserved': reserved}, f, ensure_ascii=False, indent=1)
    hold = sum(c['use'] == 'N' for g in groups for c in g['codes'])
    print(f"그룹 {len(groups)} · 값 {sum(len(g['codes']) for g in groups)} (보류라 사용 안 함 {hold}) · 막을 마스터 {len({r['no'] for r in reserved})}개 {len(reserved)}칸")


if __name__ == '__main__':
    main()
