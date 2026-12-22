"""FNJ v7.1 마스터 검토본. master_code.csv와 근태 초안은 읽기만 한다."""
from pathlib import Path
from collections import Counter
import csv
import json
import re
import unicodedata
import openpyxl
from common import ROOT, current_xlsx, sheet_rows
from fnj_internal_values import attach_internal_values, add_use_examples

root = Path(ROOT)
out = root / 'master-code'
def readcsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

src = readcsv(out/'master_code.csv')
att = json.loads((root/'module-dev/attendance.json').read_text(encoding='utf-8-sig'))
book = Path(current_xlsx())
assert book.name.endswith('_v7.1.xlsx'), '새 판과의 대조 필요'
wb = openpyxl.load_workbook(book)
base = sheet_rows(wb['기준코드'])
families = sheet_rows(wb['사업군'])
features = {r['코드']: r for r in sheet_rows(wb['전체 분류표'])}
assert len(features) == 648 and len(base) == 33 and len(src) == 75 and len(families) == 27
for b,r in zip(base,src):
    assert (b['코드 묶음'], b['값']) == (r['묶음'],r['값']), r
assert len({r['묶음'] for r in src}) == len(src)
decisions = {}
for f in sorted((root/'docs/결정').glob('[0-9]*.md')):
    meta = dict(re.findall(r'^(번호|제목|상태|정할 사람): *([^#\n]+)',f.read_text(encoding='utf-8-sig').split('---')[1],re.M))
    decisions[meta['번호']] = {k:v.strip() for k,v in meta.items()}
assert len(decisions)==23 and all(x['상태']=='미결' for x in decisions.values())

# 묶음 번호는 검토용이다. 식별자는 기존 설계 번호를 보존하고 새 번호만 끝에 추가한다.
groups = {}
def group(code, name, refs, records, rule, example, proof, pending='', stage=2, web=''):
    old = {x['마스터 번호'] for x in src if x['마스터 번호']}
    kind = {'M':'기준 원장','C':'공통 코드','P':'파트 코드','H':'근태 전용','X':'계산·설정'}[code[0]]
    if code in old:
        origin = ('기준코드' if code in 'C01 C06 C07 C08 C09 C14 C15'.split() else
                  '사업군 시트' if code=='C02' else
                  '통합·분리안' if code in 'C03 C04 C05 C10 C12 C16'.split() else '기존 설계')
    elif code[0] in 'MC': origin='신규 제안'
    elif code.startswith('P'): origin='기준코드' if int(code[1:])<=10 else ('Campus 분석' if int(code[1:])>21 else '기존 설계')
    elif code.startswith('H'): origin='모듈 초안'
    else: origin='기존 설계'
    assert code not in groups and all(r in features for r in refs.split()),(code,refs)
    groups[code]=dict(id=code,name=name,kind=kind,origin=origin,owner=refs.split()[0],
        refs=refs.split(),record=records,rule=rule,example=example,evidence=proof,
        pending=pending.split(),stage=stage,web=web.split(),fields=[])
    return code

# 셀 한 칸은 값 하나. 값 사전과 원장 예시, 계산 결과, 보류 표기를 분리한다.
B='기준코드'; F='분류표'; S='기존 초안'; A='근태 초안'; N='신규 제안'
def field(g,key,title,entries,origin=B,mode='단일 선택',note=''):
    values=[]
    for entry in entries.split('|') if isinstance(entries,str) else entries:
        if isinstance(entry,str):
            token,label,*tail=entry.split('~')
            assert len(tail)<=3,entry
            case=tail[0] if tail else ''
            status=tail[1] if len(tail)>1 else origin
            use=tail[2] if len(tail)>2 else '검토'
        else:
            token,label,case,status,use=entry
        values.append(dict(code=token,label=label,case=case,origin=status,use=use))
    groups[g]['fields'].append(dict(key=key,title=title,mode=mode,note=note,values=values))
def ledger(g,key,title,entries,origin=F,note=''):
    field(g,key,title,entries,origin,'원장 예시',note or '동일 대상 검색 후 기존 ID를 참조한다. 예시 키를 실번호로 등록하지 않는다.')

g=group('M01','법인','SY-01-01 MG-05-01 FI-01-04 HR-02-01','company_id · 법인 1곳',
'급여·장부의 귀속 법인을 하나만 선택한다. 겸직은 법인별 발령 행으로 관리한다.',
'에이아이펀 소속을 별도 등록할 경우 같은 사람은 M04 번호를 재사용한다.','SY-01-01에 계열사 추가 등록 필요 명시','012',1)
ledger(g,'company_id','법인 참조','FNJ~에프엔제이~현재 기준 법인|AIFUN~에이아이펀~포함 범위 결정 전~분류표~보류')
g=group('M02','사업장','SY-01-02 HR-10-03 CX-01-01 PD-04-01','site_id · 사업장 1곳',
'명칭과 사업장 유형을 구분한다. 배치 이력에는 site_id만 둔다. 계열 여부는 M01 관계에서 읽는다.',
'한국은행 화폐박물관과 국립항공박물관은 유형이 같아도 근무표와 마감은 사업장별로 분리한다.','근태규정 요약 v1.0의 4개 사업장, 사업군 B2-1','012 014',1)
ledger(g,'site_id','사업장 참조','HQ~본사|LAB~연구소|TTC~교구 센터|FACTORY~공장|MONEY~한국은행 화폐박물관|AIR~국립항공박물관|RAIM~서울로봇인공지능과학관|CRAFT~서울공예박물관~B2-2, 준비 상태 검토~07 초안~보류')
field(g,'site_type','사업장 유형','HQ~본사|LAB~연구소|TTC~교구 센터|FACTORY~공장|ENTRUSTED~위탁 운영 시설~박물관·과학관',note='기존 ‘계열 법인 사업장’은 법인 확인 후 유형을 따로 정한다.')
g=group('M03','조직·직무·직책','HR-01-01 HR-01-02 CX-02-02 GW-01-01','org_id · 발령 기간별 조직과 직무',
'조직·급여 직급·배치 직무를 구분한다. 같은 직무 코드는 한 번만 정의하고 급여 직급에서 참조한다.',
'화폐박물관 총괄매니저가 안내를 지원할 때 급여 직급 GM을 유지하고 당일 직무는 GUIDE로 기록한다.','근태 master의 pay_grade 7개, duty 5개','021',1)
ledger(g,'org_id','조직 참조','HR_TEAM~경영지원 조직~정식 조직도와 발령일 확인|SITE_TEAM~현장 운영 조직~정식 조직도와 발령일 확인',N)
field(g,'role','직급·직무 사전','GM~총괄매니저~급여 직급 전용|SUB_MGR~부매니저~급여 직급 전용|DOCENT~전시해설|GUIDE~안내|SAFETY~안전관리|WEEKEND_AIDE~주말보조|EXHIBIT_AIDE~전시보조',A,'공용 사전','pay_grade는 7개, duty는 관리자 2개를 뺀 5개 중 각각 하나만 선택한다.')
g=group('M04','사람','SY-02-01 HR-02-01 TP-01-01 ED-05-01','person_id · 자연인 1명',
'사람은 한 번만 만들고 소속과 역할은 기간별 관계로 관리한다. 이름만으로 자동 병합하지 않는다.',
'직원 A가 주강사로 배정돼도 동일 person_id에 직원번호와 강사번호를 연결한다.','HR-02-01 레거시 번호 연결, 근태 employee.person_id','012 018',1)
field(g,'person_role','인물 역할','EMP~직원|TCH~강사|LEARNER~참가자|EXPERT~외부 전문가~TP-09-01~분류표|CONTACT~기관 담당자~CR-01-02~분류표',S,'관계별 한 값','동일인·역할·소속·기간의 중복을 금지한다.')
g=group('M05','사업·수행건','PJ-01-01 PJ-01-02 SD-06-05 FI-04-01','project_id → execution_id · 계약 차수별 수행건',
'사업 영구번호 아래 연도·차수·정산 단위로 수행건을 둔다. 전표·수업·증빙은 수행건 ID를 공유한다.',
'같은 디지털배움터를 다음 연도에 재계약하면 사업 ID는 유지하고 수행건을 추가한다.','사업 운영 흐름 2단계의 사업 35건, 수행건 11건','',1)
ledger(g,'project_id','사업 참조','LEARN~디지털배움터(경기)~B1-1|MUSEUM~화폐박물관 운영~B2-1|KIOSK~오디놀 판매·렌탈~B4-1')
field(g,'relation','사업 간 관계','PREVIOUS~전년 사업|SUCCESSOR~후속 사업|DERIVED~파생 사업',F,'관계별 한 값','PJ-01-03 기준. 반대 방향 관계를 중복 생성하지 않는다.')
g=group('M06','기관','CR-01-01 CR-02-01 SY-01-04 SD-01-01','org_party_id · 기관 1곳',
'발주처·학교·거래처 명부를 통합한다. 학교는 출처와 교육청 코드, 표준학교코드로 대조한다. 개인은 M04를 참조한다.',
'같은 학교의 계약과 수업은 동일 기관 ID에 연결하고 담당교사 교체는 연락 관계만 변경한다.','기준코드 정부부처 예시와 CR-02-01 학교 운영 자료','',1,'SCHOOL')
ledger(g,'org_party_id','기관 참조',[(k,v,'원문 예시. 등록 전 기준일의 공식 명칭 확인',B,'검토') for k,v in zip('SCI EDU LABOR FAMILY CULTURE INTERIOR INDUSTRY SME'.split(),base[26]['값'].split(' · '),strict=True)])
g=group('M07','품목·개별 자산','PD-01-01 PD-11-01 ED-08-02 FI-09-01','item_id · 모델 1종 / asset_id · 개체 1개',
'품목 하나에 일련 관리 자산을 연결한다. 대여·회수·폐기 시 같은 자산 번호를 쓴다.',
'같은 모델의 태블릿 10대를 구입하면 품목 1개와 자산 10개를 만들고 대여한 2대만 상태를 바꾼다.','B4-1·B4-2 제품과 B6-1 무료 대여','',1)
ledger(g,'item_id','품목 참조','ODINOL~오디놀~키오스크|FUNJOY~펀조이보드|RECO~레코보드|SBOT~S-bot|PINGPONG~핑퐁~외부 교구~기준코드|MICROBIT~마이크로비트~~기준코드|CODRONE~코드론~~기준코드')
field(g,'tracking','재고 관리 단위','QTY~수량 관리~소모품 등|SERIAL~개체 관리~반납받을 태블릿',N)
g=group('M08','계정과목','FI-01-01 FI-04-01 PJ-03-02 MG-01-04','account_id · 법인별 계정과목',
'원장 계정번호를 참조한다. 사업군과 거래 목적은 후보를 좁히는 조건이다. 확정 계정은 전표 한 줄에 하나다.',
'오디놀 판매는 제품매출, 유상 렌탈은 교구대여비수입을 검토한다. 자체 수업 출고에는 외부 매출을 만들지 않는다.','FI-01-01의 현행 80개 중 기준표에서 확인한 명칭만 발췌','022',1)
ledger(g,'account_id','계정 후보','PRODUCT~제품매출~B4 판매|EDU~교육비수입~B1 교육|DEV~개발및프로그램수입~B3, B4-3 또는 B5-2|RENT~교구대여비수입~B4 렌탈|MANAGE~위탁운영수입~B2-1|ETC~기타매출~B2-5 후보|GRANT~정부보조금~B5-1 원문|SUBSIDY~보조금수익~B5-3 원문',B,'회계 계정번호 원본은 미제공. 마지막 두 항목의 영업외 표기는 원문이며 회계 검토 후 대응한다.')
g=group('M09','매출 계약','SD-06-04 SD-06-03 SD-06-05 PJ-01-02 FI-04-01 GW-04-01','contract_id · 서명 계약 1건',
'매출 계약번호는 SD에서 발급한다. 계약 변경은 판 이력, 별도 서명한 차수 계약은 상위 계약을 참조한다.',
'다년 위탁계약의 2차 연도 변경금액을 새 매출 계약처럼 더하지 않고 해당 차수 최신 판에 연결한다.','SD-06-04에 일부 운영 중인 계약 목록과 PJ 수행건·FI 매출의 중복 방지','',1)
field(g,'contract_kind','계약 단위','SINGLE~독립 계약~단일 납품|FRAME~총괄 계약~차수 합산 시 제외|ANNUAL~차수 계약~상위 계약 필수',N)
field(g,'contract_status','계약 상태','PREP~체결 준비|SIGNED~체결|ENDED~만료|TERMINATED~중도 해지',N)
g=group('M10','교육 프로그램','ED-01-03 ED-03-01 TP-06-01 KM-01-01 SV-03-03','program_id · 재사용 과정 1개',
'표준 과정은 ED가 관리한다. 개정판은 버전으로, 사업별 기수와 수업 일정은 개설 이력으로 연결한다.',
'동일 SW 강사 양성 교안을 두 권역에서 쓰면 프로그램 1개에 개설 2건을 연결해 강사 양성 실적을 비교한다.','ED-01-03의 사업 간 재사용과 B1-2 강사 양성','',2)
field(g,'program_state','과정 판 상태','DRAFT~설계 중|AVAILABLE~개설 가능|SUSPENDED~개설 중지|RETIRED~종료',N)
g=group('M11','재고 위치','PD-04-01 PD-04-02 ED-08-02 CX-10-01 GA-01-03','location_id · 사업장 내 재고 위치 1곳',
'PD가 사업장 하위 위치를 관리한다. 이동 한 건에 출발지와 도착지를 각각 하나씩 기록하고 재고량은 이동으로 계산한다.',
'TTC에서 현장으로 보낸 키트는 센터 재고에서 빠지고 현장 인수 전까지 운송 중 수량으로 남는다.','사업 운영 흐름 8단계에 12월 교구 일정 누락 9곳 기록, CX 매장 재고 대조','',2)
field(g,'location_type','위치 유형','STOCK~창고·보관 구역~TTC|SHOP~매장~뮤지엄 숍|SITE~현장 인수처~학교 수업|TRANSIT~운송 중~가상 위치|REPAIR~수리처~외부 수리 입고',N)

g=group('M12','지출수단','FI-05-01 FI-05-02 PJ-03-02 GW-01-01','instrument_id · 지출수단 식별자',
'FI만 수단을 등록한다. 사업비 귀속과 결재는 같은 수단 ID를 참조한다. 원문 카드번호는 코드명에서 제외한다.',
'같은 법인카드로 서로 다른 사업의 교구를 구매할 때 수단은 하나이고 수행건과 금액은 경비 행별로 배분한다.','FI-05-01에 지출수단 40개와 카드사 10곳 기록, Campus 4_데이터 12~14행','022',1)
field(g,'instrument_type','수단 유형','CORP_CARD~법인카드~카드 내역 대조~분류표|PERSONAL~개인 선지출~직원 환급 후보~Campus|TRANSFER~법인 계좌이체~계좌는 별도 제한 원장 참조~신규 제안',N)

g=group('C01','사업 구분','PJ-01-05 SY-01-05 FI-04-05 MG-01-05','수행건 1건의 주 과업',
'시설 운영 책임, 공공 정책 협약·목표·정산, 독립 계약 순으로 검토한다. 별도 정산 시 수행건을 나누고 공통은 선택하지 않는다.',
'같은 박물관의 상주 운영은 CX, 별도 전시 앱 제작 납품은 일반사업이다.','기준코드 사업 구분, 사업군 B2-4 예외','',1)
field(g,'business_type','주 과업','CX~CX~화폐박물관 관람·체험 위탁 운영|NAT~국가사업~디지털배움터 권역 목표·정산|GEN~일반사업~독립 발주 캠프·제품 판매')
g=group('C02','사업군','SY-01-05 PJ-01-01 FI-01-01 MG-01-01','사업분류 행 1개당 세부 사업군 하나',
'B1~B7은 상위 표시용이다. 세부 코드 하나로 상위를 구하고 C01은 계약별로 확인한다. B6-2·B7-1은 집계용, B7-2는 해외 속성 검토 전까지 보류한다.',
'학교 연수 B1-2는 공공 협약이면 국가사업, 학교 단독 계약이면 일반사업이다.','사업군 시트 27행의 대표 사례와 적용 예외. 제안·검토 사례도 포함','',1)
field(g,'family_code','세부 사업군',[(x['세부 사업군'].split()[0],x['세부 사업군'].split(' ',1)[1],
    x['대표 사업·고객']+' / '+x['계약별 적용 기준과 예외'],'사업군 시트',
    {'B6-2':'집계 전용','B7-1':'집계 전용','B7-2':'보류'}.get(x['세부 사업군'].split()[0],'검토')) for x in families],F)
parents={x['코드']:x['사업군'] for x in families}
g=group('C03','수행건 단계','PJ-01-02 SD-05-01 FI-04-01 PJ-06-04','제안·수행건별 현재 단계',
'현재 단계는 하나만 유지한다. 계약 없이 미수주로 종결할 수 있다. 기성 청구가 반복되면 진행 중인 운영 단계에 청구 이력만 추가한다.',
'다년 위탁사업이 11월 기성을 청구해도 운영을 유지한다. 마지막 준공·정산을 확인한 후 종료로 바꾼다.','기준코드 사업 진행 단계, CSV 수행건 상태와 단계, Campus 4_데이터 11행','',1)
field(g,'phase','현재 단계','NOTICE~공고 접수|PROPOSAL~제안 작성|NEGOTIATION~기술협상|CONTRACT~계약|KICKOFF~착수|OPERATION~운영|SETTLEMENT~기성·정산|COMPLETION~결과보고·준공|CLOSED~종료~최종 완료~기존 초안|LOST~미수주~수주 실패~기존 초안|STOPPED~중단~중단 사유와 직전 단계 보존~기존 초안',note='준비·진행·정산 완료는 시점이 모호하다. 계약·결과·정산 증빙과 대조 후 옮긴다.')
g=group('C04','기관 유형','CR-01-04 CR-01-01 SD-03-04 ED-02-01 FI-04-02','기관 1곳의 주 유형 + 수행건별 역할',
'기관 유형과 계약상 역할을 분리한다. 법적 설립 유형을 우선 확인하고 테크노파크 등 특성은 별도 속성으로 둔다. 개인은 M04를 사용한다.',
'공공재단이 한 사업의 전담기관인 경우 유형은 공공재단, 해당 사업 관계는 전담기관이다.','발주기관 유형·공공기관 유형·고객 유형 3개 목록','',1)
field(g,'institution_type','기관 주 유형','GOV~정부부처|NATIONAL~출연기관~지자체 출연기관 제외|PUB_SOE~공기업~기존 합산값 분리~신규 제안|PUB_QGA~준정부기관~지정 자료로 확인~신규 제안|LG_METRO~광역 지자체|LG_LOCAL~기초 지자체|LG_AFFIL~지자체 출연기관|ED_OFFICE~교육청~기관별 분리~신규 제안|ED_SUPPORT~교육지원청~기관별 분리~신규 제안|SCHOOL~학교|UNIV~대학~~07 초안|WELFARE~사회복지·지역 시설~기관으로 등록 가능한 경우만~07 초안|FOUNDATION~공공재단~출연·지정 유형 우선|CORP~민간기업|NONPROFIT~민간 비영리기관~복지법인 등~신규 제안|PUB_OTHER~기타 공공기관~지정 근거 확인~신규 제안')
field(g,'project_role','사업 내 역할','ORDERER~발주처~~분류표|AGENCY~전담기관|EVALUATOR~관리평가기관|PRIME~원청~~신규 제안|MEMBER~컨소시엄 참여사~~신규 제안|HOST~교육 수요기관~~신규 제안',B,'관계별 한 값')
field(g,'cluster','기관 특성','TP~테크노파크',B,'선택 속성')
g=group('C05','지역·권역','SY-01-03 ED-03-03 CR-02-01 PJ-02-05','교육 장소 주소의 지역 코드',
'행안부 법정동 기준의 시군구 식별값을 문자로 저장하고 적용일별 권역표로 변환한다. 행정동 코드와 혼용하지 않는다. 미매핑은 오류로 보낸다.',
'경기 디지털배움터 교육장은 경기권, 인천 SW미래채움 현장은 서울인천으로 묶는다.','B1-1 권역 사례와 기준코드 권역. 시도별 대응은 이번 제안','',2,'AREA')
field(g,'region','권역','SEOUL_ICN~서울인천~서울·인천|GG~경기권~경기|SE~경상권~부산·대구·울산·경북·경남|CENTRAL~강원충청권~강원·대전·세종·충북·충남|SW~제주호남권~광주·전북·전남·제주',B,'자동 산출','권역은 직접 입력하지 않는다. 전국 주소 원본은 행안부 자료와 기준일별 동기화가 필요하다.')
g=group('C06','교육 대상','ED-01-01 SD-03-01 SV-03-03 PJ-04-02','과정별 대상 행 또는 실적 집단',
'주 대상과 지원 특성을 나눈다. 여러 대상은 연결 행으로 저장한다. 실인원은 참여자 기준으로 중복 제거한다.',
'특수학급 초등 5학년 프로그램은 초고와 특수교육 대상 특성을 연결한다. 같은 참여자를 두 명으로 합산하지 않는다.','기준코드 교육 대상 20종, B3-1 교육자료','',2,'PRIV')
field(g,'audience','대상군','ELEM_L~초저(1–3학년)|ELEM_H~초고(4–6학년)|MID~중등|HIGH~고등|PRE~유아|TEACHER~교원|ADMIN~관리자|PARENT~학부모|INSTR~전문강사|SENIOR~고령층|STAFF~임직원|YOUTH~청년·대학생~B1-5 직무교육~07 초안|ADULT~성인 일반·재직자~~07 초안|FAMILY~가족~보호자와 자녀~07 초안',B,'관계별 한 값')
field(g,'support','지원·대상 특성','SPECIAL~특수(학급·학교)|MULTI~다문화|SLOW~느린학습자|DIS_VIS~시각|DIS_HEAR~청각|DIS_DEV~발달|DIS_PHY~지체|FARMER~농어민|SMB~소상공인',B,'관계별 한 값','프로그램 설계 대상이다. 개인에게 자동 부여하지 않는다.')
g=group('C07','교육 방식·운영 형태','ED-01-04 ED-13-02 ED-14-02 FI-04-06','과정의 방식 한 값, 수업 활동별 세부 형태',
'활동 단위의 세부 형태에서 방식을 구한다. 온·오프라인 활동을 함께 구성한 과정은 혼합이다. C18과 별개다.',
'사전 이러닝과 학교 방문 수업을 묶은 과정은 혼합이며 각 활동은 하나의 세부 형태만 갖는다.','기준코드 교육 방식·운영 형태, ED-13·14','',2)
field(g,'delivery','과정 방식','ON~온라인|OFF~오프라인|MIX~혼합',B,'자동 산출','활동 미편성 기획 단계에서만 임시 선택한다. 분류표 기능의 ‘온·오프라인’ 적용 표시는 혼합 수업을 뜻하지 않는다.')
field(g,'format','활동 형태','ON_LIVE~실시간 화상~온라인|ON_ELRN~이러닝~온라인|ON_REMOTE~원격연수~온라인|OFF_VISIT~방문~오프라인|OFF_GROUP~집합~오프라인|OFF_HUB~거점~오프라인|OFF_CAMP~캠프~오프라인|OFF_MOBILE~이동형~오프라인|OFF_ZONE~상설 체험존~오프라인|OFF_RESIDENT~위탁 상주~오프라인')
g=group('C08','횟수 단위','ED-03-01 TP-07-01 FI-06-03 PJ-04-02','수량 또는 단가 한 줄의 단위',
'수량은 숫자, 단위는 코드로 둔다. 환산 근거 없이 기수·회차·차시 수를 더하지 않는다.',
'강사 양성 2기 중 1회 방문해 3차시를 진행하면 회차 실적 1과 강의 시수 3으로 분리한다.','기준코드 차수 4종, Campus 4_데이터 35·37행','',1)
field(g,'count_unit','단위','COHORT~기수~양성·캠프 묶음|BLOCK~차수~계약 갱신·일정 구간|PERIOD~차시~수업 시수|VISIT~회차~방문 횟수')
g=group('C09','강사 역할·자격','TP-01-02 ED-04-02 FI-06-03 CX-04-01','강사 배정 1건의 정산 역할',
'주강·보조는 배정 역할이다. 교원·전문강사 자격은 별도 이력으로 둔다. 도슨트 급여 직무는 M03에서 연결한다.',
'교원 신분인 강사가 수업을 주도하면 배정은 주강사 한 건, 자격은 교원이다. 이중 단가를 막는다.','TP-01-02 세분류와 기준코드 차이인 에듀버스는 용도 확인','018 019',2)
field(g,'teaching_role','배정 역할','MAIN~주강사|ASSIST~보조강사|SUPPORTER~서포터즈|DGUIDE~디지털가이드|DOCENT~도슨트~M03 전시해설과 연결|EDUBUS~에듀버스~이동형 사업명인지 역할인지 확인~기준코드~보류')
field(g,'qualification','강사 자격','EXPERT~전문강사|TEACHER~교원',B,'관계별 한 값')
g=group('C10','고용·지급 구분','HR-02-02 HR-05-03 TP-07-03 FI-06-03','계약별 기간·시간·관계, 지급 건별 소득',
'계약 종료일과 주 소정시간을 별도로 보관한다. 단기·시간제 또는 급여대장 이름으로 소득을 추정하지 않는다. 세율은 시행일별 정책으로 분리한다.',
'박물관 기간제 해설사가 단시간으로 직접 고용될 수 있다. 별도 외부 특강은 계약과 실제 수행 관계를 확인하고 지급 건별로 분류한다.','직원구분 01, 근태 employee.employment_type와 SQL 주석의 자동 대응 재검토','011 013 015 022',1,'TERM TAX DAILY INS DISPATCH')
field(g,'term','계약 기간','OPEN~기간 정함 없음~종료일 없는 근로계약|FIXED~기간제~계약 종료일 확인',S,note='일용은 근로계약 기간의 세 번째 옵션으로 두지 않는다. 독립 용역에는 근로계약 필드를 비운다.')
field(g,'time_class','근로시간','FULL~통상|PART~단시간~같은 종류 업무의 통상근로자와 비교',S,note='주 소정시간은 숫자 필드다. 단시간과 단기 계약을 구분한다.')
field(g,'relation','고용·용역 관계','DIRECT~직접 고용|DISPATCH~파견~지휘·명령 등 실질 확인~기존 초안~보류|OUTSOURCE~용역·도급~상대 업체의 소속 인력|INDEPENDENT~독립 인적용역~계약 실질 확인~신규 제안',S)
field(g,'income','소득 구분','EARNED~근로소득~고용관계에 따른 강의|BUSINESS~사업소득~독립적·계속적·반복적 강의|OTHER~기타소득~독립적·일시적 특강',S,note='지급 건별 재무 확인 후 확정한다. 미판정은 NULL과 검토 사유를 남기고 자동 지급을 보류한다.')
field(g,'daily_system','일용 판단 제도','TAX~소득세|EMP_INS~고용보험',N,'제도별 한 행','제도별 판정일과 근거를 보관한다.')
field(g,'daily_result','일용 판정','YES~해당|NO~비해당|CHECK~확인 중',N,'제도별 한 값')
g=group('C11','재직 상태','HR-02-03 SY-02-02 FI-06-04 GW-01-01','법인별 고용관계와 기준일',
'법인별 발령 이력에서 현재 상태 하나를 읽는다. 전적은 이전 법인 종료와 새 법인 입사로 기록한다.',
'11월 말 계약 종료자는 퇴직 효력일 이후 신규 편성을 막되 퇴사 정산은 허용한다.','근태 인수 시험의 11월 말 계약만료 1건과 employee.status','012',1)
field(g,'employment_status','재직 상태','PENDING~입사 대기|ACTIVE~재직~근태 ACTIVE|LEAVE~휴직~기존 2값으로 내보내지 않음|RETIRED~퇴직~근태 LEFT 대응',S,note='전적은 H05 인사 변동에서 관리한다. 퇴직 시 다른 법인 겸직 여부를 확인한다.')

g=group('C12','근태·휴가','HR-10-04 HR-09-01 CX-02-04 FI-06-04 GW-01-01','사람·날짜·겹치지 않는 구간별 실제 근태',
'예정과 실적을 구분한다. 근무조는 P17, 휴관은 H01, 육아·가족돌봄휴직은 P11에서 관리한다. 휴가 원장에 같은 종류를 다시 만들지 않는다.',
'화폐박물관에서 연차자와 대체자는 각각 ANNUAL과 WORK 한 건이다. 대체자에게 사유 LEAVE_COVER와 원 근무자 링크를 붙인다.','근태 codes의 13개 표기, 11월 인수 시험의 연차·대체 9쌍','001 002 003 004 006 008 011 013 014',1,'WORK COMP')
field(g,'attendance','근태 사유','WORK~근무~W1–W4는 근무조|OFF~휴무~개인 비번|EDU~교육~현장 적용 확인~기준코드~보류|ANNUAL~연차|COMP~보상휴가~대휴 원장과 연결|FAMILY_EVENT~경조사|OFFICIAL~공가|SICK~병가~유무급은 별도 속성|TRIP~출장~~07 초안|SPOUSE_LOSS~배우자 유산·사산휴가~~07 초안|SPOUSE_BIRTH~배우자 출산휴가|MISCARRIAGE~유산·사산휴가|INFERTILITY~난임치료휴가|MATERNITY~출산전후휴가|FAMILY_CARE~가족돌봄휴가~휴직과 구분|ABSENT~결근~근태 초안에만 있음~근태 초안|HWAHYU~화휴~정의 미결~기준코드~보류|ANNIV~기념일~정의 미결~기준코드~보류')
field(g,'leave_unit','사용 단위','DAY~전일~~신규 제안|HALF~반일~기존 반차. ANNUAL과 조합~기준코드|HOURLY~시간~결정 008~분류표~보류',N,note='반일이면 실제 근무 구간과 휴가 구간을 분리하고 같은 시간을 두 번 차감하지 않는다.')
field(g,'paid_type','급여 처리','PAID~유급|UNPAID~무급~SICK_UNPAID는 SICK과 조합|NONE~해당 없음',A,'규칙 산출','규정·근무일·계약의 적용 기간으로 판단한다. 미확정은 공란과 검토 사유로 관리한다.')
g=group('C13','결재 상태','GW-01-01 HR-09-03 FI-05-04 GA-01-01','문서 판별 결재 상태',
'최종 승인 시 업무 반영을 한 번만 실행한다. 연장근무 실시·확인은 H09로 분리한다. 보완 요청 뒤 재상신은 같은 문서에 새 판으로 이력을 남기고, 반려는 문서를 종결한다(다시 하려면 새 문서). 결재자가 여러 명이어도 진행 중 문서는 SUBMITTED 하나이고, 어느 단계까지 왔는지는 결재선 단계(step)에서 읽는다.',
'연장근무 신청 REQUESTED와 인사 변동 SUBMITTED를 상신 하나로 조회한다. 이후 DONE은 결재 승인을 취소하지 않는다.','Campus 4_데이터 16~17행, 근태 master의 신청·승인 상태','009',1)
field(g,'approval','결재 상태','DRAFT~작성|SUBMITTED~상신~REQUESTED도 동일. 결재선 진행 중(결재 중)도 이 값|RETURNED~보완 요청~같은 문서를 고쳐 새 판으로 재상신. ERP 현재 시스템(12-17 결정)~ERP 현재|APPROVED~승인~최종 결재자 승인|REJECTED~반려~사유 필수. 문서 종결, 다시 하려면 새 문서(12-17 결정)|WITHDRAWN~회수~승인 전 기안자 회수(ERP canceled)',S)
g=group('C14','문서 종류','GW-02-01 PJ-05-02 KM-06-05 SY-04-03','문서 1건의 세부 유형',
'세부 유형 하나를 선택하면 상위 묶음과 결재·보존 정책을 조회한다. 파일 형식과 문서 종류를 혼용하지 않는다.',
'지출결의서와 첨부 전자세금계산서는 각각 문서 ID를 유지하고 한 증빙 묶음으로 연결한다.','기준코드의 문서 종류 4행 전체와 Campus 결재 문서 사례','009',1)
doc_keys=['NOTICE RFP SCOPE QUANT QUAL CAPACITY DECK SCRIPT QA COST QUOTE',
'NEGOTIATION SERVICE START PLAN AGREEMENT_PLAN BUSINESS_REG SOCIAL_CERT REGISTRY TAX_CLEAR INS_CLEAR',
'WEEKLY MONTHLY LOG VISITOR ATTENDANCE SIGN EQUIPMENT INSTRUCTOR SAFETY_PLEDGE SAFETY_CHECK CRIME_CONSENT PRIVACY_CONSENT AI_CONSENT',
'INSPECTION SERVICE_LIST WAGE EXPENSE TAX_INVOICE COMPLETION RESULT CHANGE SURVEY BEST EDU_PLAN LESSON TEXTBOOK WORKSHEET EXAM CERT']
docs=[]
for b,keys in zip(base[17:21],doc_keys,strict=True):
    docs.extend((key,v,b['코드 묶음'].split(' — ')[1],B,'검토') for key,v in zip(keys.split(),b['값'].split(' · '),strict=True))
assert len(docs)==50
field(g,'doc_type','문서 세부 유형',docs+[('LEAVE_REQ','휴가 신청서','인사·근태',N,'검토'),('OT_REQ','연장근로 신청서','인사·근태',N,'검토'),('TRAVEL','출장 신청서','인사·근태',N,'검토'),('HR_CHANGE','인사 변동 신고서','인사·근태',N,'검토')],note='마지막 4개는 근태·출장 결재에 필요한 추가 제안이다. 통합 동의서도 동의 내역은 C21 목적별로 분리한다.')
g=group('C15','정보 등급·보호 속성','SY-04-04 KM-03-02 CH-02-02 AI-04-03','파일·필드의 열람 등급과 보호 유형',
'열람 등급을 하나 정하고 보호 유형은 별도 행으로 연결한다. 개인 식별·민감정보는 근거와 권한을 확인하고 내보내기 전 가린다.',
'학교 수업 사진은 내부 등급이어도 개인 식별 가능성을 표시하고 외부 게시 전 C21의 범위를 대조한다.','사업 운영 흐름 7·13단계, Campus 문제점의 자료 분산','',1,'PRIV CONSENT')
field(g,'access_class','열람 등급','PUBLIC~공개|INTERNAL~내부|CONFIDENTIAL~대외비|SECRET~비밀~키·계정 원문은 전용 보관소')
field(g,'protection','추가 보호 유형','PII~개인정보|UNIQUE_ID~고유식별정보~민감정보와 구분~신규 제안|SENSITIVE~민감정보~건강 등 별도 근거 확인~신규 제안|CREDENTIAL~인증정보~키·계정 자료~신규 제안',B,'관계별 한 값','민감정보에는 개인정보 보호 규칙도 적용한다. 공개 등급과 보호 유형 충돌 시 공개를 보류한다.')
g=group('C16','품목 구분','PD-01-01 ED-08-02 FI-09-01 CX-10-01','품목별 종류·조달 방식',
'품목 종류와 자사·외부 구분은 독립이다. 구체적인 제품명은 M07에서 관리하고 장비인 경우만 세부 유형을 고른다.',
'S-bot은 자사 코딩 교구로, 수업용 구입 태블릿은 외부 구매 교육 장비로 구분한다.','기준코드 교구 구분·교육 장비 유형과 PD-01-01 제품 목록','',2)
field(g,'item_type','품목 종류','KIT~교구|EQUIP~교육 장비|KIOSK~키오스크~~분류표|CONSUMABLE~소모품~~신규 제안|PART~부품~~신규 제안|DIGITAL~디지털 제품~앱·콘텐츠~분류표|MERCH~매장 상품~뮤지엄 숍~신규 제안')
field(g,'supply_origin','조달 방식','OWN~자사 제작|BUY~외부 구매')
field(g,'device_type','장비 세부 유형','LAPTOP~노트북|TABLET~태블릿|ROBOT~로봇|DRONE~드론|XR~VR·XR 기기|PRINTER3D~3D프린터|NETWORK~네트워크(공유기)|CHARGER~충전함|DISPLAY~디스플레이',note='범용 대여 장비에 적용한다. 로봇 교구 키트는 대표 관리 목적을 먼저 정한다.')
g=group('C17','개별 자산 상태','PD-04-04 ED-08-01 FI-09-03 CX-05-02','asset_id별 현재 사용 상태',
'처분·분실·수리 중에는 대여를 막는다. 대여 중 분실하면 현재 상태는 분실로 바꾸고 기존 대여 이력은 보존한다.',
'무료 대여한 태블릿을 반납받으면 점검 대기로 돌리고 점검 완료 후에만 다시 배정한다.','PD-04-04 세 상태, CSV 교구·장비 상태, B6-1 무료 대여','',2)
field(g,'asset_state','현재 상태','IN_STOCK~정상|ASSIGNED~사업 배정~내부 사용~07 초안|RENTED~대여 중~~기존 초안|CHECK~점검 대기~~신규 제안|REPAIR~수리|LOST~분실~~기존 초안|DISPOSED~폐기~종결 상태',F)
g=group('C18','제공 채널','SY-08-01 ED-13-01 PD-04-01 FI-04-06 CH-01-01','제공 이력 한 줄의 전달 경로',
'제공 단위별로 적용한다. TTC 출고는 TTC가 우선이다. 채널이 다르면 행을 나누며 같은 매출을 두 번 연결하지 않는다.',
'온라인 캠프에 TTC 교구를 함께 보내면 온라인 수업 제공과 TTC 키트 출고를 각각 기록한다. 문자 발신은 별도 CH 코드다.','SY-08-01~03 채널별 제공·이용·매출, 결정 020','020',3)
field(g,'channel','제공 경로','ONLINE~온라인~플랫폼 이용|OFFLINE_ASSET~오프라인 자산~TTC를 통하지 않은 현장 자산|TTC~교구 센터~TTC에서 출고',F,note='공통 적용 범위는 결정 020 전까지 보류한다.')
g=group('C19','사업비 재원·부담 형태','PJ-03-04 FI-08-02 RD-02-01','예산 또는 집행 배분 한 줄',
'부담 주체와 현금·현물을 분리한다. 혼합 재원은 금액을 줄별로 분할하며 합계가 원거래와 같아야 한다.',
'정부 R&D의 기관부담 현물 장비는 기관부담과 현물로 기록한다. 정부지원 현금과 구분해 집계한다.','PJ-03-04 재원별 예산, B5-1·B5-3 협약사업','022',2,'RND')
field(g,'fund_source','재원','GRANT~지원금~정부지원 연구개발비 등|OWN~기관부담~자부담|PARTNER~기타 분담~협약에 별도 분담자 명시 시~신규 제안',F)
field(g,'contribution','부담 형태','CASH~현금|IN_KIND~현물',F,note='계약·협약에서 허용한 조합만 사용한다. 현물은 현금 입출금 집계에서 제외한다.')
g=group('C20','수납 거래 상태','FI-03-02 ED-12-03 ED-12-04 CX-04-04 CX-10-02 PD-09-02','결제 시도 1건의 현재 상태',
'승인과 입금을 대조한다. 부분 환불액은 원거래 아래 별도 행으로 저장한다. 주문·결제·은행 정산은 구분한다.',
'수강료 10만원 수납 후 3만원을 환불하면 부분 취소 상태로 잔액 7만원을 대조한다.','CX 매장 월 결산서, ED 환불·영수증, 외부 PG 연동 예시','022',2,'PG')
field(g,'payment_state','수납 상태','PENDING~처리 중~인증·승인 진행|WAIT~입금 대기~가상계좌 발급만 된 경우|PAID~수납 완료~결제 완료 확인|PARTIAL~부분 취소~취소액이 원금 미만|CANCELED~전액 취소~취소 처리 완료|FAILED~실패~승인 거절 등|EXPIRED~기한 만료~납부 기간 경과',N,note='PG 사례는 설계 참고용이다. FNJ 계약사 원코드와 거래 ID를 별도 보존한다.')
g=group('C21','동의 목적·상태','SY-04-02 CR-06-03 CH-02-02 KM-03-02 AI-04-03 ED-07-05','주체·목적·범위·고지 판별 이력',
'동의에 근거하는 처리마다 목적·매체·증빙·기간과 철회 이력을 기록한다. 동의가 필요하면 미확인·거부·철회·만료 시 이용을 보류한다.',
'교육 신청에 동의했어도 활동사진 게시 동의가 확인되지 않으면 해당 사진을 공개 게시 목록에서 제외한다.','사업 운영 흐름 13단계 활동사진과 CH-02-02 공개 전 확인','',1,'CONSENT PRIV')
field(g,'purpose','동의 목적','EDU~교육 운영|PORTRAIT~초상 이용·게시|MARKETING~홍보 수신|SHARE~제3자 제공|AI~생성형 AI 활용|SENSITIVE_EDU~교육 지원용 민감정보 처리',N,'목적별 한 행','처리 근거·필수 여부·법정대리인 확인은 별도 속성으로 관리한다.')
field(g,'consent','동의 상태','UNKNOWN~미확인|GRANTED~동의|REFUSED~거부|WITHDRAWN~철회|EXPIRED~만료~동의 기간이 끝나면 산출',N,'현재 상태 산출','현재일에 유효한 최신 증빙과 철회 이력에서 한 값만 읽는다.')
g=group('C22','사업비 정산 판정','PJ-06-05 FI-08-03 RD-02-03','집행 증빙 한 줄의 심사 결과',
'결재 승인과 정산 판정을 구분한다. 최종 인정액과 불인정액은 원 집행액과 일치해야 한다.',
'승인된 교구비 중 협약 외 품목만 인정되지 않으면 부분 인정과 제외 사유를 남긴다.','사업 운영 흐름 16단계 집행내역 파일 377건, PJ-06-05 소명 절차','022',2)
field(g,'settlement_result','심사 판정','OPEN~검토 전|REVIEW~검토 중|SUPPLEMENT~보완 요청~소명 자료 대기|ACCEPT~전액 인정|PARTIAL~부분 인정~인정 금액 필수|REJECT~전액 불인정~판정 사유 필수',N)
g=group('C23','품목 제공 목적','PD-06-01 PD-07-01 PD-07-02 ED-08-02 SV-03-03 FI-04-01','품목 공급 한 줄',
'판매·대여·내부 투입을 구분해 M08 계정 후보와 반납 의무를 정한다. 제공 목적만으로 매출을 확정하지 않는다.',
'펀조이보드는 판매 시 외부 매출 후보, 자체 수업 출고 시 사업 원가 추적, 무료 대여 시 반납과 사회공헌 실적을 관리한다.','B4-1·B4-2 판매와 자체 수업 예외, B6-1 태블릿 무료 대여','022',2)
field(g,'supply_purpose','제공 목적','SALE~판매~납품·검수|RENT~유상 대여~기간·대여료|LOAN~무상 대여~반납 예정일|INTERNAL~내부 투입~수업 수행건 연결|DONATE~무상 양도~소유권 이전, 반납 없음~신규 제안',F)

# 파트 전용 목록도 원문 묶음과 일대일 대조한다.
parts = [x for x in src if x['마스터 구분']=='파트 코드']
def part(i,title,refs,record,rule,example,opts='',pending='',mode='단일 선택',web=''):
    x=parts[i-1]
    assert title==x['묶음']
    g=group(f'P{i:02}',title,refs,record,rule,example,'기존 마스터 표 ‘'+title+'’ 및 '+refs.split()[0],pending,1 if 11<=i<=18 else 2,web)
    if opts: field(g,'value',title,opts,B if i<=10 else S,mode)
    return g
part(1,'영업 단계','SD-07-01 SD-05-01','기회 1건','수주 결과는 마지막 단계만 유지하고 미수주 시 C03과 연계한다.','나라장터 제안서 제출 뒤 평가 대기로 이동한다.','FOUND~공고 입수|REVIEW~타당성 검토|WRITE~제안서 작성|PREPARE~발표 준비|SENT~제출|EVAL~평가|FOLLOW~결과 대응|WON~수주~원문 결과 분리~신규 제안|LOST~미수주~원문 결과 분리~신규 제안')
g=part(2,'참여 판정','SD-02-05 MG-03-02','입찰 검토 1건','검토 의견과 최종 결정을 분리한다.','실무 검토가 조건부여도 대표 승인 후에만 참여를 확정한다.')
field(g,'recommendation','실무 의견','YES~참여권고|CONDITION~조건부|HOLD~보류|NO~불참')
field(g,'decision','대표 결정','GO~참여 확정|STOP~불참 확정')
part(3,'조달 경로','SD-01-01 SD-01-03','영업 기회 1건','최초 유입 경로만 선택한다.','공공 교육사업 모집공고에 응모한다.','BID~나라장터 공개입찰|CALL~모집공고 응모|DIRECT~수의·직거래|SUB~하도급·원청 경유')
part(4,'계약 방식','SD-06-02','계약 1건','계약 문서에 표시된 주요 방식을 선택한다. 법정 입찰 유형의 전체 목록으로 쓰지 않는다.','제안 평가 후 기술협상으로 계약한 용역을 분류한다.','NEGOTIATE~협상에 의한 계약|QUALIFY~적격심사|DIRECT~수의계약|SELECT~공모 선정|PRIVATE~민간 계약')
part(5,'장소 유형','CR-02-02 ED-14-02','교육장 1곳','발주처와 실제 교육 장소가 다르면 교육장 기준으로 기록한다.','교육청 발주 수업을 지역 도서관에서 진행하면 장소는 도서관이다.','SCHOOL~초·중·고·특수학교|EDU~교육지원청|SENIOR~노인복지관|DISABLED~장애인복지관|WELFARE~종합사회복지관|LIB~도서관|LIFELONG~평생학습관|COMMUNITY~행정복지센터|YOUTH~청소년수련관|CHILD~지역아동센터|MARKET~전통시장|COOP~농협|VILLAGE~마을회관|MUSEUM~박물관·과학관|STORE~기업 매장')
part(6,'자산 역할','KM-06-03 KM-03-03','파일과 사업의 관계','같은 파일을 복제하지 않고 사업별 사용 역할만 연결한다.','동일 영상의 편집본과 고객 납품본을 구분한다.','SOURCE~원본|WIP~중간 산출|DELIVERY~납품물|PROOF~기록·증빙|DOC~문서|BACKUP~백업|CLEANUP~정리 대상',mode='관계별 한 값')
part(7,'콘텐츠 형식','KM-02-03 DV-05-02','콘텐츠 판 1개','주 형식 하나를 선택하고 기기 제약은 별도 관리한다.','키오스크용 영상은 형식 영상, 대상 기기 키오스크로 기록한다.','VIDEO~영상|WEB~인터랙티브(웹)|APP~앱|XR~유니티·XR|BOOK~교안·교재')
field('P07','device','대상 기기','KIOSK~키오스크|TABLET~태블릿',B,'관계별 한 값')
part(8,'발신 채널','CH-01-01 CR-06-01','실제 발신 1건','채널별 발송 이력을 나눠 실패와 대체 경로를 추적한다.','알림톡 실패 후 문자로 보낸 경우 발신 이력 두 건을 묶는다.','WEB~홈페이지|BLOG~블로그|INSTA~인스타그램|YOUTUBE~유튜브|KAKAO~카카오 채널|NEWS~뉴스레터|SMS~문자|ALIMTALK~알림톡|MAIL~메일|PRESS~보도자료|SIGN~현장 디스플레이|LINK~공유 링크')
part(9,'알림 대상','CH-01-03 CH-04-06','수신자별 발송 관계','대상군이 겹치면 실제 발송 때 수신자와 채널 기준으로 중복 제거한다.','학교 담당교사가 강사에도 등록돼 있으면 같은 안내를 한 번만 보낸다.','SCHOOL_TEACHER~학교 담당교사|CONTACT~기관 담당자|CLIENT~발주처|STUDENT~학습자|PARENT~학부모|VISITOR~관람객|BUYER~구매·구독 고객|INSTRUCTOR~강사',mode='관계별 한 값')
part(10,'발신 목적','CH-01-03 CH-04-01','발신 1건','발신 건별 주 목적을 지정한다. 광고 포함 여부는 내용별로 별도 검토한다.','과학관 휴관 안내는 공지로 분류한다.','PROMO~홍보~모집·소식·성과|ALERT~알림~확정·변경·취소·마감|SHARE~공유~실적·서류|NOTICE~공지~휴관·점검')
part(11,'휴직 종류','HR-04-05 HR-09-09','휴직 발령 1건','C11 휴직 기간에만 연결한다. 하루 단위 휴가와 구분한다.','육아휴직 발령 시 C11은 휴직, 사유는 육아휴직이다.','PARENTAL~육아휴직|PARENTAL_SHORT~단기 육아휴직~~07 초안|SICK~병가 휴직|FAMILY~가족돌봄휴직|ETC~기타~근거 문서 필요')
part(12,'겸직 여부','HR-02-03 MG-05-04','사람·기준일','유효한 발령의 중첩과 결정 012에 따라 계산한다.','두 법인에 같은 사람이 재직하면 인물 ID는 하나로 유지한다.','SINGLE~단일|MULTI~겸직','012','자동 산출')
g=part(13,'4대보험 적용','HR-05-02','고용관계·보험별 이력','보험마다 적용 판정과 근거를 별도로 기록한다.','신규 채용자는 네 보험의 확인 결과가 각각 필요하다. 근무조에서 자동 판정하지 않는다.')
field(g,'scheme','보험 종류','PENSION~국민연금|HEALTH~건강보험|EMPLOYMENT~고용보험|ACCIDENT~산재보험',S,'보험별 한 행')
field(g,'coverage','판정','IN~적용|OUT~제외~근거 필요|REVIEW~확인 중~~신규 제안',S,'보험별 한 값')
part(14,'국적 구분·체류자격','HR-05-02 SY-04-04','신고 대상자','업무상 필요한 경우에만 권한을 제한해 기록한다. 체류자격은 공식 코드·유효기간을 별도 참조한다.','외국인 채용 시 보험별 판정 전에 해당 체류자격을 별도로 확인한다.','DOMESTIC~내국인|FOREIGN~외국인',web='PRIV')
part(15,'취약계층 유형','HR-02-01 SV-04-01','제도·대상자·인정 기간','원문 후보는 자격 확정값이 아니다. 시행령 해당 호와 증빙·유효기간을 확인한 뒤 SV에는 필요한 집계만 제공한다.','청년이라는 이유만으로 인정 인원에 포함하지 않는다.','LOW~저소득|SENIOR~고령|DISABILITY~장애|RETURN~경력단절여성|YOUTH~청년|UNEMPLOYED~장기실업|ETC~기타 인정 유형',mode='증빙별 한 값',web='SV PRIV')
part(16,'장애 여부·정도','HR-02-01 SV-04-01','제도별 증빙 1건','기존 경증 표기와 제도상 중증 해당 여부를 직접 등치하지 않는다. 미제출은 미확인이다.','고용 지원 집계는 증빙의 해당 제도·기간을 먼저 본다.','NONE~해당 없음|SEVERE~중증 해당|NON_SEVERE~장애인 중 중증 비해당~~신규 제안|UNKNOWN~미확인~~신규 제안',web='DISABILITY PRIV')
part(17,'근무조','HR-10-04 CX-02-01','사업장·날짜·근무 구간','화폐박물관에만 초기값을 적용한다. 같은 W1이라도 다른 사업장과 자동 통합하지 않는다.','W2 표기는 C12 근무와 화폐박물관 안내조 W2로 분리한다.','W1~전시해설~~근태 초안|W2~안내~~근태 초안|W3~안전~~근태 초안|W4~보조인력~~근태 초안','014')
part(18,'ERP 근태 대상','HR-04-12 CX-02-04','배치별 근태 적용','수기 기록도 증빙 링크를 별도로 보존한다.','단기 대체 인력의 대리 입력 범위는 결정 013 후 적용한다.','IN~대상|OUT~제외(수기 출근부)','013')
part(19,'강사 상태','TP-05-02 ED-04-02','강사 등록 1건','재직 상태와 분리하며 활성 인원 기준은 결정 018에 따른다.','강사 활동 중단 후 휴면으로 변경해도 과거 출강 기록은 유지한다.','REGISTERED~등록|ACTIVE~활동|DORMANT~휴면|EXCLUDED~제외','018 019')
part(20,'노무비 구분','FI-07-05 PJ-06-03','계약 원가 명세 한 줄','노무비와 다른 원가 항목을 구분해 기성 청구와 대조한다.','위탁 시설 기성 내역 중 현장 인건비는 노무비로 대조한다.','LABOR~노무비|COST~일반 경비|PROFIT~이윤','022')
part(21,'학교 우선 대상','CR-02-07 ED-02-04','사업·학교·기준별 관계','해당 연도 사업 지침으로 확인하며 중복 대상 학교 수는 기관 ID로 센다.','소규모 특수학교가 두 요건을 충족해도 실적은 한 학교다.','AREA~교육소외지역|SMALL~소규모|SPECIAL~특수학교|ETC~기타 정책 대상',mode='관계별 한 값')
for item in groups['P15']['fields'][0]['values']: item['use']='보류'

# 화폐박물관 모듈의 새 묶음 8개와 사후 확인용 내부 단계
new_hr=[m for m in att['master'] if m['group'].startswith('(새)')]
assert len(new_hr)==8
def hr(i,ref,unit,rule,example,pending='',web=''):
    m=new_hr[i-1]
    return group(f'H{i:02}',m['label'],ref,unit,rule,example,'화폐박물관 근태 초안 '+m['field'],pending,1,web)
g=hr(1,'HR-10-02 CX-02-01','사업장·일자','운영 여부와 공휴일 여부로 기존 4개 표기를 산출한다. 개인 휴무와 구분한다.','휴관일에 시설 점검 근무자가 있어도 사업장 휴관은 유지한다.','006 014')
field(g,'opening','개관 여부','OPEN~운영|CLOSED~휴관',A)
field(g,'holiday','공휴일 여부','Y~공휴일|N~공휴일 아님',N,'달력 참조','Y이면 연동 시 HOLIDAY_OPEN 또는 HOLIDAY_CLOSED로 내보낸다.')
g=hr(2,'HR-04-12 CX-02-03','실제 근무 구간','대체 근무 시 대체한 사람의 원래 편성 행을 지정한다.','11월 단기 A의 10일 중 주말보조 9일과 연차 대체 1일을 분리한다.','013')
field(g,'reason','근무 사유','REGULAR~정기근무|WEEKEND_SUPPORT~주말보조|LEAVE_COVER~연차 대체|EXHIBIT_SUPPORT~전시보조',A)
g=hr(3,'HR-04-03 CX-02-05','근로 구간과 판정 항목','겹치는 연장·야간·휴일을 한 칸에서 택일하지 않는다. 원천 시간은 한 번, 판정은 유형별 한 행으로 저장한다.','야간까지 이어진 연장근로는 구간을 나눠 해당 구간에 연장과 야간을 각각 연결한다.','006 010','WORK')
field(g,'ot_type','근무 조건','OVERTIME~연장|REST_DAY~휴무일~휴일과 자동 등치 금지|HOLIDAY~공휴일~개인별 휴일 근거 별도|NIGHT~야간|WEEKLY~주휴일~~신규 제안',A,'조건별 한 행','단일 ot_type만 받는 기존 초안은 복수 조건을 표현할 수 없다. 원천 구간과 조건 연결표가 필요하다.')
g=hr(4,'HR-09-06 HR-10-05','보상 대상 구간','서면합의·대상·적용일 확인 전에는 보상휴가 자동 적립을 막는다.','승인된 연장근로라도 합의 근거가 없으면 보상휴가로 자동 전환하지 않는다.','003 006','COMP')
field(g,'compensation','보상 방식','PAY~수당|COMP_LEAVE~보상휴가~서면합의와 적용 범위 확인~근태 초안~보류',A)
g=hr(5,'HR-02-03','인사 변동 사건','시행일과 변경 전후 값을 이력으로 남긴다.','전적은 C11의 장기 상태 대신 이전·이후 소속을 잇는 사건으로 남긴다.','012')
field(g,'change_type','변동 종류','HIRE~입사|RESIGN~퇴사|GRADE_CHANGE~직급 변경|DUTY_CHANGE~직무 변경|PAY_CHANGE~급여 기준 변경|ACCOUNT_CHANGE~계좌 변경|TRANSFER~계열사 전적~~기존 초안',A)
g=hr(6,'HR-02-03 HR-09-07','퇴사 발령','퇴사 사건에만 필수이며 법정 신고용 상실사유는 별도 대조한다.','11월 말 기간 종료가 확인된 발령은 계약만료로 기록한다.','011')
field(g,'leave_reason','퇴사 사유','CONTRACT_END~계약만료|PERSONAL~개인사유|ETC~기타~사유 기록',A)
g=hr(7,'HR-04-06 CX-02-05','사업장·귀속월·마감 판','잠금 이후 수정은 사유와 이전 판을 보존한다. 결재 상태와 분리한다.','현장 확정 뒤 본사 검토 중 오류가 확인되면 사유를 적고 작성 단계로 되돌린다.','014')
field(g,'close_state','마감 상태',[(k,t,s,A,'검토') for (k,s),t in zip(att['close']['states'],['작성','현장 확정','본사 검토','잠금','다시 엶'],strict=True)])
g=hr(8,'HR-05-01','항목·범위·적용일','코드는 항목만 표시한다. 금액·시간·일수는 적용일이 있는 제한된 급여 규칙표에서 조회한다. 비과세 종류는 같은 묶음의 두 번째 칸(tax_exempt)으로 둔다.','주말보조의 시급과 1일 식대는 서로 다른 항목으로 조회한다.','022')
# 12-22 사업장 정산 자동화(입사 때 급여 기준 받기)에서 빠진 항목. 근태 초안(화폐박물관)에는 없어 신규 제안으로 둔다
# 12-22 급여대장 항목: 본사 급여명세서와 사업장 급여대장에 있는데 빠진 것(언어수당은 ALLOWANCE_TYPE에서 옮김)
pay_extra={'DUTY_ALLOW':[('LANGUAGE','언어수당'),('RESEARCH_ALLOW','연구수당')],
           'MEAL_MONTHLY':[('TRANSPORT_MONTHLY','월 교통비'),('VEHICLE_MONTHLY','차량유지')],
           'HOURLY_WAGE':[('DAILY_WAGE','일급')],
           'MEAL_DAILY':[('BONUS','상여금'),('OVERTIME_PAY','연장근로수당'),('ANNUAL_LEAVE_PAY','연차수당'),('TRAVEL_PAY','출장수당')]}
pay_items=[]
for k,v in (s.split(' ',1) for s in new_hr[7]['values'].split(' · ')):
    pay_items.append((k,v,'',A,'검토'))
    pay_items+=[(c,n,'',N,'검토') for c,n in pay_extra.get(k,[])]
field(g,'pay_item','급여 기준',pay_items,note='급여대장에 적는 항목이다. 급여대장과 따로 이체하는 수당은 공통코드 수당 종류(ALLOWANCE_TYPE)를 쓴다. '
'통상임금 산입: BASE_PAY·POSITION_ALLOW·DUTY_ALLOW·LANGUAGE·RESEARCH_ALLOW·MEAL_MONTHLY·VEHICLE_MONTHLY. 통상임금 불산입: OVERTIME_PAY·ANNUAL_LEAVE_PAY(법정수당), BONUS(실적에 따라 주는 변동 상여), TRAVEL_PAY(실비변상), MEAL_DAILY(근무일마다 다름). TRANSPORT_MONTHLY는 실비 여부를 확인한 뒤 정한다.')
field(g,'tax_exempt','비과세 종류','NONE~비과세 아님|MEAL~식사대|CAR~자가운전보조금|CHILDCARE~출산·보육수당|RESEARCH~연구보조비|OVERTIME_PROD~생산직 연장근로수당',N,'항목별 한 값',
'코드는 비과세 종류만 표시한다. 한도 금액과 적용일은 급여 정책 표에서 조회한다. 한도를 넘은 금액은 같은 항목 안에서 과세로 나뉜다. 수당마다 기본 비과세 종류를 하나 연결한다. 기본 연결: MEAL_MONTHLY·MEAL_DAILY는 MEAL, TRANSPORT_MONTHLY는 CAR(조건 충족 시, HR 확인 필요), VEHICLE_MONTHLY는 NONE(주유비를 법인카드로 따로 내므로 과세로 두고 세무 확인 필요), RESEARCH_ALLOW는 RESEARCH(요건 충족 시, HR 확인 필요), 나머지는 NONE.')
g=group('H09','연장근로 사후 확인','HR-04-03 CX-02-05','승인 건별 실제 이행','C13 승인 이후에 실제 수행 결과를 별도 기록한다.','연장근로 실시 후 현장에서 DONE, 관리자가 확인하면 CONFIRMED가 된다.','근태 master 신청·승인 상태와 SQL overtime_request.status','006',1)
field(g,'execution_state','실행 단계','DONE~실시 완료|CONFIRMED~사후 확인',A)

for code,name,ref,unit,rule,case,options in [
('X01','수습 여부','HR-06-01','발령별 기준일','수습 시작·종료일로 계산한다. 수습이 없으면 해당 없음으로 구분한다.','종료일 다음 날 수습 종료로 표시한다.','ACTIVE~수습 중|END~수습 종료|NA~해당 없음~~신규 제안'),
('X02','인건비 배분(참여율)','RD-03-02 FI-07-04','사람·사업·참여 기간','비율과 금액을 숫자로 저장하고 대상 기간 합계를 해당 협약과 대조한다.','두 과제의 60%와 40%는 별도 배분 행이다.',''),
('X03','시설 운영 등급','CX-08-04','시설·보고 기간','관람·안전·만족도·결원 지표와 승인한 기준판으로 산출한다. 임계값 미결 시 미산출로 둔다.','월간 결원 지표가 빠지면 정상으로 간주하지 않는다.','GREEN~초록|YELLOW~노랑|RED~빨강'),
('X04','역할·권한 범위','SY-02-02 SY-03-02','역할과 참조 ID','역할별 유효기간과 허용 대상 원장 ID를 지정한다.','현장 관리자는 M02의 배정 사업장만 조회한다.','COMPANY~법인~M01~기존 초안~검토|SITE~사업장~M02|ORG~조직~M03|PROJECT~사업~M05')]:
    group(code,name,ref,unit,rule,case,'기존 마스터 표 코드 아님')
    if options:field(code,'output',name,options,S,'권한 설정' if code=='X04' else '자동 산출')

webrefs = {
'TERM':['기간제법 제2조','계약 기간 유무를 구분하는 근거다.','https://www.law.go.kr/LSW/lsInfoP.do?efYd=20261208&lsiSeq=285375'],
'TIME':['근로기준법 제2조','같은 종류의 업무에 종사하는 통상근로자의 주 소정근로시간과 비교한다.','https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1034332949'],
'TAX':['국세청 근로소득 구분 사례','고용관계와 독립 용역의 계속성·일시성을 대조한다. 횟수나 단기 시트만으로 단정하지 않는다.','https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=8165&mi=6582'],
'DAILY':['소득세법 시행령 제20조','보수 산정 방식과 직종·계속고용 요건을 함께 확인한다.','https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033244369'],
'INS':['고용보험법 제2조','고용보험의 1개월 미만 기준을 소득세로 복사하지 않는다.','https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1033119403'],
'DISPATCH':['파견법 제2조','외부 강사의 계약 명칭 외에 고용관계와 지휘·명령 관계를 확인한다.','https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1028003061'],
'WORK':['근로기준법 제56조','연장·야간·휴일근로 판정의 근거다. 구간별 적용 조건과 산정 규칙을 분리한다.','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1012828203'],
'COMP':['근로기준법 제57조','임금을 휴가로 갈음할 때 근로자대표와의 서면합의 여부를 확인한다.','https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1026662473'],
'CONSENT':['개인정보 보호법 제22조','동의 사항을 구분해 확인할 수 있도록 설계한다.','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029335519'],
'PRIV':['개인정보 보호법 제23조','민감정보의 경우 별도 동의 또는 법령상 근거와 보호 조치를 점검한다.','https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1029331097'],
'RND':['국가연구개발혁신법 시행령 제19조','기관부담 여부는 협약을 확인한다. 부담률을 공통 코드에 넣지 않는다.','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033045109'],
'SV':['사회적기업 육성법 시행령 제2조','청년·경력단절 등 명칭만으로 인정하지 않는다. 인정 조건은 적용 시점의 조문과 대조한다.','https://www.law.go.kr/LSW/lsInfoP.do?efYd=20261210&lsiSeq=292547'],
'DISABILITY':['장애인고용촉진 및 직업재활법 시행령 제4조','해당 제도의 중증 판정 기준을 사용한다.','https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=118567'],
'SCHOOL':['한국교육학술정보원 시간표강의실정보','시도교육청 코드와 표준학교코드를 함께 쓰는 공공 데이터 사례다.','https://www.data.go.kr/data/15106634/openapi.do'],
'AREA':['행정안전부 행정표준코드 법정동코드','지역 코드와 주소명 연계용이다. 영업 권역은 FNJ 자체 기준이다.','https://www.data.go.kr/data/15077871/openapi.do'],
'PG':['토스페이먼츠 가상계좌 연동 사례','계좌 발급과 실제 입금 완료를 구분한다. 제안한 전체 수납 상태는 FNJ용 설계다.','https://docs.tosspayments.com/guides/v2/payment-window/integration-virtual-account']
}
groups['C10']['web'].insert(1,'TIME')
webrefs.update({
    'LOSS':['남녀고용평등법 제18조의4','배우자 유산·사산휴가의 별도 유형을 둔다.','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1034869303'],
    'SHORT':['남녀고용평등법 시행규칙 제15조','단기 육아휴직은 적용 사유와 증빙을 확인한 다음 휴직으로 관리한다.','https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=201379'],
    'UID':['개인정보 보호법 제24조','고유식별정보의 처리 근거를 민감정보와 구분한다.','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029452311']})
for k,w in [('C12','LOSS'),('P11','SHORT'),('C15','UID')]:groups[k]['web'].append(w)
draft=(out/'07_마스터코드_옵션값.md').read_text(encoding='utf-8-sig')
sections={m[1]:m[2] for m in re.findall(r'(^### ([MC]\d{2}) [^\n]+\n)(.*?)(?=^###? |\Z)',draft,re.S|re.M)}
assert len(sections)==26
field('M01','company_state','법인 상태','ACTIVE~운영|SUSPENDED~휴업|CLOSED~폐업','07 초안')
field('M02','site_state','사업장 상태','PREPARING~준비|ACTIVE~운영|ENDED~종료','07 초안')
field('M03','assignment','배치 구분','MAIN~주 소속|CONCURRENT~겸직','07 초안',note='같은 법인·기간의 주 소속은 하나다. P12는 발령을 보고 계산한다.')
field('M03','head','부서장 여부','Y~예|N~아니오','07 초안')
field('M04','person_state','인물 상태','ACTIVE~활성|INACTIVE~비활성','07 초안',note='TEMP는 인물 자체의 유형으로 고정하지 않는다. 고용·배치 기간과 근태 대상에서 관리한다.')
field('M05','project_state','사업 상태','ACTIVE~진행|CLOSED~종료|MERGED~병합~대표 사업 번호 필수','07 초안',note='수행건 단계 C03과 단위가 다르다. 사업 종료 전 진행 중인 수행건을 검사한다.')
field('M05','execution_kind','수행 종류','CONTRACT~계약|PROPOSAL~제안|AGREEMENT~협약|INTERNAL~자체','07 초안')
field('M06','institution_state','기관 상태','ACTIVE~사용|INACTIVE~사용 안 함|MERGED~병합~대표 기관 ID 필수','07 초안')
field('M07','unit','기본 수량 단위','EA~개|SET~세트|BOX~박스|LOT~식','07 초안',note='포장 단위 환산은 품목별로 별도 등록한다.')
field('C13','step','결재선 단계 종류','CHECK~확인|REVIEW~검토|APPROVE~승인|AGREE~합의|CC~참조','07 초안','단계별 한 값','결재선에서 수행할 일이다. 문서 전체 상태와 분리한다.')
for g in groups.values():
    for f in g['fields']:
        for v in f['values']:
            if g['id'] in sections and re.search(r'(?<![A-Z_])'+re.escape(v['code'])+r'(?![A-Z_])',sections[g['id']]):
                if v['origin']==N: v['origin']='07 초안'

# 내부표에만 있는 개념을 추가한다. 기존 단어와 뜻이 같은 표기는 별칭으로 연결한다.
def additional(g, key, code, label, example, origin='Campus', use='검토'):
    f=next(f for f in groups[g]['fields'] if f['key']==key)
    f['values'].append(dict(code=code,label=label,case=example,origin=origin,use=use))

additional('C09','teaching_role','FIELD','현장','Campus 모집 자리. 서포터즈와 역할·단가가 같은지 확인 후 사용',use='보류')
additional('C14','doc_type','OT_REPORT','연장근로 보고서','야근 사전신청과 별개로 실제 근무를 보고하는 문서')
groups['C14']['fields'][0]['note']='기준표 문서 50종과 인사·근태·출장 5종을 구분한다. 통합 동의서도 동의 내역은 C21 목적별로 분리한다.'
for k,o in [('OT_REQ','Campus'),('TRAVEL','Campus')]:
    next(v for v in groups['C14']['fields'][0]['values'] if v['code']==k)['origin']=o
field('C12','clock_event','출퇴근 기록 유형','IN~출근~근무 시작 시각 기록|OUT~퇴근~근무 종료 시각 기록','Campus','기록별 한 값','하루 근무 사유와 별도로 시각별 사건을 보관한다.')
ledger('M12','issuer_id','카드사 참조 예시','HANA~하나카드~청구·승인내역에서 확인한 1곳','Campus','카드사 10곳 중 자료에서 실명이 확인된 예시다. 운영 원장의 카드사 ID를 참조한다.')
for k in ['C12','C09','C14']:
    groups[k]['refs'].append({'C12':'HR-04-01','C09':'ED-04-01','C14':'HR-04-03'}[k])
g=group('P22','수업 실행 상태','ED-06-01 ED-03-01','실행 수업 1건','프로그램의 개설 가능 상태와 실제 수업 진행을 구분한다.','교안 플랫폼의 수업 실행 51건은 준비 9건, 진행 9건, 종료 33건이다.','Campus 4_데이터 31행')
field(g,'state','수업 실행 상태','READY~준비~수업을 열기 전|LIVE~진행~학습 활동 중|ENDED~종료~수업 실행 완료','Campus')
g=group('P23','강사 제출서류 검수','TP-03-01 ED-04-02','서류 제출 판 1건','보완 후 다시 제출하면 이전 검수 결과를 보존한다.','서류가 부족하면 보완을 요청하고 새로 받은 서류를 다시 검수한다.','Campus 6_데이터 흐름 30행')
field(g,'result','검수 결과','ACCEPT~수락~서류 충족|REJECT~반려~해당 판 반려|SUPPLEMENT~보완~추가 자료 요청','Campus')
g=group('P24','수업 배정 상태','ED-04-02 TP-04-01','수업·강사·자리별 배정 1건','배정 이력과 강사 자체의 활동 상태를 분리한다.','신청을 취소해도 강사 명부의 활동 상태는 바꾸지 않는다.','Campus 4_데이터 36행')
field(g,'state','배정 상태','APPLIED~신청~모집 자리 지원|CONFIRMED~확정~배정 확정|CANCELED~취소~취소 이력 유지','Campus')
g=group('H10','근태 검증 등급','HR-04-06','마감 점검 항목 1개','오류와 경고를 구분한다.','오류가 남으면 마감을 막고 경고는 검토용으로 보여 준다.','화폐박물관 개발요구사항명세서와 SQL validation_issue.severity','014',1)
field(g,'severity','검증 등급','ERROR~오류~마감 차단|WARN~경고~표시만',A)
field('X04','role','Campus 전사 역할','sysadmin~시스템관리자|site_super~사업장관리자|exec~임원|hr_admin~인사','Campus','권한 설정','기존 영문 키의 대소문자를 보존한다. 권한 범위와 역할을 별도 지정한다.')
# 원문은 출처 대조용으로만 보존하며 신규 선택 목록으로 노출하지 않는다.
dest={x['묶음']:x['마스터 번호'] or x['옮긴 곳'][:3] for x in src}
dest.update({p['묶음']:f'P{i:02}' for i,p in enumerate(parts,1)})
dest.update({g['name']:g['id'] for g in groups.values() if g['kind']=='계산·설정'})
extra={'고용 형태':'M02','휴가 종류':'P11','근무 코드(사업장)':'H01 P17','고객 유형':'M04','재직 상태':'H05','매출 계정 ↔ 사업군':'C02 C23','기관 유형':'M04','근태 코드':'H01 P11 P17','교구 구분':'M07','역할·권한 범위':'M01 M02 M03 M05'}
crosswalk=[]
for i,r in enumerate(src,1):
    k=r['묶음']
    ids=[dest[k]]+extra.get(k,'').split()
    assert all(g in groups for g in ids),(k,ids)
    crosswalk.append(dict(row=i+1,baseRow=i+4 if i<=len(base) else None,name=k,raw=r['값'],category=r['마스터 구분'],status=r['현재 상태'],targets=ids))

module=[]
hr_targets={m['group']:f'H{i:02}' for i,m in enumerate(new_hr,1)}
for m in att['master']:
    k=m['group']
    ids=[hr_targets.get(k) or dest[k]]
    ids+= {'근무코드':['P17','H01'],'신청·승인 상태':['H09'],'재직 상태':['H05']}.get(m['label'],[])
    module.append(dict(name=m['label'],field=m['field'],status=m['status'],raw=m['values'],targets=ids))
assert len(module)==23 and all(t in groups for m in module for t in m['targets'])
# 원본에 같은 표기가 있어도 맥락이 다르면 별도 키로 판정한다.
rules=[
('근태 재직 상태','LEFT','C11.employment_status.RETIRED','통합','근태 모듈 출력 시에만 LEFT로 변환한다.'),
('07 계약 기간','DAILY','C10.daily_system C10.daily_result','수동 검토','고용보험과 소득세의 판단을 나눈다. 기간은 계약서에서 확인한다.'),
('07 사업장 유형','AFFILIATE','M01.company_id M02.site_type','분리','소속 법인과 실제 사업장 유형을 각각 확인한다.'),
('07 사람 유형','TEMP','C10.term P18.value','수동 검토','단기라는 명칭으로 소득을 추정하지 않는다.'),
('07 기관 유형','PERSON','M04.person_role','수동 검토','인물로 연결하고 거래처 역할은 사실관계 확인 후 등록한다.'),
('07 기관 유형','EDU_OFFICE','C04.institution_type','분리','목록에서 교육청과 교육지원청을 나눠 대응한다.'),
('07 근태','SICK_PAID','C12.attendance.SICK C12.paid_type.PAID','분리','유급 적용 근거가 있는 병가만 해당한다.'),
('07 근태','HOLIDAY','H01.holiday.Y','분리','개인의 휴일근로 해당 여부는 별도 검토한다.'),
('07 민감도','PII_SPECIAL','C15.protection.UNIQUE_ID C15.protection.SENSITIVE','수동 검토','원문에 포함된 정보 유형별로 적용한다.'),
('07 품목 구분','OWN_HW / BUY_KIT / SUPPLY','C16.item_type C16.supply_origin','분리','자사·구매는 조달 방식, 소모품과 부품은 별도 품목 유형으로 관리한다.'),
('employee.employment_type','REGULAR / SHORT','C10.income','수동 검토','급여 시트 구분으로만 보존한다. 근로·사업·기타소득 자동 변환 금지.'),
('고용 형태','정규 / 시간제 / 일용','C10.term C10.time_class C10.daily_result','수동 검토','계약서·소정시간·제도별 요건을 재확인한다.'),
('고용 형태','현장 상주','M02.site_id','수동 검토','배치된 실제 사업장을 확인한다.'),
('재직 상태','전적','H05.change_type.TRANSFER','분리','이전·신규 법인 발령과 적용일을 기록한다.'),
('근태','W1 / W2 / W3 / W4','C12.attendance.WORK P17.value','분리','화폐박물관의 원래 W코드를 근무조로 유지한다.'),
('근태','HALF','C12.leave_unit.HALF','분리','연차 원장 차감이 확인되면 ANNUAL을 함께 적용한다.'),
('근태','SICK_UNPAID','C12.attendance.SICK C12.paid_type.UNPAID','분리','병가 전부에 무급을 적용하지 않는다.'),
('근태','CLOSED','H01.opening.CLOSED','분리','사업장 달력만 반영한다. 개인 출근·휴무 여부는 실적을 본다.'),
('근태','HWAHYU / 기념일','C12.attendance.HWAHYU C12.attendance.ANNIV','보류','결정 014 전까지 신규 선택을 막는다.'),
('근태','ANNUAL / COMP / OFFICIAL / ABSENT / OFF','C12.attendance','동일 키','표기를 보존한다. 유급·차감 규정은 별도 판정한다.'),
('근태','육아휴직 / 가족돌봄휴직','P11.value C11.employment_status.LEAVE','분리','휴직 발령 기간으로 관리한다. 가족돌봄휴가와 구분한다.'),
('결재','REQUESTED / SUBMITTED','C13.approval.SUBMITTED','통합','신청·상신은 원문에 관계없이 하나로 조회한다.'),
('결재','ERP returned / rejected / canceled','C13.approval.RETURNED C13.approval.REJECTED C13.approval.WITHDRAWN','동일','12-17 결정: ERP 현재 시스템 구분을 그대로 쓴다. 보완 요청은 같은 문서 재상신, 반려는 종결.'),
('결재','ERP hr_confirmed','H09.execution_state.CONFIRMED','분리','결재 상태에서 빼고 연장근로 사후 확인으로 옮긴다(12-17 결정).'),
('연장근로','DONE / CONFIRMED','H09.execution_state','분리','C13.approval.APPROVED를 유지하고 실행 이력에 반영한다.'),
('site_calendar.day_type','HOLIDAY_OPEN / HOLIDAY_CLOSED','H01.holiday.Y H01.opening','분리','공휴일과 운영 여부를 각각 읽는다.'),
('overtime_request.ot_type','OVERTIME + NIGHT','H03.ot_type','분리','구간 ID 하나에 두 조건 행을 연결하고 원천 시간을 중복 합산하지 않는다.'),
('수행건 상태','준비 / 진행 / 정산 완료','C03.phase','수동 검토','마지막 증빙 기준으로 대조한다. 정산 완료만으로 전체 사업을 종료하지 않는다.'),
('고객 유형','개인','M04.person_role','수동 검토','기관 명부에서는 제외하고 인물 ID를 연결한다. 역할은 근거가 있을 때 추가한다.'),
('기관 유형','전담기관 / 원청 / 컨소시엄','C04.project_role','분리','담당 사업 관계로 옮긴 후 주 유형을 확인한다.'),
('사업 구분','공통','C02.family_code','보류','B6-2와 B7-1은 관리용으로 유지한다. C01의 네 번째 값으로 만들지 않는다.'),
('근무지 유형','TTC / 교구센터 / 교구 센터','M02.site_id.TTC','통합','사업장 검색 별칭이다. 제공 경로 C18이나 재고 위치 M11과 구분한다.'),
('장비 상태','수리 중 / 수리','C17.asset_state.REPAIR','통합','기존 대여 이력은 유지한다.'),
('정보 등급','개인정보','C15.protection.PII','분리','열람 등급을 독립적으로 지정한다.'),
]
cases=[
('화폐박물관 11월 근태','근태 인수 시험','현장 확정 전 연차 9건과 단기 대체 9건을 짝지어 대조한다. 단기 A의 근무 10일은 주말보조 9일과 연차 대체 1일이다.','M04 C12 P17 H02 H07','연차자 ANNUAL과 대체자 WORK를 서로 다른 인물 행으로 보관한다. LEAVE_COVER가 같은 원 편성을 두 번 대체하면 오류다.'),
('학교 연수의 계약별 구분','B1-2 계약별 적용 기준','교원 연수의 내용이 같아도 공공 협약과 개별 학교 발주는 정산 단위가 다르다.','M05 M06 M09 M10 C01 C02','과정 ID와 B1-2를 재사용한다. 협약은 NAT, 학교 독립 계약은 GEN로 각각 하나만 지정한다.'),
('오디놀 판매와 대여','B4-1 및 PD-06-01','같은 키오스크를 판매하거나 기간을 정해 대여한다.','M07 M08 C16 C17 C23','SALE이면 제품매출, RENT이면 교구대여비수입을 검토한다. 임대 개체만 RENTED로 추적한다.'),
('복지관 태블릿 무상 대여','B6-1 사회서비스','자료에는 2025년 협약 기관 46곳과 태블릿 무료 대여 사례가 함께 제시된다.','M06 M07 M11 C17 C23','기관·자산 번호에 LOAN과 반납예정일을 연결한다. 대여 중 수량은 늘지만 외부 유상매출로 잡지 않는다.'),
('수업 교구 출고 누락','사업 운영 흐름 8단계','12월 수업 중 교구 일정이 없는 9곳이 기록돼 있다.','M05 M07 M11 C18 C23','수업 확정과 동시에 INTERNAL 출고·회수 일정을 만든다. 실제 TTC 출고 시 제공 이력만 추가하고 출고를 다시 만들지 않는다.'),
('강사료 분류','사업 운영 흐름 14단계 및 국세청 사례','강사료를 지급할 때 근로관계와 독립 용역의 계속성을 확인해야 한다.','M04 C09 C10 C13','MAIN은 배정 역할이다. 근로계약, 독립 반복 강의, 독립 일시 특강은 각각 EARNED, BUSINESS, OTHER 후보로 검토한다.'),
('교육 활동사진 외부 게시','사업 운영 흐름 13단계와 CH-02-02','출강확인서와 사진을 수업 증빙으로 보관한 뒤 홍보에 쓰려는 경우다.','C14 C15 C21 P08','초상 이용 범위가 확인되지 않은 사진은 게시를 보류한다. 교육 운영 동의로 홍보 동의를 대신하지 않는다.'),
('정부 R&D 정산','B5-1 및 PJ-03-04, PJ-06-05','기관 현물과 정부지원 현금이 섞인 과제에서 일부 증빙 보완을 요청받는 경우다.','M05 M08 C13 C19 C22','OWN과 IN_KIND를 한 배분 행에 기록한다. 결재는 APPROVED를 유지하고 증빙 판정만 SUPPLEMENT로 변경한다.'),
('온라인 수강료 입금','ED-12 및 토스페이먼츠 사례','가상계좌를 발급하고 아직 입금하지 않은 경우다.','M05 M10 C20','발급 직후 WAIT, 입금 완료 확인 후 PAID로 변경한다. 같은 거래 통지를 재수신해도 수납은 한 건이다.'),
]
def normalize(x):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',x).casefold())
keys=set()
fields=set()
for g in groups.values():
    assert g['example'] and g['rule'] and g['evidence'] and (g['fields'] or g['id']=='X02')
    assert set(g['pending'])<=decisions.keys() and set(g['web'])<=webrefs.keys()
    for f in g['fields']:
        fk=g['id']+'.'+f['key']
        assert fk not in fields
        fields.add(fk)
        labels=set()
        for v in f['values']:
            pk=fk+'.'+v['code']
            name=normalize(v['label'])
            pattern='[a-z_]+' if fk=='X04.role' else '[A-Z0-9_-]+'
            assert re.fullmatch(pattern,v['code']) and pk not in keys and name and name not in labels,pk
            assert v['origin'] and v['use'] in ('검토','보류','집계 전용')
            labels.add(name)
            keys.add(pk)
for r in rules: assert set(r[2].split())<=fields|keys,r
for r in cases: assert set(r[3].split())<=groups.keys()
old={r['마스터 번호'] for r in src if r['마스터 번호']}
main={g for g in groups if g[0] in 'MC'}
assert len(old)==26 and old<=main and len(main-old)==9
assert {t for c in crosswalk for t in c['targets']} >= old
assert len([x for x in crosswalk if x['baseRow']])==33
for m in new_hr:
    for token in re.findall(r'(?:^| · )([A-Z_]+) ',m['values']):
        assert any(k.startswith(hr_targets[m['group']]+'.') and k.endswith('.'+token) for k in keys) or token in ('HOLIDAY_OPEN','HOLIDAY_CLOSED'),token
assert len(parents)==7 and len([k for k in keys if k.startswith('C02.')])==27
details={c:{'name':features[c]['세분류'],'state':features[c]['현재 상태'],'erp':features[c]['현재 ERP']} for c in sorted({c for g in groups.values() for c in g['refs']})}
print('분류표 대조',len(base),'기존 표',len(crosswalk),'근태 연결',len(module),'전사',len(old),'+',len(main-old),'전체 필드',len(fields),'전체 값',len(keys))
print('전사 구분',Counter(groups[k]['origin'] for k in main),'전사 값',sum(k[0] in 'MC' for k in keys))
data=dict(version='v7.1',reviewDate='2026-12-14',status='설계 검토안',groups=list(groups.values()),parents=parents,
    features=details,crosswalk=crosswalk,attendance=module,rules=rules,cases=cases,sources=webrefs,decisions=decisions)

# 07 문서의 상태 표현은 원문 근거 표시와 분리한다. 라이브 시스템 등록을 추정하지 않는다.
for line in draft.split('## 1. 한눈에')[1].split('## 2. 기준 원장')[0].splitlines():
    if re.match(r'^\| [MC]\d\d \|',line):
        gid,_,_,label,_,present,change,_ = (s.strip() for s in line.strip('|').split('|'))
        groups[gid]['prior']={'label':label,'existing':present,'change':change}
assert {g['id'] for g in groups.values() if 'prior' in g}==old
# 07의 분야별 원코드와 분리·보류 원칙
for id_,note in {
'M04':'Campus 4_데이터 2~3행에서 통합 인물과 기존 사용자 번호가 병존한다. 원시스템과 기존 번호 쌍을 보존한다.',
'C05':'07 초안의 시도별 권역은 대응 제안이다. 대전·세종의 실제 Campus 권역 정의를 확인한다.',
'C06':'농어민·소상공인은 07 초안처럼 특성 행으로 연결한다. 실인원은 ID로 집계한다.',
'C09':'전문강사와 교원은 자격, 나머지는 배정 역할로 구분한다.',
'C11':'근태 모듈의 기존 LEFT는 원본 그대로 보존하고 전사 값 RETIRED와 연결한다.',
'C12':'출장과 배우자 유산·사산휴가는 07을 반영했다. 단기 육아휴직은 P11에서 관리한다.',
'C15':'07의 PII_SPECIAL은 고유식별정보와 민감정보의 보호 유형으로 나눴다.',
'C18':'07에서 기준으로 표시했으나 v7.1 기준코드 33행에는 없다. SY-08-01과 기존 설계에 있는 값으로 판정했다.'
}.items(): groups[id_]['compare']=note
for k in ['C10','C12','P11','H04','P15','P16','C18']:
    groups[k]['policy']='법령·사규·적용 범위를 확인한 뒤 활성화한다. 미결 항목은 자동 계산에 사용하지 않는다.'
groups['C18']['policy']='결정 020 전까지는 SY-08 범위에서만 검토한다.'
groups['C10']['policy']='강사 소득 판정 절차의 별도 결정 기록이 필요하다. 결정 015는 파견의 법적 성격만 다룬다.'
data['governance']=[
    ['원장 관리','대표 원장 ID를 참조한다. 기존 번호는 원시스템과 함께 별칭으로 보존한다. 이름만 같은 사람이나 기관은 자동 병합하지 않는다.'],
    ['단일 값','묶음·필드·값 코드 조합이 유일해야 한다. 같은 대상·필드·시점에는 한 값만 둔다. 복수 역할과 겹치는 근로 조건은 관계 행으로 저장하고 같은 관계의 중복을 막는다.'],
    ['입력과 계산','원장 예시는 조회 후보이고, 자동 산출·집계 전용 값은 직접 선택하지 않는다. 미확인·해당 없음·실제 0을 구분한다.'],
    ['변경 이력','주관 기능에서만 승인·수정한다. 사용 시작·종료일과 변경자·사유를 남기고 이전 키는 재사용하지 않는다. 병합된 원장 ID에는 대표 ID를 남긴다.'],
    ['운영 반영','근태 초안·07 초안은 확인 근거다. 실운영 DB와 회사 승인은 별도 확인이 필요하다. 보류 값은 신규 입력을 막고 기존 기록만 조회한다.'],
    ['도입 순서','1차는 사람·사업·정산의 공통 키와 근태 대조, 2차는 교육·자산·수납·사업비 연계, 3차는 적용 범위가 미결인 제공 채널이다. 이번 검토에서 제안한 순서다.']
]
data['internal']=['분류체계 v7.1의 기준코드 33행, 사업군 27행, 세분류 648개, 사업 운영 흐름','master_code.csv 75행과 06 전사 마스터코드, 07 마스터코드 옵션값 초안','Campus 시스템분석 근거자료의 4_데이터와 9_문제점·제안','근태규정 요약 v1.0, 화폐박물관 attendance.json 및 SQL 초안','결정 기록 001~023. 일부 항목은 추가 확인이 필요하며 새 결정을 확정하지 않았다.']
# 전사 값마다 선택 조건이나 사례를 제공한다. 신규 사례가 비면 생성을 중단한다.
illustrations = {
'M01.company_state':'계속 사업하는 법인|휴업 기간 거래 제한 검토|폐업 이후 과거 장부 열람',
'M02.site_id':'본사 평일 근무 기준|Software Lab|교구 출고·회수|키오스크 생산|화폐박물관 근태 시범|전시해설·체험 운영|과학관 상주 위탁 운영',
'M02.site_type':'본사 인력 배치|연구 전담 인력|교구 물류 거점|제품 생산 거점',
'M02.site_state':'신규 위탁 시설 인수 준비|근무표 편성 중|계약 종료 후 인계 완료',
'M03.role':'전시실 해설|관람객 동선 안내|현장 안전 담당|주말 보강 인력|전시 지원',
'M03.assignment':'해당 기간의 기본 소속|다른 부서 추가 발령',
'M03.head':'조직 책임자로 발령|팀원이 업무만 지원',
'M04.person_role':'인사번호 연결|출강·정산 이력 연결|교육 참여 이력 연결',
'M04.person_state':'유효한 인물 관계|과거 이력만 보존',
'M05.relation':'지난 연도 계약 참조|다음 기수 사업으로 연결|기존 사업에서 별도 제작 계약 분리',
'M05.project_state':'진행 중인 수행건 존재|잔여 수행건·정산 확인 후 종료',
'M05.execution_kind':'낙찰 후 용역 계약|응찰 제안 단계|정부 R&D 협약|자체 플랫폼 운영',
'M06.institution_state':'신규 계약에 연결 가능|과거 계약만 조회',
'M07.item_id':'자사 코딩 교구|코딩세트 품목|자사 로봇 교구|외부 구매 보드|외부 구매 교구',
'M07.unit':'태블릿 한 대|코딩 키트 한 세트|포장 소모품|일괄 납품 내역',
'M09.contract_status':'서명 전 조건 조율|계약서 서명 완료|계약 기간 종료|당초 종료일 전 해지',
'M10.program_state':'교안 작성 중|검수 완료 후 모집 가능|교재 변경으로 일시 중지|신규 개설 없이 이력만 유지',
'C03.phase':'입찰 공고 등록|제안서·견적 준비|우선협상 조건 조율|계약 체결|착수계 제출|현장 인력·교육 투입|정산이 주된 남은 업무|최종 보고·준공 확인',
'C04.institution_type':'중앙부처 발주|시·도 본청|시·군·구 발주|지방자치단체 출연 근거 확인|단위학교 독립 발주|대학 산학과정 발주|기업 임직원 교육 발주',
'C04.project_role':'계약상 발주 당사자|과제 운영 전담|성과 점검·평가|하도급 계약의 발주 기업|공동 수행 협약 참가|방문 수업 수요 학교',
'C04.cluster':'테크노파크 여부를 주 유형과 별도 표시',
'C06.audience':'초등 2학년 방과후|초등 5학년 AI 수업|중학교 진로체험|고교 프로젝트 수업|유치원 체험|교원 역량 연수|관리자 대상 컨설팅|학부모 공개 연수|강사 양성 과정|고령층 디지털 교육|기업 사내 교육|재직자 직무교육',
'C06.support':'특수학급 대상 수업|다문화 학습자료|단계별 반복 학습|음성 안내 자료|자막 자료|쉬운 읽기 자료|접근 가능한 실습 설계|농어촌 디지털 교육|전통시장 상인 교육',
'C07.delivery':'원격 수업만 편성|방문 수업만 편성|사전 이러닝과 현장 실습 병행',
'C09.teaching_role':'수업 책임 강사|실습 수업 보조|현장 진행 지원|디지털 기기 이용 안내',
'C09.qualification':'전문강사 풀의 자격|교원 신분 확인',
'C10.time_class':'동종 통상근로자의 주 소정시간 기준',
'C10.relation':'법인과 근로계약 체결',
'C10.daily_system':'근로소득 지급명세 기준 검토|고용보험 신고 기준 검토',
'C10.daily_result':'해당 제도 요건 충족|해당 제도 요건 미충족|증빙 또는 판단 근거 미비',
'C11.employment_status':'입사 예정일 전',
'C12.attendance':'승인된 연차 사용|경조사 규정 적용|공적 의무 이행|사업장 외 업무 출장|배우자의 유산·사산|배우자 출산|본인의 유산·사산|난임치료 일정|출산전후휴가',
'C12.leave_unit':'하루 전부 사용',
'C12.paid_type':'유급 적용 근거 확인|지급 구분 적용 대상 밖',
'C13.approval':'기안자가 내용 수정 중',
'C13.step':'첨부 누락 확인|담당 부서 내용 검토|결재권자 의사 결정|관련 부서 동의 단계|열람 대상, 승인권 없음',
'C15.access_class':'배포 승인된 공개 안내|사내 업무 안내|제한된 정산 자료',
'C15.protection':'참여자 연락처가 포함된 명단',
'C16.item_type':'조립형 코딩 세트|수업용 대여 노트북|오디놀|실습용 일회성 재료|수리용 교체 부품',
'C16.supply_origin':'펀조이보드|외부 구입 태블릿',
'C16.device_type':'코딩 실습용 노트북|복지관 대여 태블릿|교육용 로봇 장비|비행 체험용 기체|몰입형 체험 기기|모형 출력 실습|현장 무선 공유기|태블릿 충전함|현장 화면 장비',
'C17.asset_state':'창고 보관·사용 가능|외부 인수 확인|반납 후 검사 전|수리 맡긴 장비|반납 누락 후 분실 확인',
'C19.contribution':'계좌에서 실제로 집행|협약에서 인정한 장비 사용분',
'C21.purpose':'출결·과정 운영에 필요한 처리|활동사진 홈페이지 게재|모집 홍보 메시지 수신|발주처로 명단 제공 검토|생성형 AI 활용 프로그램|지원이 필요한 경우의 별도 처리',
'C21.consent':'유효한 증빙을 찾지 못함|목적과 기간이 일치하는 동의서|동의 요청 시 명시적으로 거부|기존 동의를 나중에 취소',
'C22.settlement_result':'제출 후 심사 전|집행 내역과 증빙 대조|신청액 전부 인정'}
for g in groups.values():
    if g['id'] not in main: continue
    for f in g['fields']:
        fk=g['id']+'.'+f['key']
        empty=[v for v in f['values'] if not v['case']]
        if empty:
            for v,example in zip(empty,illustrations[fk].split('|'),strict=True):
                v['case']=example
        assert all(v['case'] for v in f['values'])
reasons={
'M09':'변경계약을 새 매출로 합산하지 않도록 영업과 재무가 계약 ID를 공유한다.',
'M10':'다른 사업에서 재사용한 과정을 같은 프로그램으로 집계한다.',
'M11':'수업·매장·창고에서 같은 물량을 재고로 중복 집계하지 않도록 한다.',
'M12':'기존 수단 40개를 중복 등록하지 않고 경비·사업·결재에 연결한다.',
'C19':'연구비와 사업비의 자부담을 현금 및 현물로 구분해 대조한다.',
'C20':'교육·매장·구독의 입금과 환불을 재무 내역에 맞춘다.',
'C21':'동의 철회를 교육·발신·콘텐츠 공개에 함께 반영한다.',
'C22':'이미 결재된 지출이라도 정산에서 불인정된 금액을 따로 추적한다.',
'C23':'판매·대여·내부 출고를 구별해 재고와 매출의 불일치를 막는다.'}
assert set(reasons)==main-old
for gid,rationale in reasons.items(): groups[gid]['rationale']=rationale
checked=attach_internal_values(root,data,base,families,features,att,sections)
add_use_examples(checked)
print('내부 대조',Counter(v['internal']['kind'] for v in checked.values()))
for gid, reason in {
    'M09':'장기계속 차수 계약은 SD-06-05에서 확인했다. Campus의 계약·제안은 수행건 종류라서 서명 계약의 상태로 변환하지 않는다.',
    'M10':'Campus의 준비·진행·종료 51건은 실행 수업의 상태로 P22에 배치했다. 프로그램의 개설 상태는 별도 제안이다.',
    'M11':'TTC는 사업장, 뮤지엄 숍은 매장이다. 원본과 대조할 때는 사업장과 그 안의 구체적인 재고 위치를 따로 확인한다.',
    'M12':'Campus의 법인카드·개인지출을 사용한다. 카드사 이름은 확인된 하나카드만 예시로 싣고 40개 지출수단의 개별 번호는 운영 원장을 참조한다.',
    'C19':'PJ-03-04에 있는 지원금·자부담은 재원으로, 현금·현물은 부담 형태로 나눈다.',
    'C20':'매장 월 결산서의 판매액·환불액·입금액은 금액 항목이다. 결제 상태 원문이 확인되지 않아 상태값은 검토 대상으로 둔다.',
    'C21':'수신 동의·거부, 초상권, 생성형 AI 활용 동의서의 용도가 다르므로 목적별로 나눴다.',
    'C22':'PJ-06-05의 보완·불인정과 최종 인정액을 검토했다. 전액·부분 판정은 실제 정산 문서와 추가 대조한다.',
    'C23':'오디놀 판매·렌탈, 태블릿 무료 대여, 자체 현장 투입을 각각 별도 목적으로 구분했다.',
}.items():
    groups[gid]['compare']=reason
data['internal'].append('화폐박물관 필수데이터정의서와 개발요구사항명세서 v1.0의 근무조·직급·근무코드·검증 등급')
data['governance'].insert(0,['옵션 추가 전 내부 대조','Campus·사업장 명세와 기존 분류표의 원문을 먼저 확인한다. 같은 뜻은 대표 키에 별칭으로 연결하고 새 값은 근거와 주관 부서를 적어 검토한다.'])
for g in groups.values():
    for f in g['fields']:
        for v in f['values']:
            info=v['internal']
            if info['kind']=='신규 검토':
                info['raw']='동일 옵션 미확인'
                info['note']=g['compare'] if g['id'] in reasons else '주관 부서에서 내부 원장의 동일 옵션과 중복 여부를 확인한다.'
if not data['campusChecked']:
    data['internal'].append('Campus 분석 자료를 열 수 없어 이전 대조 기록을 사용했다.')
with (out/'FNJ_ERP_내부값_대조.csv').open('w',encoding='utf-8-sig',newline='') as handle:
    writer=csv.writer(handle)
    writer.writerow(['마스터 번호','묶음','유형','필드','FNJ 내부 표기','대조 근거','자료 위치','표준값','표준 키','입력 방식','검토 상태','적용 조건','내부 대조 메모','주관 기능'])
    for g in groups.values():
        for f in g['fields']:
            for v in f['values']:
                t=v['internal']
                writer.writerow([g['id'],g['name'],g['kind'],f['title'],t['raw'],t['kind'],t['ref'],v['label'],
                                 '.'.join([g['id'],f['key'],v['code']]),f['mode'],v['use'],v['case'],t['note'],g['owner']])
html=(root/'scripts/master_review.template.html').read_text(encoding='utf-8')
assert html.count('@@DATA@@')==1
payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
(out/'FNJ_ERP_마스터코드_검토.html').write_text(html.replace('@@DATA@@',payload),encoding='utf-8')

# Git에서도 추가/변경 값을 바로 비교할 수 있는 전사 검토표
records=sorted((g for g in groups.values() if g['id'] in main),key=lambda g:(g['id'][0]!='M',int(g['id'][1:])))
def markdown_cell(v):
    return str(v).replace('|',r'\|').replace('\n',' ')
def mdtable(columns, rows):
    return ['| '+' | '.join(columns)+' |','|'+'---|'*len(columns)]+[
        '| '+' | '.join(markdown_cell(t) for t in row)+' |' for row in rows]+['']
counts=Counter((k.split('.')[0] in main, v['internal']['kind']) for k,v in checked.items())
origins=[
    ('Campus 분석','Campus 자료의 실제 표기나 화면·설정에 있는 명칭이다. 건수가 확인되지 않은 항목도 있다.'),
    ('근태 명세','화폐박물관의 근무표와 근태 모듈에서 대조했다. 타 사업장에는 적용 여부를 먼저 확인한다.'),
    ('ERP 운영','운영 중인 ERP(nest) 의 실제 값이다. 12-17 결정으로 마스터에 그대로 맞췄다.'),
    ('내부 기준코드','분류체계 기준코드 시트의 직접 표기 또는 복합 값을 분리한 결과다.'),
    ('내부 분류표','사업군 및 업무 기능의 명칭을 바탕으로 제안했다. 운영 원장 ID는 별도 확인한다.'),
    ('내부 설계안','사내 설계 문서나 마스터 초안에서 확인했다.'),
    ('신규 검토','같은 옵션을 확인하지 못했다. 도입 전 업무 담당자가 원장과 중복 여부를 확인한다.')]
assert set(k for _,k in counts)==set(k for k,_ in origins)
md=['# FNJ 통합 ERP 마스터코드 검토표','','분류체계 v7.1 기준 · 2026-12-14 · 사내 검토안','',
'전사 마스터는 기준 원장 12개와 공통 코드 23개, 모두 35개다. 번호순으로 하나의 기준에 모았다. 도입 순서는 검토 제안이며 회사 승인과 DB 반영 여부는 별개다.','',
'[검색·필터·CSV 및 JSON 저장 화면](FNJ_ERP_마스터코드_검토.html)에서 파트별 코드, 원본 75행 대조표, 근태 23건, 값 전환 규칙도 볼 수 있다. HTML 파일은 내려받아 브라우저에서 연다.','',
'## FNJ 내부값 대조','',
'[내부값 대조표](FNJ_ERP_내부값_대조.csv)는 전사·파트·근태의 값마다 FNJ 내부 표기, 자료 위치, 표준 키, 적용 조건을 함께 제공한다. Campus 분석과 화폐박물관 명세를 분류표 및 사내 초안과 구분했다. 기존 표기나 제안이 실제 운영 DB에 모두 등록되었다는 의미는 아니다.','',
'## 대조 결과','',
'값마다 대표 근거 하나로 집계했다. 같은 묶음 안에서도 값마다 근거가 다를 수 있다. 원장 예시와 산출값을 포함한다.','']
md+=mdtable(['대표 근거','전사','파트·근태·계산','합계','해석'],
    [(k,counts[True,k],counts[False,k],counts[True,k]+counts[False,k],meaning) for k,meaning in origins]+
    [('전체',sum(n for (flag,_),n in counts.items() if flag),sum(n for (flag,_),n in counts.items() if not flag),len(checked),'표준 키 기준')])
md+=['### 사내 표기 적용 예시','',
'- Campus의 주강·보조는 주강사·보조강사에 연결한다. 현장은 역할과 단가가 확인될 때까지 보류한다.',
'- 화폐박물관 근무표의 1·2·3·4는 해당 사업장의 W1·W2·W3·W4다. 개인의 근태 사유와 구분한다.',
'- 야근 사전신청과 야근 보고는 별도 문서다. 결재선의 확인·승인·검토는 문서 상태와 구분한다.',
'- 개인지출은 개인 선지출에 연결한다. 법인 계좌이체의 동일 옵션은 확인이 필요하다.','',
'## 우선 확인할 사항','',
'1. **사람과 사업 식별자**. Campus에 남아 있는 예전 사용자 번호는 M04의 별칭으로 연결한다. 계약 차수는 M05 수행건으로 구분하고 M09의 계약 변경 판은 매출 중복 집계에서 제외한다.',
'2. **근태와 지급**. 급여대장 구분인 REGULAR·SHORT로 C10 소득을 자동 판정하지 않는다. 근태 LEFT는 전사 RETIRED로 연결한다. 화휴·기념일, 대휴와 연차 계산은 관련 결정 전까지 자동 반영하지 않는다.',
'3. **회계와 재고**. 계정과목 80개와 지출수단 40개는 기존 원장의 실제 ID가 필요하다. 현재 자료로는 계정 명칭 8개와 수단 유형을 제시할 수 있다. 판매·렌탈·내부 출고를 C23에서 구분한다.',
'4. **운영 범위**. 결정 012의 계열 법인 범위와 결정 020의 제공 채널 공통 적용 여부는 미결이다. C18 제공 채널은 v7.1 기준코드 시트에 없으므로 결정 020과 함께 확인한다.','',
'## 전사 마스터 35개','',
'기능 상태는 분류표에서 주관 기능의 현재 상태를 읽은 값이다. 주요 값은 필드마다 모든 값을 적었다.','']
md+=mdtable(['번호','묶음','유형','주관 기능','기능 상태','도입안','단일값 적용 단위','주요 값'],[(g['id'],g['name'],g['kind'],g['owner'],features[g['owner']]['현재 상태'],str(g['stage'])+'차',g['record'],' / '.join(f['title']+': '+' · '.join(v['label'] for v in f['values']) for f in g['fields'])) for g in records])
md+=['## 현장 사례와 판단','']
md+=mdtable(['사례','확인 자료','적용 방식'],[(a,b,e) for a,b,c,d,e in cases])
md+=['## 전체 옵션과 적용 사례','',
'행별 출처는 해당 개념이나 값이 확인된 자료를 뜻한다. 명칭을 다듬거나 세분화한 경우도 있다. 영문 키는 07 초안과 근태 모듈을 우선 활용했다. 실제 저장 시 묶음·필드·값 키를 함께 사용한다. 원장 예시 키는 실번호로 쓰지 않는다. 산출 결과는 직접 입력하지 않는다.','']
for g in records:
    md+=['### '+g['id']+' '+g['name'],'',g['rule'],'','**적용 예시**  '+g['example'],'','**근거**  '+g['evidence'],'']
    if g.get('compare'):md+=[g['compare'],'']
    if g.get('policy'):md+=[g['policy'],'']
    if g['pending']:md+=['**미결**  '+' / '.join(k+' '+decisions[k]['제목'] for k in g['pending']),'']
    if g['web']:md+=['**참고**  '+' · '.join('['+webrefs[k][0]+']('+webrefs[k][2]+')' for k in g['web']),'']
    for f in g['fields']:
        md+=['**'+f['title']+'**  '+f['mode']+'  \u0060'+g['id']+'.'+f['key']+'\u0060','']
        if f['note']:md+=[f['note'],'']
        md+=mdtable(['값 키','표준값','FNJ 내부 표기','대조 근거','처리','선택 조건·예시'],[(v['code'],v['label'],v['internal']['raw'],v['internal']['kind']+' / '+v['internal']['ref'],v['use'],v['case']) for v in f['values']])
md+=['## 관리 원칙','']
for k,v in data['governance']:md+=['- **'+k+'**  '+v]
md+=['','## 대조한 내부 자료','']+['- '+s for s in data['internal']]
md+=['','검토표와 HTML, 내부값 대조 CSV는 같은 자료에서 만든다. 저장소 루트에서 \u0060python scripts/build_master_review.py\u0060를 실행하면 세 파일을 다시 만들 수 있다. 원본 분류표, 마스터 입력표와 근태 모듈은 변경하지 않는다.','']
(out/'FNJ_ERP_마스터코드_검토.md').write_text('\n'.join(md),encoding='utf-8')
