"""FNJ 내부 표기를 확인하고 표준값에 연결한다. 명칭과 운영 중인 코드를 구분한다."""
import openpyxl


def attach_internal_values(root, data, base, families, features, att, sections):
    groups = data['groups']
    index = {f"{g['id']}.{f['key']}.{v['code']}": v
             for g in groups for f in g['fields'] for v in f['values']}
    source = root / 'data' / 'FNJ_Campus_시스템분석_근거자료.xlsx'
    # 원본이 없는 환경에서는 인용 근거를 표시하되 재검증으로 표시하지 않는다.
    campus = {}
    if source.exists():
        wb = openpyxl.load_workbook(source, read_only=True, data_only=True)
        for number in (4, 6):
            sheet = next(s for s in wb if s.title.startswith(str(number)+'_'))
            campus[number] = list(sheet.values)
        wb.close()

    def put(key, category, text, ref, note=''):
        v = index[key]
        if not text or not ref or 'internal' in v:
            raise ValueError(f'{key} 내부 대조 중복 또는 원문 누락')
        v['internal'] = dict(kind=category, raw=text, ref=ref, note=note)

    def campus_row(n, fk, pairs, note='', sheet=4):
        title = '4_데이터' if sheet == 4 else '6_데이터 흐름'
        ref = f'Campus {title} {n}행'
        for item in pairs.split('|'):
            code, raw = item.split('=')
            if campus and raw not in ' '.join(str(v) for v in campus[sheet][n-1] if v):
                raise ValueError(f'{ref}에서 {raw} 표기를 다시 확인하세요.')
            put(fk+'.'+code, 'Campus 분석', raw, ref, note)

    campus_row(7,'M02.site_id','HQ=hq','본사 별칭. 실제 사업장 번호는 원장을 참조한다.')
    campus_row(7,'M03.assignment','MAIN=주|CONCURRENT=겸직','조직·배치의 주/겸직 구분')
    campus_row(2,'M04.person_role','EMP=직원|TCH=강사','통합 인물 1,620명 자료의 유형 표기')
    campus_row(2,'M04.person_state','ACTIVE=활성|INACTIVE=비활성','표본 100명의 상태 구분')
    campus_row(9,'M05.project_state','ACTIVE=진행|CLOSED=종료','사업 35개 중 진행 14개, 종료 21개')
    campus_row(11,'M05.execution_kind','CONTRACT=계약|PROPOSAL=제안','수행건 11건 중 계약 9건, 제안 2건')
    campus_row(11,'M12.instrument_type','CORP_CARD=법인카드|PERSONAL=개인지출','개인지출은 환급 대상 여부를 확인한다.',6)
    campus_row(11,'M12.issuer_id','HANA=하나카드','카드사 청구·승인내역 파일 사례',6)
    campus_row(11,'C03.phase','NOTICE=공고접수|PROPOSAL=제안작성|NEGOTIATION=기술협상|CONTRACT=계약|KICKOFF=착수|OPERATION=운영|SETTLEMENT=기성·정산|COMPLETION=결과보고·준공')
    campus_row(35,'C09.teaching_role','MAIN=주강|ASSIST=보조|FIELD=현장','모집 자리 표기. 실제 배정 건수는 미확인')
    campus_row(24,'C12.clock_event','IN=출근|OUT=퇴근','사업장별 출퇴근 기록')
    campus_row(17,'C13.step','CHECK=확인|REVIEW=검토|APPROVE=승인','지출·출장 결재선의 단계다. 문서 최종 상태와 구분한다.')
    campus_row(17,'C14.doc_type','EXPENSE=지출결의|TRAVEL=출장|WEEKLY=주간보고|OT_REQ=야근 사전신청|OT_REPORT=야근 보고','결재선 설정 5종. 증빙 파일과 기안 양식을 구분한다.')
    campus_row(28,'C16.device_type','LAPTOP=노트북|TABLET=태블릿','디지털배움터 기자재 신청·회수 항목')
    campus_row(31,'P22.state','READY=준비|LIVE=진행|ENDED=종료','교안 플랫폼의 수업 실행 기록 51건')
    campus_row(30,'P23.result','ACCEPT=수락|REJECT=반려|SUPPLEMENT=보완','강사 서류 검수 흐름. 개별 기록은 미확인',6)
    campus_row(36,'P24.state','APPLIED=신청|CONFIRMED=확정|CANCELED=취소','레거시 강사관리의 배정 표기. 실데이터 미확인')
    campus_row(8,'X04.role','sysadmin=sysadmin|site_super=site_super|exec=exec|hr_admin=hr_admin','기존 역할명은 대소문자까지 유지한다.')

    # 원표의 숫자와 코드 의미를 보존한다. 근무 사유, 조, 휴관일, 유급을 섞지 않는다.
    work = {r[0]:r[1] for r in att['codes'][0]['rows']}
    for code, field, standard in [
        *[(f'W{i}', 'P17.value', f'W{i}') for i in range(1,5)],
        *[(c,'C12.attendance',c) for c in ('ANNUAL','OFFICIAL','HWAHYU','ABSENT','OFF','COMP')],
        ('HALF','C12.leave_unit','HALF'),('CLOSED','H01.opening','CLOSED'),
        ('SICK_UNPAID','C12.attendance','SICK'), ('SICK_UNPAID','C12.paid_type','UNPAID')]:
        put(field+'.'+standard,'근태 명세',f'{work[code]} ({code})',
            '화폐박물관 필수데이터정의서 근무코드표 · attendance.codes',
            {'SICK_UNPAID':'병가와 무급을 별도 필드에 기록한다.','HALF':'연차인지 확인 후 사용 단위만 반일로 둔다.',
             'CLOSED':'사업장 달력으로 연결한다.','HWAHYU':'정의 확정 전 비활성'}.get(code,'화폐박물관 근무표'))
    for key,raw in {
        'C11.employment_status.RETIRED':'LEFT','C11.employment_status.ACTIVE':'ACTIVE',
        'C13.approval.SUBMITTED':'REQUESTED / SUBMITTED','C13.approval.APPROVED':'APPROVED',
        'C13.approval.REJECTED':'REJECTED','H09.execution_state.DONE':'DONE',
        'H09.execution_state.CONFIRMED':'CONFIRMED','H10.severity.ERROR':'ERROR','H10.severity.WARN':'WARN'
    }.items():
        put(key,'근태 명세',raw,'화폐박물관 개발요구사항명세서 · attendance.schema.sql',
            '영문 표기는 연동 시 보존한다.')
    put('C13.approval.RETURNED','ERP 운영','returned (보완 요청)','ERP wf 결재 상태(12-17 결정)',
        '같은 문서를 새 판으로 고쳐 재상신한다. ERP 현재 시스템 구분을 그대로 쓴다.')
    for i,m in enumerate(att['master'],1):
        if m['label']=='급여용 직급':
            for token in m['values'].split(' · '):
                code,label=token.split(' ',1)
                put('M03.role.'+code,'근태 명세',token,'화폐박물관 급여용 직급 · attendance.master '+str(i)+'번')
        if m['group'].startswith('(새)'):
            g=next(g for g in groups if g['name']==m['label'])
            for f in g['fields']:
                for v in f['values']:
                    k=f"{g['id']}.{f['key']}.{v['code']}"
                    if 'internal' in v: continue
                    entry=next((s for s in m['values'].split(' · ') if s.startswith(v['code']+' ')),None)
                    if entry:
                        put(k,'근태 명세',entry,'attendance.master '+m['field'])
    for code in ('PAID','NONE'):
        put('C12.paid_type.'+code,'근태 명세',code,'attendance.codes 유급 구분')
    put('H01.holiday.Y','근태 명세','HOLIDAY_OPEN / HOLIDAY_CLOSED','attendance.master site_calendar.day_type','공휴일 여부만 분리한다.')
    put('H01.holiday.N','근태 명세','OPEN / CLOSED','attendance.master site_calendar.day_type','운영 여부와 분리한다.')

    # 분류표에 업무 이름만 있으면 표준값이 확정되었다고 간주하지 않는다.
    def refvalues(fk, ref, pairs, note=''):
        if ref.startswith('B') and ref[1:2].isdigit():
            row = next(r for r in families if r['세부 사업군'].split()[0]==ref)
            title='사업군 '+ref
        else:
            row=features[ref]
            title='전체 분류표 '+ref
        for pair in pairs.split('|'):
            code,raw=pair.split('=')
            if raw not in ' '.join(str(x) for x in row.values()):
                raise ValueError((ref,raw))
            put(fk+'.'+code,'내부 분류표',raw,title,note)
    refvalues('M01.company_id','SY-01-01','FNJ=FNJ|AIFUN=에이아이펀')
    refvalues('M02.site_id','SY-01-02','LAB=연구소|TTC=교구 센터|FACTORY=공장')
    refvalues('M02.site_id','B2-1','MONEY=한국은행 화폐박물관|AIR=국립항공박물관|RAIM=서울로봇인공지능과학관')
    refvalues('M02.site_id','B2-2','CRAFT=서울공예박물관','준비 후보. 실제 개시일 확인')
    refvalues('M04.person_role','TP-09-01','EXPERT=외부 전문가')
    refvalues('M04.person_role','CR-01-02','CONTACT=담당자')
    refvalues('M05.project_id','B1-1','LEARN=디지털배움터(경기)')
    refvalues('M05.project_id','B2-1','MUSEUM=한국은행 화폐박물관','시설명을 근거로 한 사업명 예시')
    refvalues('M05.project_id','B4-1','KIOSK=오디놀','제품명을 근거로 한 사업명 예시')
    refvalues('M05.relation','PJ-01-03','PREVIOUS=전년|SUCCESSOR=후속|DERIVED=파생')
    refvalues('M07.item_id','B4-1','ODINOL=오디놀')
    refvalues('M07.item_id','B4-2','FUNJOY=펀조이보드|RECO=레코보드 코딩세트|SBOT=S-bot')
    refvalues('M09.contract_kind','SD-06-05','ANNUAL=차수 계약','계약 원장과 대조 후 연결')
    refvalues('M11.location_type','PD-04-01','STOCK=창고','위치의 구체적인 ID는 원장에서 확인')
    refvalues('M11.location_type','CX-10-01','SHOP=뮤지엄 숍')
    campus_row(10,'C04.project_role','ORDERER=발주처')
    refvalues('M09.contract_status','SD-06-02','SIGNED=계약 체결','업무명으로 확인. 운영 상태 코드는 별도 대조')
    refvalues('M09.contract_status','GW-04-02','ENDED=만료','만료 관리 기능이 있다. 상태 키는 제안')
    refvalues('M09.contract_kind','B1-2','SINGLE=독립 발주','학교 개별 발주 사례')
    refvalues('C15.protection','SY-04-01','SENSITIVE=민감정보','내부 보관소 명칭. 법정 민감정보 해당 여부는 별도 판단')
    refvalues('C16.item_type','CX-10-01','MERCH=뮤지엄 숍','품목 유형은 제안')
    for fid, row, raw, codes in [
        ('C04.institution_type',8,'교육청·교육지원청','ED_OFFICE ED_SUPPORT'),
        ('C04.project_role',8,'원청·컨소시엄','PRIME MEMBER'),
        ('C16.item_type',29,'소모품·부품','CONSUMABLE PART'),
        ('P01.value',6,'수주/미수주','WON LOST'),
    ]:
        if raw not in base[row-5]['값']:
            raise ValueError(f'{raw} 분리 대상 재검토 필요')
        for code in codes.split():
            put(fid+'.'+code,'내부 기준코드',raw,f'기준코드 {row}행','기존 복합 표기. 원자료를 확인해 표준값 하나를 지정한다.')
    refvalues('C12.leave_unit','HR-09-08','HOURLY=시간 단위 연차')
    refvalues('C14.doc_type','HR-09-03','LEAVE_REQ=휴가 신청','업무 표기. 정식 기안 양식은 확인 필요')
    refvalues('C16.item_type','PD-01-01','KIOSK=키오스크')
    refvalues('C16.item_type','B4-3','DIGITAL=학습 플랫폼·앱')
    refvalues('C17.asset_state','PD-04-04','IN_STOCK=정상|REPAIR=수리|DISPOSED=폐기')
    refvalues('C18.channel','SY-08-01','ONLINE=온라인|OFFLINE_ASSET=오프라인 자산|TTC=TTC')
    refvalues('C19.fund_source','PJ-03-04','GRANT=지원금|OWN=자부담','재원과 현금·현물 구분을 별도로 둔다.')
    refvalues('C19.contribution','PJ-03-04','CASH=현금|IN_KIND=현물')
    refvalues('C21.purpose','SY-04-02','PORTRAIT=초상권','외부 게시의 허용 범위는 증빙으로 확인')
    refvalues('C21.purpose','CH-04-06','MARKETING=광고성 정보 수신 동의')
    refvalues('C21.purpose','AI-04-03','AI=생성형 AI 활용 동의서')
    refvalues('C21.consent','CR-06-03','GRANTED=동의|REFUSED=거부','수신 동의 관련 표기. 다른 목적에 일괄 적용하지 않는다.')
    refvalues('C22.settlement_result','PJ-06-05','SUPPLEMENT=보완','업무명으로 확인. 실제 판정값 목록은 미확인')
    refvalues('C23.supply_purpose','PD-06-01','SALE=판매|RENT=렌탈')
    refvalues('C23.supply_purpose','PD-07-02','LOAN=무료 대여')
    refvalues('C23.supply_purpose','B4-1','INTERNAL=자체 현장 투입')

    # 표준값과 명칭이 달라진 경우에는 원래 표기를 명시적으로 지정한다.
    aliases = {
        'M05.project_state.MERGED':'합쳐짐','M06.institution_state.MERGED':'합쳐짐',
        'M07.tracking.SERIAL':'낱개(일련번호·자산번호) 관리','C04.institution_type.PUB_OTHER':'기타공공기관',
        'C17.asset_state.ASSIGNED':'사업 배정(내부 사용)','C06.audience.FAMILY':'가족(보호자+자녀)',
        'C07.format.OFF_VISIT':'방문형','C07.format.OFF_GROUP':'집합형','C07.format.OFF_HUB':'거점형',
        'C07.format.OFF_CAMP':'캠프(숙박)','C07.format.OFF_RESIDENT':'위탁 상주운영',
        'C16.item_type.KIT':'교구 구분','C16.item_type.EQUIP':'교육 장비 유형',
        'C15.access_class.SECRET':'비밀(키·계정)','C10.time_class.PART':'단시간',
        'C04.institution_type.SCHOOL':'단위학교','C04.institution_type.LG_METRO':'광역지자체',
        'C04.institution_type.LG_LOCAL':'기초지자체','C06.audience.ELEM_L':'초저(1~3)',
        'C06.audience.ELEM_H':'초고(4~6)','C12.attendance.SPOUSE_BIRTH':'배우자 출산',
        'C12.attendance.MISCARRIAGE':'유산사산','C12.attendance.INFERTILITY':'난임치료',
        'C12.attendance.MATERNITY':'출산전후','C12.attendance.FAMILY_CARE':'가족돌봄','P11.value.FAMILY':'가족돌봄 휴직',
        'C16.supply_origin.OWN':'자사 교구',
        'C16.supply_origin.BUY':'외부 구매 교구','C10.term.OPEN':'기간 없음',
        'C10.relation.DISPATCH':'소속 외(파견)','C10.relation.OUTSOURCE':'소속 외(용역·하도급)',
        'P15.value.ETC':'기타(고용노동부 인정)','P16.value.NONE':'없음','P16.value.SEVERE':'중증',
        'H05.change_type.TRANSFER':'전적(계열사)','X04.output.COMPANY':'법인',
    }
    for key,v in index.items():
        if 'internal' in v: continue
        gid,field,code=key.split('.')
        name=aliases.get(key,v['label'])
        origin=v['origin']
        if gid=='C02':
            row=next(f for f in families if f['세부 사업군'].startswith(code+' '))
            put(key,'내부 분류표',row['세부 사업군'],'사업군 '+code)
        elif origin in ('기준코드','기존 초안'):
            candidates = [r for r in data['crosswalk'] if gid in r['targets'] and
                          (origin!='기준코드' or r['baseRow']) and name in (r['name']+' '+r['raw'])]
            if candidates:
                r=candidates[0]
                put(key,'내부 기준코드' if r['baseRow'] else '내부 설계안',name,
                    f"기준코드 {r['baseRow']}행" if r['baseRow'] else f"master_code.csv {r['row']}행")
            elif key=='H05.change_type.TRANSFER':
                put(key,'내부 설계안',name,'master_code.csv 재직 상태')
            elif key=='X04.output.COMPANY':
                put(key,'내부 설계안',name,'06 전사 마스터코드 5-3')
            else:
                raise ValueError(f'{key} 원문을 지정해야 합니다.')
        elif origin=='07 초안':
            section='C12' if gid=='P11' else gid
            if name not in sections[section]:
                raise ValueError(f'{key} 07 초안과 재대조 필요')
            put(key,'내부 설계안',name,'07 마스터코드 옵션값 '+section,'초안 기준이며 실제 운영 여부는 별도 확인')
        elif origin=='신규 제안':
            put(key,'신규 검토','동일 표기 미확인','관련 업무 '+next(g['owner'] for g in groups if g['id']==gid),
                '내부에 동일한 옵션이 있는지 주관 부서 확인 후 추가')
        else:
            raise ValueError(f'{key} 내부표기·근거를 추가하세요.')
    data['campusChecked']=bool(campus)
    return index


def add_use_examples(index):
    # 선택 조건은 검토용 설계 예시다. 사내 자료에 인용된 원문과 분리한다.
    def cases(field, entries):
        for entry in entries.split('|'):
            code, condition = entry.split('=', 1)
            key = field + '.' + code
            if index[key]['case'] or not condition:
                raise ValueError(key + ' 적용 예시 확인 필요')
            index[key]['case'] = condition

    cases('P01.value', 'FOUND=공고번호와 접수 마감일 등록|REVIEW=수행 인력과 예산의 적정성 검토|WRITE=과업지시서에 맞춘 제안 본문 작성|PREPARE=발표 자료 준비 또는 리허설|SENT=제출 접수증 확인|EVAL=발표 심사 또는 서면 평가 진행|FOLLOW=평가 통보 뒤 보완이나 후속 협의')
    cases('P02.recommendation', 'YES=실무 검토에서 참여를 추천|CONDITION=협력 강사 확보를 전제로 추천|HOLD=발주처 질의 답변 대기|NO=가능 인력 부족으로 불참 의견')
    cases('P02.decision', 'GO=대표가 응찰을 최종 승인|STOP=대표가 불참을 최종 결정')
    cases('P03.value', 'BID=나라장터 공고번호로 직접 투찰|CALL=사업 수행기관 모집에 신청|DIRECT=고객이 직접 견적과 계약 요청|SUB=원청 요청에 따라 일부 과업 제안')
    cases('P04.value', 'NEGOTIATE=공고의 낙찰 방식이 협상에 의한 계약|QUALIFY=공고에 적격심사 기준 명시|DIRECT=계약서에서 수의계약 확인|SELECT=공모 선정 후 협약 체결|PRIVATE=민간 기업과 서비스 이용 계약')
    cases('P05.value', 'SCHOOL=방문 수업을 학교 교실에서 진행|EDU=교육지원청 연수실을 사용|SENIOR=노인복지관의 스마트폰 교실|DISABLED=장애인복지관의 보조기기 체험|WELFARE=종합사회복지관 주민 교육|LIB=도서관 정보화 교실|LIFELONG=평생학습관 디지털 강좌|COMMUNITY=행정복지센터 주민 특강|YOUTH=청소년수련관 코딩 캠프|CHILD=지역아동센터 방과후 교실|MARKET=전통시장 상인 대상 실습|COOP=농협 교육장 방문 수업|VILLAGE=마을회관 순회 수업|MUSEUM=한국은행 화폐박물관 전시 교육|STORE=매장 내 키오스크 체험')
    cases('P06.value', 'SOURCE=촬영 직후 편집 전 영상|WIP=자막 검토 중인 편집 파일|DELIVERY=검수 후 고객에게 넘긴 최종본|PROOF=검수 확인서나 교육 결과 사진|DOC=제작 가이드와 운영 매뉴얼|BACKUP=복구용 사본|CLEANUP=보존 여부를 확인할 중복 사본')
    cases('P07.value', 'VIDEO=오디놀에서 재생할 안내 영상|WEB=브라우저로 실행하는 퀴즈|APP=설치형 학습 애플리케이션|XR=가상 전시 체험 콘텐츠|BOOK=펀조이보드 수업용 교안')
    cases('P07.device', 'KIOSK=오디놀 터치 단말에서 실행|TABLET=수업용 대여 태블릿에서 실행')
    cases('P08.value', 'WEB=대표 사이트 공지 게시|BLOG=교육 현장 후기 게시|INSTA=체험 사진 게시|YOUTUBE=교구 시연 동영상 공개|KAKAO=채널 소식으로 모집 공지|NEWS=정기 교육 소식지 발행|SMS=알림톡 실패 후 문자 재발송|ALIMTALK=수강 신청 안내를 알림톡으로 전송|MAIL=제안서나 일정표를 이메일로 전달|PRESS=행사 결과를 언론에 배포|SIGN=박물관 안내 화면에 시간표 노출|LINK=외부 열람용 교안 주소 공유')
    cases('P09.value', 'SCHOOL_TEACHER=학교 수업 시간표 조율|CONTACT=복지관 강의실 예약 확인|CLIENT=계약 과업의 진도 보고|STUDENT=수강생에게 준비물 안내|PARENT=보호자에게 체험 일정 안내|VISITOR=전시 관람 예약 변경 안내|BUYER=구독 갱신일 또는 구매 내역 안내|INSTRUCTOR=출강 요청과 배정 결과 전달')
    cases('P11.value', 'PARENTAL=인사 발령에 육아휴직 명시|PARENTAL_SHORT=단기 육아휴직 발령과 사내 적용 기준 확인|SICK=질병으로 인한 휴직 발령 확인|FAMILY=가족돌봄휴직 발령 확인')
    cases('P12.value', 'SINGLE=기준일에 유효한 소속 한 곳|MULTI=기준일에 두 소속의 배치 기간이 겹침')
    cases('P13.scheme', 'PENSION=국민연금 취득 확인 건|HEALTH=건강보험 직장가입 이력 확인 건|EMPLOYMENT=고용보험 자격 이력 확인 건|ACCIDENT=산재보험 적용 확인 건')
    cases('P13.coverage', 'IN=해당 보험의 적용 근거 확인 완료|REVIEW=해당 기간의 적용 자료 확인 대기')
    cases('P14.value', 'DOMESTIC=인사 원장의 내국인 구분 확인|FOREIGN=인사 원장의 외국인 구분 확인 후 체류자격 별도 연결')
    cases('P15.value', 'LOW=해당 사업의 저소득 인정 자료 확인|SENIOR=해당 사업 기준일의 고령 요건 확인|DISABILITY=사업상 장애 인정 근거 확인|RETURN=경력단절 인정 자료와 기간 확인|YOUTH=사업의 청년 인정 요건 전부 확인|UNEMPLOYED=사업의 실업 기간 증빙 확인|ETC=기타 인정 근거와 적용 사업을 명시')
    cases('P16.value', 'NONE=해당 없음이 확인된 경우|SEVERE=해당 제도에서 중증 인정 확인|NON_SEVERE=장애 인정과 중증 비해당을 함께 확인|UNKNOWN=판정 자료가 아직 없는 경우')
    for n, duty in enumerate(('전시해설','안내','안전','보조인력'), 1):
        cases('P17.value', f'W{n}=화폐박물관 근무표의 숫자 {n}을 {duty} 배정으로 연결')
    cases('P18.value', 'IN=ERP 출퇴근 기록 대상에 편성|OUT=수기 출근부 사용이 확인된 경우에만 선택')
    cases('P19.value', 'REGISTERED=강사 원장 등록 후 활동 전|ACTIVE=출강 가능 상태 확인|DORMANT=일시 활동 중단, 이력 유지|EXCLUDED=배정 대상 제외가 승인됨')
    cases('P20.value', 'LABOR=위탁 현장 근무 인력의 노무비 내역|COST=기성내역서의 소모품비 등 경비|PROFIT=원가계산서에 구분된 이윤')
    cases('P21.value', 'AREA=해당 사업의 교육소외지역 지정 확인|SMALL=사업별 소규모 학교 기준 충족|SPECIAL=학교 유형이 특수학교임을 확인|ETC=공고에 명시된 다른 우선 요건 기록')
    cases('H01.opening', 'OPEN=관람객 입장이 가능한 개관일|CLOSED=점검 근무가 있어도 관람객 입장이 없는 휴관일')
    cases('H01.holiday', 'Y=사업장 달력의 공휴일 표시 확인|N=달력상 공휴일이 아닌 날로 확인')
    cases('H02.reason', 'REGULAR=기본 근무표에 따른 배정|WEEKEND_SUPPORT=11월 단기 인력 사례의 주말보조 9일|LEAVE_COVER=11월 단기 인력 사례의 연차 대체 1일|EXHIBIT_SUPPORT=특별 전시 지원을 위한 추가 배정')
    cases('H03.ot_type', 'OVERTIME=연장근로로 확인된 시간 구간|NIGHT=야간근로로 확인된 시간 구간|WEEKLY=개인의 지정 주휴일 근무 확인')
    cases('H04.compensation', 'PAY=수당 지급으로 승인된 근로분')
    cases('H05.change_type', 'HIRE=입사 발령과 소속 시작일 등록|RESIGN=퇴사 발령에 따라 재직 기간 종료|GRADE_CHANGE=직급 변경 발령일 등록|DUTY_CHANGE=안내에서 전시해설로 직무 발령|PAY_CHANGE=시급 변경 적용일 등록|ACCOUNT_CHANGE=급여계좌 변경 승인만 기록하고 번호는 제한 원장 참조|TRANSFER=계열사 이동 전후 소속 기간 연결')
    cases('H06.leave_reason', 'CONTRACT_END=계약 종료로 퇴사한 발령 확인|PERSONAL=퇴사 원장에 본인 개인사유 명시')
    cases('H08.pay_item', 'BASE_PAY=월 기본급 기준액 조회|POSITION_ALLOW=직책에 연결된 수당 조회|DUTY_ALLOW=특정 업무 수행 수당 조회|LANGUAGE=외국어 능력에 따라 매달 주는 수당 조회 · 통상임금 산입|RESEARCH_ALLOW=매달 정액으로 주는 연구수당 조회 · 통상임금 산입|MEAL_MONTHLY=월 단위 식대 조회|TRANSPORT_MONTHLY=월 단위 교통비 조회|VEHICLE_MONTHLY=매달 정액으로 주는 차량유지비 조회(주유비와 통행료는 따로 정산) · 통상임금 산입|HOURLY_WAGE=주말보조 시간당 기준액 조회|DAILY_WAGE=단기 인력의 하루 기준액 조회|DAILY_HOURS=계약상 하루 소정시간 조회|MEAL_DAILY=근무일 단위 식대 조회|BONUS=실적에 따라 주는 상여금 · 통상임금 불산입 · 아직 지급 사례 없음, 실적과 상관없이 보장하는 몫이 생기면 다시 판단|OVERTIME_PAY=그 달 연장근로로 계산한 법정수당 · 통상임금 불산입 · 과세|ANNUAL_LEAVE_PAY=쓰지 않은 연차를 정산한 법정수당 · 통상임금 불산입 · 과세|TRAVEL_PAY=출장에 든 비용으로 주는 실비변상 금액 · 통상임금 불산입|MONTHLY_STD_HOURS=해당 월 소정근로시간 기준 조회|PRORATE_DAYS=중도 입사 시 승인된 일할 기준일수 조회|PAY_DAY=해당 급여 규칙의 지급일 조회')
    cases('H08.tax_exempt', 'NONE=전액 과세 항목의 기본 연결|MEAL=월 식대·1일 식대의 기본 연결, 두 항목이 한 한도를 같이 씀|CAR=차량유지의 기본 연결. 월 교통비는 본인 차량을 업무에 쓰는 조건 충족 시 연결(HR 확인)|CHILDCARE=자녀 출산·보육 수당으로 지급하는 경우|RESEARCH=연구 활동 요건을 갖춘 연구보조비|OVERTIME_PROD=생산직 요건을 갖춘 연장·야간·휴일근로수당')
    cases('H09.execution_state', 'DONE=현장에서 실제 연장근로 종료를 기록|CONFIRMED=관리자가 수행 기록을 사후 확인')
    cases('X01.output', 'ACTIVE=기준일이 수습 기간 안에 있음|END=수습 종료일이 지났음|NA=수습 미적용으로 확인된 인사 기록')
    cases('X03.output', 'GREEN=승인 기준의 정상 구간|YELLOW=승인 기준의 주의 구간|RED=승인 기준의 위험 구간')
    cases('X04.role', 'sysadmin=기존 시스템관리자 역할의 이관 후보|site_super=담당 사업장 범위 관리자 역할의 이관 후보|exec=임원 역할의 이관 후보|hr_admin=인사관리 역할의 이관 후보')
    missing = [key for key, v in index.items() if not v['case']]
    if missing:
        raise ValueError(f'옵션별 적용 조건을 작성하세요. {missing}')
