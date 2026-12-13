# FNJ 통합 ERP 분류체계 v7.1 — 요약

- 만든 날: 2026-12-13
- 바탕: v7.0 + 「FNJ_Campus_시스템분석_근거자료.xlsx」(2026-12-03 조회 · 앱 17 · 화면 164 · API 525 · 데이터 · 외부 연계 · AI 기능)
- 구성: 대분류 19 · 중분류 158 · 세분류 648 · 메뉴 174 (v7.0과 같음, 코드 그대로)

## 무엇을 바꿨나
세분류 648개의 **현재 상태(H열)를 모두 '신규'로 되돌린 뒤**, FNJ Campus(현행 시스템)에서 화면·API가 확인되는 것만 '운영 중'·'일부'로 다시 매겼습니다.

| 판정 | 기준 |
|---|---|
| 운영 중 | Campus 화면·API로 그 기능이 돌아감 |
| 일부 | 한 사업·한 사업장·예전 앱에만 있음, 데이터만 있고 관리 화면이 없음, 핵심 단계가 빠짐 |
| 신규 | Campus에 없음 — 엑셀·메신저·NAS에서 하는 일도 신규 |

- 세분류 150개, 중분류 58개(세분류 결과로 다시 낸 대표값)의 상태가 바뀌었습니다. 바뀐 세분류는 비고(K열)에 `v7.1 수정: Campus 점검 이전→새 값(근거)`, 칸은 주황.
- 권장 단계·현재 ERP(Q열)·이관 방식(R열)은 **그대로** 두었습니다. 그래서 H열과 Q열이 어긋나는 행이 있습니다(아래 '다시 볼 것').
- 새 행이 없어 v7.1 코드 칸 색(E0F2F1, 시각화 `FILLV`·`PAL.ver`에 등록)은 아직 쓰인 곳이 없습니다.

## 결과
| | 운영 중 | 일부 | 신규 |
|---|---|---|---|
| v7.0 | 106 | 80 | 462 |
| v7.1 | 61 | 142 | 445 |

| 바뀐 방향 | 세분류 수 |
|---|---|
| 신규 → 일부 | 66 |
| 운영 중 → 일부 | 30 |
| 일부 → 신규 | 29 |
| 운영 중 → 신규 | 20 |
| 일부 → 운영 중 | 5 |

### 대분류별 (v7.1)
| 대분류 | 운영 중 | 일부 | 신규 |
|---|---|---|---|
| MG 경영관리 | 0 | 3 | 24 |
| FI 재무회계 | 6 | 4 | 31 |
| HR 인사노무 | 6 | 12 | 39 |
| GA 총무구매 | 0 | 2 | 16 |
| SD 영업수주 | 0 | 6 | 34 |
| CR 고객·대외협력 | 2 | 10 | 27 |
| CH 채널·대외 발신 | 0 | 3 | 35 |
| PJ 사업관리 | 3 | 10 | 28 |
| ED 교육운영 | 14 | 18 | 30 |
| TP 강사·인력풀 | 10 | 13 | 7 |
| CX CX·시설운영 | 0 | 9 | 29 |
| PD 제품·교구·장비·물류 | 0 | 6 | 34 |
| DV 개발·제작 | 0 | 5 | 33 |
| RD R&D·정부과제 | 0 | 4 | 11 |
| SV 사회적가치 | 0 | 0 | 14 |
| GW 전자결재·협업 | 6 | 8 | 7 |
| KM 지식·콘텐츠 자산 | 2 | 5 | 14 |
| AI 데이터·AI | 5 | 8 | 12 |
| SY 시스템·기준정보 | 7 | 16 | 20 |

## Campus에 있는 것 — 한눈에
- **조직·결재(erp)**: 결재함·결재선 5종, 지출(카드 가져오기·대조·영수증 OCR·자동 결의서·지급), 출장(거리·일비), 야근 신청, 주간보고(AI 초안), 문서대장, 월 마감, 휴가
- **ERP 관리자(admin)**: 통합 인물 1,620명, 조직·배치, 역할 부여, 사업 원장(사업 35·고객 33·수행건 11), 행위 기록, 사내지식 권한
- **근태 앱 4개**: 본사·항공박물관·과학관·화폐박물관 출퇴근(대리 입력·수정 이력), 퇴사자
- **교육운영(eduops)·강사관리(teacher)**: 사업→과정→수업→일정→강사 배정(AI 추천)→제출서류 검수→강사비 정산(잠금)→KPI, 문자 발송, 기관 지도, 강사 포털
- **교안 플랫폼·클래스룸**: 교안 판·발행, 교안 부여, 수업 실행
- **디지털배움터·캠프·창의재단 자동화**: 게시판 9종, 기자재 신청·회수, 체험존·QR 출석, 캠프 기수·반·알림톡, 외부 출결 자동 등록
- **외부 연계**: Mattermost, Google(캘린더·폼), GitLab, 카카오 지도·알림톡, 뿌리오 문자, ERP·사내지식 MCP, 채널톡

## 다시 볼 것
1. **현재 상태(H)와 현재 ERP(Q)가 어긋나는 행** — Q열은 v6.0(12-13 실측) 값 그대로입니다. 맞출지 정해 주세요.
   - 신규인데 Q가 있음·일부, 또는 운영 중인데 Q가 없음: 48개
2. **경계에 걸린 판정** — 판정한 쪽이 '한 단계 위·아래도 말이 된다'고 적은 것
   - 일부 → 신규일 수도: CX-01-01·RD-01-01(사업 원장만 근거), PD-10-01(교안 에셋 사전을 교구로 볼지), MG-02-01(교육 KPI만), HR-02-02, HR-04-12, GA-03-03, SY-01-05, SD-01-03·SD-10-01(문의 화면을 영업 문의로 볼지)
   - 운영 중 → 일부일 수도: HR-04-01(근태 앱 4개로 나뉨), HR-04-04(휴가 기록 0건), GW-01-02, AI-05-01, SY-05-09, ED-10-01·ED-10-02(한 사업 전용 앱), TP-01-02
   - 신규 → 일부일 수도: SY-03-02(주민번호 열람 API는 있음), DV-09-02·03·05, ED-10-05
3. **v7.0에서 운영 중이었는데 Campus에서 못 찾은 것**(20개) — 예: TP-02-03 강사 전자계약, TP-07-04 지급명세서, ED-05-04 교육용 계정 지급. Campus 밖 다른 시스템에 있는지 확인이 필요합니다.
4. 교육운영·강사관리·캠프·창의재단 자동화 4개 앱은 분석 계정에 권한이 없어 **화면 코드 기준**으로만 판정했습니다.

## 세분류별 판정 근거 (바뀐 것만)
| 코드 | 세분류 | v7.0 | v7.1 | 근거 | 메모 |
|---|---|---|---|---|---|
| MG-02-01 | 핵심지표 정의 | 신규 | 일부 | eduops /eduops/kpi/ KPI 집계(교육사업 한정) | 교육운영 사업 KPI만 있음, 전사 지표 사전 없음 |
| MG-03-03 | 위임전결 기준 | 신규 | 일부 | erp /erp/wf-lines/ 결재선 설정(문서 종류별 단계, erp/wf/settings) | 문서 종류별 단계만, 금액·사안별 결재권자 표 없음 |
| MG-05-04 | 겸직·파견 인력 | 신규 | 일부 | 4_데이터 ERP 조직·배치(법인→고용→배치, 주/겸직 표시), /admin/org/ | 겸직 표시만, 법인 간 인건비 배분 없음 |
| FI-01-01 | 계정과목 | 신규 | 일부 | erp /erp/expenses/settings/ 계정(erp/fin/accounts), 사업 원장 회계코드(registry/engagements/accounting-code) | 지출 용도용 계정·수행건 회계코드만, 전체 계정과목 체계 없음 |
| FI-05-04 | 지출결의서 | 일부 | 운영 중 | erp 지출결의서 월·수단별 자동 초안·상신(fin/expense-docs, bundles), /erp/approvals/ 결재 | 2026-11 대상 30개 수단 |
| FI-07-01 | 실행예산 | 일부 | 신규 |  |  |
| HR-01-04 | 조직 개편 이력 | 운영 중 | 신규 |  | 조직 수정 API만 있고 개편 이력·비교 없음 |
| HR-02-04 | 증명서 발급 | 신규 | 일부 | digital-y25/24 /digital/{yy}/board-certi/ 증명서발급 게시판 | 디지털배움터 강사 요청 게시판뿐, 직원 재직·경력 증명서 발급 없음 |
| HR-04-06 | 월 마감·조정 | 운영 중 | 일부 | erp /erp/hr-close/ 월 마감(erp/hr/month 사업장별) | 조회 API만 확인, 사업장 확정→본사 검토→잠금 단계 없음 |
| HR-04-07 | 근태 수정 신청·승인 | 신규 | 일부 | 근태 앱 수정 이력(4_데이터 출퇴근 기록 수정 전후, hr/attendance/audit) | 수정 이력만 남음, 사유·증빙 신청·승인 절차 없음 |
| HR-04-09 | 사업장별 근태 현황 | 신규 | 일부 | fnj-works·aviation·science·currency /users/report/ 부서별 근태 | 앱별로 따로, 근무조별 인원·최소 인원 경고 없음 |
| HR-04-12 | 단기인력 근태 | 신규 | 일부 | 근태 앱 관리자 대리 입력(6_데이터 흐름 ⑤-1), fnj-works-currency 등 사업장 앱 | 출퇴근 대리 입력만, 계약·시급·근무 편성 없음 |
| HR-07-02 | 직무 교육 | 신규 | 일부 | digital-y25/24 /digital/{yy}/board-op-csu/ 역량강화 교육 게시판 | 디지털배움터 강사 대상 게시판뿐, 운영요원 교육 관리 없음 |
| HR-09-02 | 개인별 휴가 원장 | 일부 | 신규 |  |  |
| HR-09-03 | 휴가 신청·승인 | 운영 중 | 일부 | erp /erp/vacation/ 휴가 관리(hr/vacation), /admin/hr/vacation/{id} 승인 | 신청·승인만, 원장 차감·근무표 반영 확인 안 됨(조회 시점 0건) |
| HR-09-06 | 대휴(보상휴가) 원장 | 일부 | 신규 |  |  |
| HR-10-01 | 규칙표·변경 이력 | 신규 | 일부 | erp /erp/expenses/settings/ 지출결의 설정(출장 일비표 trips/per-diem-table·출발지) | 국내출장규정 일비표만, 취업규칙·복지 값과 변경 이력 없음 |
| GA-03-01 | 비품·IT 기기 | 신규 | 일부 | digital-y25/24 /digital/{yy}/board-equip/·board-return-equip/ 기자재 신청·회수(노트북·태블릿) | 디지털배움터 강사 기자재만, 사내 비품·IT 기기 대장 없음 |
| GA-03-03 | 차량 | 신규 | 일부 | eduops /eduops/entries/ 배차 제안(calendar-entries/vehicle-suggestions), classes/{id}/dispatch | 수업 배차만, 운행 기록부·렌트·유지비 없음 |
| GA-05-01 | 회사 증빙 서류함 | 일부 | 신규 |  |  |
| GA-05-02 | 인감·직인 사용 대장 | 일부 | 신규 |  |  |
| GA-05-03 | 보험 | 일부 | 신규 |  |  |
| GA-05-04 | 계약·하자 보증 | 일부 | 신규 |  |  |
| SD-01-01 | 공고 수집 | 일부 | 신규 |  |  |
| SD-01-03 | 민간 영업 기회 | 신규 | 일부 | teacher /teacher/company/kiosk-inquiry/ 키오스크 문의(API fnjdev/company/{종류}) | 문의 조회·삭제만 있음. 영업 기회 등록·단계 관리 없음. 기업교육·캠프 문의는 없음 |
| SD-05-01 | 개찰 결과 | 신규 | 일부 | admin /admin/registry/ 사업 원장 수행건의 결과 칸(계약 9·제안 2) | 결과(수주·탈락)만 있음. 순위·점수차·낙찰사·참가 수 없음 |
| SD-06-05 | 장기계속 차수 계약 | 신규 | 일부 | admin /admin/registry/ 사업 원장 수행건이 사업 아래 연도별로 생성됨 | 연도별 건은 있으나 장기계속 차수 구분·차수별 금액 없음 |
| SD-07-01 | 수주 파이프라인 | 신규 | 일부 | admin /admin/registry/ 사업 원장 수행건 단계(공고접수→제안작성→기술협상→계약…) | 단계 값만 있음. 단계별 건수·금액 집계 화면 없음 |
| SD-10-01 | 리드·문의 등록 | 신규 | 일부 | teacher /teacher/company/inquiry/·kiosk-inquiry/·content-inquiry/ 문의 관리 | 문의 조회만 있음. 영업 기회로 등록·추적하는 기능 없음 |
| CR-02-06 | 학교별 참여 이력·재참여 | 신규 | 일부 | fnjdev/teacher/{id}/school-visits, fnjdev/institution/stats(기관 재방문 이력) | 강사 기준 방문 이력뿐. 사업·연도별 참여·만족도·재신청 없음 |
| CR-03-01 | 상담 접수·배정 | 운영 중 | 일부 | 채널톡 상담 창(auth/channel-member-hash, 7_외부 연계) | 상담 창만 붙어 있음. 접수·담당 배정 화면 없음. 카카오 상담 없음 |
| CR-03-02 | 상담 처리·종료 | 운영 중 | 신규 |  |  |
| CR-03-03 | 상담 요약 | 운영 중 | 신규 |  |  |
| CR-03-05 | 담당 배정 규칙·미응답 알림 | 일부 | 신규 |  |  |
| CR-03-06 | 상담 고객 연결 | 운영 중 | 일부 | 채널톡에 로그인 정보 함께 넘김(auth/channel-member-hash) | 로그인 사용자만 연결됨. 강사·기관 담당자 기록에 자동 연결 없음 |
| CR-06-04 | 받은 메일 분류·연결 | 일부 | 신규 |  |  |
| CR-08-01 | 공공기관 등록 | 신규 | 일부 | admin /admin/registry/ 사업 원장-고객 33곳(발주처) | 이름·상태만 있음. 기관 유형·소관 부처 없음 |
| CH-01-01 | 발신 채널 목록 | 일부 | 신규 |  |  |
| CH-04-02 | 학교·기관 담당자 알림 | 일부 | 신규 |  |  |
| PJ-01-03 | 사업 관계 | 운영 중 | 일부 | admin /admin/registry/ 사업 원장 병합·종료·재개(entities/{id}/merge·end·reopen) | 중복 병합만 있음. 전년·후속·파생 연결 없음 |
| PJ-02-02 | 일정·마일스톤 | 신규 | 일부 | admin /admin/registry/ 사업 원장 수행건 기간·단계 | 기간·단계만 있음. 마일스톤·마감 관리 없음 |
| PJ-02-03 | 투입 인력 계획 | 신규 | 일부 | eduops /eduops/projects/$id 사업별 강사, /eduops/team/ 팀 관리, 사업 원장 담당 | 교육운영 강사·팀만 있음. 직원 투입 계획 없음 |
| PJ-03-01 | 실행예산 | 일부 | 신규 |  | erp /erp/project-spend/ 는 집행 실적만 있고 예산 없음 |
| PJ-03-02 | 집행 요청·사업 귀속 | 일부 | 운영 중 | erp /erp/project-spend/ 사업비, 카드·지출·출장의 수행건 연결(fin/engagements/pick, trips/items/{id}/engagement) |  |
| PJ-03-05 | 전용 계좌·집행 기준 | 신규 | 일부 | erp /erp/cards/manage/ 법인카드에 사업 지정(지출수단 사업 칸) | 카드만 사업에 붙음. 전용 계좌·집행 기간·증빙 요건 없음 |
| PJ-06-02 | 사업비 정산 | 신규 | 일부 | erp /erp/project-spend/ 수행건별 지출 행·영수증·내보내기 | 발주처 양식·증빙 자동 묶음·정산 절차 없음 |
| PJ-10-01 | 사업 담당자 지정·변경 | 신규 | 일부 | admin /admin/registry/ 사업 원장 사업 담당 칸, admin /admin/pm/ PM 지정(레거시) | 정·부 담당 구분과 변경 이력 없음 |
| ED-01-03 | 프로그램 목록 | 신규 | 일부 | camp /camp/programs/ 프로그램(차시·교안 연결) | 캠프 안에서만 씀. 사업 사이에 다시 쓰는 공용 프로그램 목록 없음 |
| ED-02-03 | 학습자 모집 | 신규 | 일부 | 워크숍 /workshop/gh-2026/classes/ 외부 참가자 수업 신청·/teacher/workshop-gh2026/ 신청 관리 | GH 2026 워크숍 한 건뿐. 일반 공개 모집·정원 관리 없음 |
| ED-03-03 | 권역 배분 | 운영 중 | 일부 | admin 사업 원장 수행건 '권역'(4_데이터), 기관 지도(institution/geocode·stats) | 수업을 권역별로 나누는 기능은 확인 안 됨 |
| ED-03-04 | 수업 변경 알림·운영 스레드 | 운영 중 | 일부 | eduops 수업 확정 시 구글 캘린더 일정 생성·팀원 초대(projects/{v}/calendar-resync), 행위 기록 | 사업 채널 알림·수업별 대화 스레드 없음(MM 알림은 결재·지출만) |
| ED-05-04 | 교육용 계정 지급 | 운영 중 | 신규 |  | 교육용 계정 발급 화면·API 확인 안 됨 |
| ED-06-02 | 산출물 수집 | 운영 중 | 신규 |  | 수업 실행 자료에 참여자·페이지·타이머만 있고 산출물 수집 확인 안 됨 |
| ED-06-03 | 금칙어·안전 필터 | 운영 중 | 신규 |  | 금칙어·필터 확인 안 됨 |
| ED-07-02 | 공문 발송 | 운영 중 | 신규 |  | erp 문서대장은 결재 문서용. 문서24 기록 없음 |
| ED-07-03 | 안전관리 서류 | 운영 중 | 일부 | eduops /eduops/submissions/ 서류 종류·캠페인·검수(서약서 등으로 받을 수 있는 틀) | 안전 체크리스트 전용 기능 없음 |
| ED-09-02 | 만족도 조사 | 신규 | 일부 | eduops /eduops/feedback/ 디지털새싹 피드백 | 디지털새싹만. 만족도 조사 설계·집계 확인 안 됨 |
| ED-10-03 | 교원 연수·학교 컨설팅 | 신규 | 일부 | teacher /teacher/workshop-gh2026/ 워크숍(참가 교사·수업 신청) | 연수 신청만. 진단·보고서·포럼 없음 |
| ED-11-04 | 교육 실적 대조 | 신규 | 일부 | eduops /eduops/kpi/ 실적 집계, dxcheck preview 명단 대조 | 외부 등록값과 실인원·연인원 대조 없음 |
| ED-14-01 | 출강 동선·이동 계획 | 신규 | 일부 | eduops classes/{v}/dispatch 배차, calendar-entries/vehicle-suggestions 차량 제안, fnjdev/teacher/nearby 거리 | 숙박·이동 계획 없음 |
| ED-14-03 | 현장 교구·장비 준비 | 신규 | 일부 | eduops classes/{v}/logistics 교구재 물류, digital board-return-equip 기자재 회수 | 세트 수령·반납 확인 절차 없음 |
| ED-14-04 | 현장 안전·인솔 | 신규 | 일부 | camp /camp/alimtalk/ 보호자 알림톡, camp guardians | 캠프 보호자 연락만. 현장 안전 점검 없음 |
| TP-01-03 | 역량·자격 | 운영 중 | 일부 | fnjdev teacher/{v}/profile, AI 추천 '전공 분야' 점수(8_AI 기능) | 자격증·경력 관리 항목 확인 안 됨 |
| TP-02-01 | 모집 공고 | 신규 | 일부 | teacher /teacher/projects/$ps/notice/ 프로젝트 공지, staffing 모집 회차 | 가입한 강사 대상 공지·모집만. 외부 공개 모집 공고 없음 |
| TP-02-03 | 강사 계약 | 일부 | 신규 |  | 전자계약 화면·API 확인 안 됨 |
| TP-03-01 | 필수 서류 | 일부 | 운영 중 | teacher /teacher/onboarding/ 필수 서류 제출, /teacher/compliance-queue/ 검수(verify·reject) |  |
| TP-03-03 | 서류 유효기간 알림 | 신규 | 일부 | fnjdev teacher/{v}/compliance/{v}/request 서류 요청, submissions notify·reopen | 유효기간 관리·자동 알림 없음 |
| TP-04-02 | 경력증명서 발급 | 운영 중 | 일부 | digital /digital/{yy}/board-certi/ 증명서발급 | 배움터 게시판 요청뿐. 출강 이력 기반 발급 없음 |
| TP-04-03 | 가용 일정 | 운영 중 | 일부 | teacher /teacher/projects/$ps/schedule/mine 내 일정, fnjdev schedule/assign/off | 배정된 일정 조회 위주. 가용 시간 등록 확인 안 됨 |
| TP-05-01 | 현장 평가 | 신규 | 일부 | fnjdev /admin/fnjdev/teacher/monitoring 모니터링(AI 추천 '모니터링 평균') | 별점·운영진 메모 화면 확인 안 됨 |
| TP-05-03 | 우수 강사 | 신규 | 일부 | AI 추천 점수(확정률·모니터링 평균, 8_AI 기능) | 우수 강사 지정·우선 배정 기준 없음 |
| TP-06-02 | 역량강화·워크숍 | 운영 중 | 일부 | digital /digital/{yy}/board-op-csu/ 역량강화 교육 게시판 | 배움터 게시판뿐. 교육 운영 기능 없음 |
| TP-06-03 | 이수 기록 | 일부 | 신규 |  | 이수 기록 확인 안 됨 |
| TP-07-02 | 정산 | 일부 | 운영 중 | eduops /eduops/settlement/ 강사비 정산(summary·추가수당·잠금) |  |
| TP-07-04 | 지급명세서 | 운영 중 | 신규 |  | 주민번호 내보내기(rrn/export)는 있으나 지급명세서 발급 확인 안 됨 |
| TP-07-05 | 사업별 정산 규칙·계정 없는 강사 | 신규 | 일부 | eduops 사업별 정산(settlement/{사업}), 가입 전 등록 강사 명부(eduops-teachers) | 사업별 단가·정산 규칙 설정 확인 안 됨 |
| CX-01-01 | 시설·계약 정보 | 신규 | 일부 | admin /admin/registry/ 사업 원장 수행건(고객·기간·단계), API /admin/erp/registry/engagements | 발주처·계약 기간만 있음. 시설 정보·과업 범위 항목 없음 |
| CX-01-02 | 공간·존 | 신규 | 일부 | digital-y25 /digital/{yy}/board-zone/ 체험존 관리(이름·지역·주소·담당자) | 디지털배움터 체험존만. CX 시설의 전시관·체험관 공간 목록 없음 |
| CX-02-04 | 근태 연결 | 운영 중 | 일부 | fnj-works-aviation·science·currency /users/report/ 부서별 근태, erp /erp/hr-close/ 사업장별 월 마감 | 출퇴근 기록과 월 마감만 있음. 근무표와 이어지는 부분 없음, 사업장마다 앱이 따로 |
| CX-02-05 | 근무 실적·수당 대조 | 신규 | 일부 | erp /erp/hr-close/ 월 마감(근태·휴가·야근), /erp/overtime/new/ 야근 신청, API /admin/hr/attendance/audit | 실근무·야근·휴가는 모이나 근무표와 대조하는 기능·근무 결과보고서 없음 |
| CX-03-02 | 현장 등록·발권 | 운영 중 | 일부 | digital-y25 /digital/{yy}/attendance/ QR 출석(이용자 현장 체크인) | 디지털배움터 이용자 QR 출석만. 회차 발권·표 없음 |
| CX-03-03 | 관람객 집계 | 신규 | 일부 | digital-y25 /digital/{yy}/board-zone/stats·stats-daily 체험존 방문 통계, /attendance/daily | 디지털배움터 체험존·QR 출석 집계만. CX 시설 입장·체험 집계 없음 |
| CX-03-04 | 관람객 통계 | 신규 | 일부 | digital-y25 /digital/{yy}/board-zone/stats 체험존 통계(성별·일자별), /digital/{yy}/report/ 추진현황보고 | 디지털배움터만. 목표 대비 실적 비교 없음 |
| CX-08-02 | 월간·연간 운영 보고 | 신규 | 일부 | digital-y25 /digital/{yy}/report/ 2025 추진현황보고(월별) | 디지털배움터 월별 보고만(게시판 형태). CX 시설 월간·연간 보고 없음 |
| CX-09-03 | 행사 대행 | 신규 | 일부 | teacher /teacher/workshop-gh2026/ 워크숍(GH 2026) 참가 교사·수업 신청, API /admin/workshop/gh-2026/* | 한 행사(GH 2026 워크숍) 참가 신청 관리 전용. 성과보고회·포럼 등 행사 대행 전반 없음 |
| PD-01-02 | 버전 계보 | 일부 | 신규 |  |  |
| PD-08-01 | 설치처 관리 | 일부 | 신규 |  |  |
| PD-08-03 | 원격 관리·업데이트 | 일부 | 신규 |  |  |
| PD-10-01 | 교구 목록 | 신규 | 일부 | lesson /lesson/assets/ 에셋(교구) 사전, API /admin/lesson/asset-entries/{v}(사용처·이슈·폐기) | 교안에 쓰는 에셋 사전일 뿐 실물 교구 목록(자사·외부 교구, 수량) 아님 |
| PD-11-02 | 장비 세트·배정 | 신규 | 일부 | digital-y25 /digital/{yy}/board-equip/ 기자재 신청(노트북·태블릿·코딩 수량, 기간) | 디지털배움터 수량 신청만. 일련번호 단위 세트 구성·사업·강사 배정 없음 |
| DV-01-01 | 요구사항·범위 | 일부 | 신규 |  |  |
| DV-01-02 | 작업·이슈 | 일부 | 신규 |  | GitLab은 주간보고 AI 초안 재료로 읽기 연결만 있음(/erp/connections/) |
| DV-01-03 | 투입 공수 | 일부 | 신규 |  |  |
| DV-01-04 | 외주 작업 | 일부 | 신규 |  |  |
| DV-01-05 | 현장 요청 ↔ 이슈 연결 | 일부 | 신규 |  |  |
| DV-02-01 | 저장소·사업 연결 | 운영 중 | 신규 |  |  |
| DV-02-02 | 배포 이력 | 운영 중 | 신규 |  |  |
| DV-02-03 | 환경·비밀값 | 운영 중 | 신규 |  |  |
| DV-03-01 | 테스트·코드 리뷰 | 운영 중 | 신규 |  |  |
| DV-05-03 | 교재·교안 집필·감수 | 신규 | 일부 | lesson /lesson/lessons/ 교안 작성(초안·판 기록·발행), API /admin/lesson/lessons/{v}/draft·publish | 교안 집필·판 관리는 있음. 집필진 관리·감수 단계 없음, 교재는 없음 |
| DV-07-01 | 서비스 운영 | 운영 중 | 일부 | lesson /lesson/runs/ 수업 현황(클래스룸 수업 실행), API /admin/classroom/runs | 교실 수업 플랫폼(클래스룸) 실행 현황만. 다른 자사 서비스(쑥쑥연산 등) 운영 현황 없음 |
| DV-07-03 | 이용 장애 대응 | 운영 중 | 신규 |  |  |
| DV-08-01 | 콘텐츠 탑재·게시 | 신규 | 일부 | lesson /lesson/lessons/ 교안 발행·보관, /lesson/grants/ 교안 부여(클래스룸 탑재) | 자사 클래스룸에 교안 발행만. 이러닝·영상 채널 게시 없음 |
| DV-08-02 | 콘텐츠 판·업데이트 | 신규 | 일부 | lesson API /admin/lesson/lessons/{v}/publish, /admin/lesson/versions/{v}/withdraw, draft-history, /admin/classroom/grants/{v}/replace | 교안 판 관리만. 영상·앱 등 다른 콘텐츠 판 관리 없음 |
| DV-08-03 | 이용 통계 | 신규 | 일부 | lesson /lesson/runs/ 수업 현황(참여자·현재 페이지), API /admin/classroom/runs/{v} | 수업 실행 기록만. 조회수·완료율·활성 사용자 통계 없음 |
| RD-01-01 | 과제 등록 | 신규 | 일부 | admin /admin/registry/ 사업 원장(사업·고객·수행건 기간), API /admin/erp/registry/engagements | 일반 사업으로 넣을 수는 있으나 전담기관·주관/참여·연구비 항목 없음 |
| RD-02-02 | 연구비 집행 | 신규 | 일부 | erp /erp/cards/manage/ 법인카드(카드에 사업 지정), /erp/project-spend/ 사업비(수행건별 지출) | 카드를 사업에 묶고 지출을 모을 수는 있음. 연구비 전용 계좌·정부 연구비 시스템 연동 없음 |
| RD-02-03 | 연구비 정산 | 신규 | 일부 | erp /erp/project-spend/ 사업비, API /admin/erp/fin/project-spend/export | 수행건별 지출 내보내기만. 비목별 정산 보고 양식 없음 |
| RD-06-02 | 수행·정산 | 신규 | 일부 | erp /erp/project-spend/ 사업비(수행건별 지출 집계·내보내기) | 지출 집계만. 지원사업 수행 관리·정산 보고 없음 |
| GW-01-03 | 서명·대결·위임 | 운영 중 | 일부 | erp /erp/signature/ 서명(erp/iam/me/signature) + erp/docs/{v}/reassign(결재자 바꾸기) | 부재 시 대결·기간 위임 설정 화면 없음 |
| GW-02-01 | 표준 양식 | 운영 중 | 일부 | erp 결재 종류 지출결의·출장·주간보고·야근(4_데이터 결재선 5종) + /erp/documents/templates/ 서류 양식 | 품의(일반 기안) 양식 없음, 휴가는 결재선 종류에 없음 |
| GW-02-02 | 양식 관리 | 운영 중 | 일부 | erp /erp/documents/templates/ 서류 양식·상세, /erp/expenses/settings/ 지출결의 설정 | 양식 판(버전)·필수 항목 관리 근거 없음(양식 API 없음) |
| GW-04-01 | 계약서 작성·서명 | 일부 | 신규 |  | eformsign 연동 근거 없음 |
| GW-06-01 | 전사 공지 | 운영 중 | 일부 | teacher /teacher/company/notice/ 회사 공지·/teacher/boards/ 전체공지, digital /digital/{yy}/boards/ 공지 | 강사 포털·배움터용 공지만, 직원 대상 전사 공지 없음 |
| GW-06-03 | 일정·할 일 | 운영 중 | 일부 | eduops /eduops/entries/ 일정(calendar-entries), 수업 확정 시 구글 캘린더 일정 생성(7_외부 연계) | 교육운영 일정만, 전 직원 일정·할 일 화면 없음(구글 할일은 주간보고 재료로 읽기만) |
| GW-07-02 | 알림 경로 설정 | 운영 중 | 일부 | erp ntf/me/preferences 환경설정(MM 수신 등), Mattermost DM 알림(7_외부 연계) | 개인 수신 여부만, 일마다 보낼 채널을 정하는 설정 없음 |
| KM-01-04 | 교안 ↔ 사업 연결 | 신규 | 일부 | 교안 '사업' 항목(4_데이터), 교안 부여 출처(수업·회차), eduops/lessons | 사업별 교안 사용 현황 화면 없음 |
| KM-02-01 | 콘텐츠 목록 | 일부 | 신규 |  | teacher 콘텐츠 문의는 문의 게시판일 뿐 |
| KM-06-01 | 사내지식 문서 | 운영 중 | 일부 | 사내지식 MCP(kb.fnj.works), admin /admin/kb/ 사람별 권한, /me/kb-link | Campus에는 권한·연결만. 문서 관리 화면 없음 |
| KM-06-02 | 의미 검색 | 운영 중 | 일부 | 사내지식 MCP로 AI 앱이 찾기·읽기(8_AI 기능) | Campus 화면에서 하는 검색 없음 |
| KM-06-03 | NAS 폴더 연결 | 일부 | 신규 |  |  |
| KM-06-04 | 메일 보관 | 운영 중 | 신규 |  |  |
| KM-06-05 | 문서 종류 표준 | 신규 | 일부 | erp /erp/documents/templates/ 서류 양식, submissions doc-types 서류 종류 | 전사 문서 종류 표준 목록(35종) 없음 |
| AI-01-02 | 사업 대시보드 | 신규 | 일부 | eduops /eduops/kpi/ KPI, teacher /teacher/project/dashboard/ 프로젝트 대시보드·/teacher/projects/$ps/status/ 현황 | 교육사업만, 전 사업 KPI·진척 한 화면 없음 |
| AI-03-04 | 상담 요약 | 운영 중 | 신규 |  | 채널톡 상담 창구는 있으나 요약 기능 없음 |
| AI-03-07 | 채널 요청 대기열 | 운영 중 | 신규 |  |  |
| AI-04-02 | AI 생성 표시·승인자 기록 | 신규 | 일부 | erp 주간보고 AI 제안은 사람이 채택(weekly suggestions), OCR 낮은 확신은 '확인 필요' 표시(8_AI 기능) | 기능별 처리만, 공통 AI 생성 표시·승인자 기록 없음 |
| AI-05-03 | 연결 승인·호출 기록 | 운영 중 | 일부 | /me/kb-device/confirm·/me/agent-device/confirm 기기 승인, erp/me/kb 연결 목록·끊기, kb/people '마지막 사용' | AI 호출 내역(무엇을 불렀는지) 기록 없음 |
| AI-06-01 | 용어 사전 | 신규 | 일부 | erp/sys/act/vocab(행위 기록 용어), erp/registry/vocab(사업 원장 용어) | 반·강사·상태·차시 공통 용어 사전 없음(9_문제점: API마다 표현 다름) |
| AI-06-03 | 중복·정본 관리 | 신규 | 일부 | admin /admin/registry/ 사업 원장 병합·종료·재개(registry/entities/{v}/merge), 통합 인물로 직원·강사 묶음 | 사업·사람만, 자료·파일 정본 판정 없음, 레거시 seq 이중 관리 남음 |
| SY-01-01 | 법인 | 운영 중 | 일부 | ERP 조직·배치 데이터 '법인→고용→배치'(4_데이터), admin /admin/org/ 조직 관리 | 법인 값만 있고 법인 정보 관리 화면 없음 |
| SY-01-02 | 사업장 | 운영 중 | 일부 | 배치의 사업장코드(hq 등)·역할 부여 사업장 범위(4_데이터), erp /erp/hr-close/ 사업장별 월 마감 | 사업장 등록 화면 없음, 근태는 사업장마다 앱 복제 |
| SY-01-03 | 공통 코드 | 신규 | 일부 | admin /admin/job-codes/ 직무 코드, erp/fin/purposes·accounts(용도·계정), registry/vocab | 개별 코드만, 사업군·기관 유형·대상 등 공통 코드 없음 |
| SY-01-04 | 학교·기관·은행 목록 | 운영 중 | 일부 | erp/institutions, eduops/institutions, teacher /teacher/institutions/ 기관 관리, /iam/signup/schools 학교, fnjdev/banks 은행 | 기관 목록이 3곳에 따로, 공용 목록 하나 아님 |
| SY-01-05 | 사업 구분 코드 | 신규 | 일부 | admin /admin/registry/ 사업 원장의 '종류·그룹' 칸(4_데이터) | 국가사업·CX·일반사업 구분 코드인지 확인 안 됨 |
| SY-02-01 | 통합 인물·계정 | 운영 중 | 일부 | 통합 인물 1,620명(4_데이터), erp /erp/iam/people/ 사람 계정 관리, admin /admin/people/ | 레거시 seq와 통합 인물 번호가 함께 쓰임(9_문제점) |
| SY-02-02 | 역할·권한·범위 | 운영 중 | 일부 | admin /admin/grants/ 권한 부여(erp/org/role-grants, 사업장 범위·조직 단위 카드), /admin/teams/permission 앱 권한, capabilities | 권한 체계 3개가 겹침, 사업 단위 범위 없음 |
| SY-03-01 | 변경 기록 | 운영 중 | 일부 | admin /admin/act/ 행위 기록(erp/sys/act events·entities/{v}/history) | 교육운영·모집·수업실행·근태 중심, 결재·지출 변경은 따로(9_문제점) |
| SY-03-02 | 열람·내보내기 기록 | 운영 중 | 신규 |  | 주민번호·서류 '보기(reveal)' 호출은 있으나 열람·내보내기 기록 근거 없음(9_문제점 제안) |
| SY-04-04 | 접근 권한 | 신규 | 일부 | eduops teachers/{v}/rrn/reveal, fnjdev compliance/reveal, fin/cards/{v}/card-no·payout/{v}/account-no 별도 조회, 카드 대외비·열람자 | 항목별 보기 호출만, 민감정보 열람 권한 체계 없음 |
| SY-04-05 | 메신저·첨부 자동 가림 | 일부 | 신규 |  |  |
| SY-04-06 | 공용 계정·비밀값 보관 | 일부 | 신규 |  | dxcheck가 서버에 관리자 계정을 저장해 쓰지만 보관 도구·열람 기록 없음 |
| SY-05-06 | 전자계약 | 일부 | 신규 |  |  |
| SY-05-07 | 연동 허브 | 신규 | 일부 | erp /erp/connections/ 외부 서비스 연결(구글·GitLab·사내지식·AI 앱), erp/iam/connectors | 개인 연결 화면만, 메신저·문자·알림톡 등 연동 전체 상태 한곳 확인 없음 |
| SY-05-09 | 메신저 계정 연결 | 일부 | 운영 중 | 공통 /me/mm-link/confirm, erp/me/mm-link(본인 확인)·iam/mm-link/bulk(관리자 일괄) | 메신저 안 승인 버튼 처리 근거는 없음 |
| SY-06-01 | 서비스 상태 | 운영 중 | 신규 |  |  |
| SY-06-02 | 백업·복구 | 운영 중 | 신규 |  |  |
| SY-06-03 | 장애 대응 | 운영 중 | 신규 |  | 채널톡은 사용자 상담용 |
| SY-09-01 | 엑셀 가져오기 | 신규 | 일부 | 엑셀 가져오기 도구: erp fin/imports(카드사), fnjdev schedule/class/excel(수업 일괄), eduops-teachers/import, camp students/import | 지출결의서·출강내역 과거 엑셀 가져오기 없음 |
| SY-09-02 | 구글 시트·폼 흡수 | 신규 | 일부 | eduops submissions/campaigns/{v}/import-gform(강사 제출서류), classes/{v}/form-sync(수업 폼) | 구글폼 일부만, 찾컨 운영표·수요조사 시트 흡수 없음 |

## 세분류별 판정 근거 (그대로인 것 중 운영 중·일부)
| 코드 | 세분류 | 판정 | 근거 | 메모 |
|---|---|---|---|---|
| FI-05-01 | 지출 수단 | 운영 중 | erp /erp/cards/manage/ 법인카드 관리(erp/fin/cards, card-issuers) — 지출수단 40개·카드사 10곳 |  |
| FI-05-02 | 카드 내역 가져오기·대조 | 운영 중 | erp /erp/expenses/import/·/reconcile/ 카드사 엑셀 가져오기·대조(erp/fin/imports/reconcile·close·rematch) |  |
| FI-05-03 | 영수증 수집 | 운영 중 | erp 내 카드·지출 내역 영수증 OCR+AI(fin/receipts/ocr, ocr/llm), MM 지출 스레드(fin/methods/{id}/mm-thread) |  |
| FI-05-05 | 출장·여비 | 운영 중 | erp /erp/trips/·/erp/trips/new/ 출장 신청·거리 자동·일비표(trips/distance, per-diem-table, months/submit) |  |
| FI-05-06 | 지급·환급 | 운영 중 | erp /erp/payout/ 지급(fin/payout·payout-exclusions), /erp/reimburse/ 환급 계좌(fin/me/reimburse) |  |
| FI-06-03 | 강사료 지급 | 일부 | eduops /eduops/settlement/ 강사비 정산(추가수당·잠금), 강사 계좌(projects/{id}/teachers/{id}/banks), 주민번호 내보내기 | 정산·계좌 확인까지만, 지급 파일 생성·지급 처리 없음 |
| FI-06-04 | 지급 일정·승인 | 일부 | erp /erp/payout/ 지급(결재 끝난 지출·출장비 사람별 모음), 지출결의 설정의 지급일 | 직원 지출·출장비만, 강사료·외주 대금 지급 묶음·승인 없음 |
| FI-07-02 | 집행 현황 | 일부 | erp /erp/project-spend/ 사업비(수행건별 지출 행·영수증·내보내기) | 집행 집계만, 예산 대비·비목 간 전용 없음 |
| HR-01-01 | 조직도 | 운영 중 | admin /admin/org/ 조직 관리(erp/org/units·assignments), 조직도 73명 | 기간별 소속 이력은 확인 안 됨 |
| HR-01-02 | 직무·직책 코드 | 운영 중 | admin /admin/job-codes/ 직무 코드(erp/org/job-codes) | 레거시 직책 17개·부서 30개가 따로 남아 있음 |
| HR-01-03 | 인력 배치 | 운영 중 | admin /admin/people/ 인원 현황, 조직·배치(사업장코드·주/겸직, erp/org/assignments) |  |
| HR-02-01 | 사원 정보 | 운영 중 | admin /admin/people/·/erp/iam/people/ 통합 인물 1,620명(레거시 계정 연결) | 근태·강사관리 레거시 번호와 이중 관리 |
| HR-02-02 | 고용 형태 | 일부 | 4_데이터 조직·배치의 고용 기록(고용번호·법인·근무시간), 레거시 사용자 강사유형 | 정규·기간제·시간제·일용 같은 고용 형태 구분 확인 안 됨 |
| HR-02-03 | 인사 발령 | 일부 | fnj-works /users/resigned/ 퇴사·복직(users/{id}/resign·reinstate·department), erp/org/assignments 배치 | 입사·퇴사·부서 이동만, 승진·겸직 발령 이력 없음 |
| HR-04-01 | 출퇴근 기록 | 운영 중 | fnj-works 근태 앱 4개(본사·항공·과학관·화폐) 출퇴근 기록·대리입력·수정 이력(hr/attendance/report·audit) | 사업장별 앱 4개로 나뉨 |
| HR-04-03 | 연장·야간·휴일 근로 | 일부 | erp /erp/overtime/new/ 야근 사전신청·보고(erp/overtime/pre·report), 결재선 야근 2종 | 실제 출퇴근 대조·시간 확정·수당/대휴 연결 없음 |
| HR-04-04 | 휴가 | 운영 중 | erp /erp/vacation/ 휴가 관리(hr/vacation), fnj-works /users/vacation/ 휴가 신청·승인 | 조회 시점 휴가 0건, 종류 기준표 없음 |
| HR-10-06 | 문서 유형별 결재선 | 일부 | erp /erp/wf-lines/ 결재선 설정 5종(지출·출장·주간보고·야근 사전·야근 보고) | 휴가·근태 수정 결재선 없음, 사업장 기본 결재선 확인 안 됨 |
| SD-06-04 | 계약 원장 | 일부 | admin /admin/registry/ 사업 원장(수행건 11건: 사업·연도·고객·기간·단계·회계코드, API erp/registry/engagements) | 계약 금액·매출 계약 전체 목록 기능 없음. 장기계속 차수 구분 없음 |
| CR-01-01 | 고객 기관 | 일부 | admin /admin/registry/ 사업 원장-고객 33곳(API erp/registry/clients: 번호·이름·상태) | 기관 유형·상세 정보 없음 |
| CR-02-01 | 학교·기관 | 운영 중 | teacher /teacher/institutions/ 기관 관리(지도·좌표·통계) + eduops/institutions | 학교급·특수학교 같은 속성 칸은 확인 안 됨 |
| CR-02-02 | 교육 장소 | 일부 | eduops/institutions(주소→좌표 geocode), erp/institutions/places(출장 목적지) | 장소 유형 구분·주차·교구 수령 장소 칸 없음 |
| CR-02-03 | 학교 기본정보 | 일부 | /iam/signup/schools 학교 검색(강사 가입), teacher 기관 관리 | 학교 코드·교육청·학생 수·도서벽지 등 기본정보 관리 화면 없음 |
| CR-02-05 | 담당교사·행정실 창구 | 일부 | eduops/institutions/{id}/contacts 기관 담당자(코드 기준) | 교사·행정실 구분과 교체 이력 없음 |
| CR-03-04 | 문의·민원 | 일부 | teacher /teacher/company/inquiry/·kiosk-inquiry/·content-inquiry/ 문의 관리 | 조회·삭제 API만 있음. 답변·처리 상태·불만/칭찬 구분 없음 |
| CR-06-01 | 문자·알림톡 | 운영 중 | eduops /eduops/messages/·history/·senders/(뿌리오 문자) + camp /camp/alimtalk/(템플릿·발송·로그) | 교육운영·캠프 앱은 권한 없어 코드 기준 |
| CR-08-02 | 기관별 사업·공고 연결 | 일부 | admin /admin/registry/ 사업 원장 수행건에 고객 지정 | 수행건만 연결됨. 공고·협약 연결 없음 |
| CH-01-04 | 발신 정보 등록 | 일부 | eduops /eduops/messages/senders/ 발신번호, camp/alimtalk/templates | 알림톡 발신 프로필·메일 발신 주소·문구 승인 상태 관리 없음 |
| CH-04-03 | 학습자·학부모 알림 | 일부 | camp /camp/alimtalk/ 보호자 알림톡·수업 발송 현황 | 캠프(SK하이닉스)만 있음. 수료증·설문 링크 안내 없음 |
| CH-06-02 | 발주처 실적 공유 | 일부 | digital-y25 /digital/{yy}/report/ 2025 추진현황보고 | 디지털배움터만 있음. 발주처에 링크·보고서로 보내는 기능 없음 |
| PJ-01-01 | 사업 등록 | 운영 중 | admin /admin/registry/ 사업 원장-사업 35개(종류·약칭·이름 사전 vocab·병합·종료) |  |
| PJ-01-02 | 수행건 | 운영 중 | admin /admin/registry/ 사업 원장-수행건 11건(연도·단계·권역·회계코드, API erp/registry/engagements) |  |
| PJ-01-04 | 시스템 연결표 | 일부 | admin /admin/registry/ 사업 원장 수행건의 회계코드·연결 카드(법인카드) | 메신저 채널·NAS 폴더·외부 시스템 번호 연결 없음 |
| PJ-04-01 | 주간·월간 보고 | 일부 | digital-y25 /digital/{yy}/report/ 2025 추진현황보고 | 디지털배움터만 있음. 사업 공통 주간·월간 보고 없음(erp 주간보고는 개인 업무 보고) |
| PJ-04-02 | 실적 집계 | 일부 | eduops /eduops/kpi/, digital 체험존 통계·QR 출석 기간별 | 교육운영·배움터만 있음. 관람객·운영 일수 등 시설 실적 없음 |
| PJ-07-01 | 사업 KPI | 일부 | eduops /eduops/kpi/ KPI(코드 기준) | 교육운영 사업만 있음. 목표 대비 달성 여부 확인 안 됨 |
| ED-01-01 | 과정 설계 | 운영 중 | eduops /eduops/projects/$id 과정(projects/{v}/courses CRUD)·수업 회차 구조(classes/{v}/sessions/structure) | 운영 형태·트랙 항목은 확인 안 됨 |
| ED-01-02 | 교안 연결 | 운영 중 | lesson /lesson/grants/ 교안 부여(classroom/grants, 출처=수업·회차)·eduops/lessons |  |
| ED-02-02 | 수업 신청 접수 | 일부 | eduops classes/{v}/form-sync 구글폼 응답 수업 동기화(7_외부 연계) | 신청 접수 화면 없음. 구글폼 응답을 가져오는 것뿐 |
| ED-03-01 | 수업 개설 | 운영 중 | eduops /eduops/classes/new 수업 등록(기관·회차·일정·인원), classes API |  |
| ED-03-02 | 일정 변경·취소·확정 | 운영 중 | eduops classes/{v}/status·confirm·cancel·days, /eduops/entries/ 일정·이력 |  |
| ED-04-01 | 회차별 모집 | 운영 중 | teacher /teacher/classes/open/ 수업 신청, staffing me/rounds/{v}/apply·subjects/applications |  |
| ED-04-02 | 배정 확정 | 운영 중 | teacher /teacher/projects/$ps/schedule/confirm 배정 확정(AI 추천), fnjdev/assist·staffing assist-recommend |  |
| ED-04-03 | 대체·예외 처리 | 운영 중 | fnjdev schedule/assign/cancel·direct·off, eduops classes/{v}/teachers·session-split | 결원 자동 대체 흐름은 따로 없음(취소 후 직배정) |
| ED-05-01 | 명단 | 일부 | camp /camp/students/ 학생·보호자(엑셀 가져오기) | 캠프만 있음. 일반 수업 학습자 명부 없음 |
| ED-05-02 | 출결 | 일부 | digital /digital/{yy}/attendance/ QR 출석(배움터), dxcheck 외부 출결 등록 | 배움터 QR 출석만. 일반 수업 전자출결 없음 |
| ED-06-01 | 교실 입장·활동 | 운영 중 | lesson /lesson/runs/ 수업 현황, classroom 앱(class.fnj.works) 참여코드·참여자 |  |
| ED-07-01 | 서류 체크리스트 | 운영 중 | eduops classes/checklist·classes/{v}/checklist 체크리스트 | 마감 자동 계산 여부는 확인 안 됨 |
| ED-07-04 | 출강확인서·출석부·결과보고 | 운영 중 | eduops /eduops/submissions/ 강사 제출서류(캠페인 보드·수락·반려·보완) |  |
| ED-07-05 | 활동사진·증빙 업로드 | 일부 | digital /digital/{yy}/board-gallery/ 사진 업로드(25년만) | 배움터 게시판뿐. 초상권 동의 연결 없음 |
| ED-08-01 | 기자재 신청·회수 | 일부 | digital board-equip·board-return-equip 기자재 신청·회수, eduops classes/{v}/logistics | 배움터 게시판 형태. 교육운영은 물류 기록만 |
| ED-08-02 | 수업별 교구 배정 | 일부 | eduops classes/{v}/logistics 교구재 물류, lesson 에셋 사전 | 교구·장비 원장과 연결 없음 |
| ED-09-01 | 효과성 설문·사전사후 평가 | 일부 | eduops /eduops/feedback/ 디지털새싹 피드백 | 디지털새싹만. 사전·사후 비교 없음 |
| ED-10-01 | 캠프 운영 | 운영 중 | camp 전 메뉴(기수·프로그램·반·학생·보호자·알림톡) | SK하이닉스 캠프 전용 |
| ED-10-02 | 거점·체험존 | 운영 중 | digital /digital/{yy}/board-zone/ 체험존 관리·통계(기간별) | 디지털배움터 전용 |
| ED-11-02 | 출결 대리 입력 | 운영 중 | dxcheck /dxcheck/ 출결 자동화(preview·run) | 발주처 허용 여부 확인 필요(9_문제점) |
| ED-11-03 | 공공 현황 수집 | 운영 중 | digital /digital/{yy}/report/ 추진현황보고, board-zone/stats, qrcheck/daily | 보고 화면은 25년만 |
| TP-01-01 | 강사 등록·가입 | 운영 중 | eduops /eduops/people/ 명부(가입 전 등록·가져오기), 강사 가입(/iam/signup/schools), teacher /teacher/user-assign-total/ |  |
| TP-01-02 | 강사 유형 | 운영 중 | 레거시 사용자 '강사유형'(4_데이터), staffing 자리(주강·보조·현장) | 서포터즈·도슨트 등 유형 목록은 확인 안 됨 |
| TP-02-02 | 승인 | 운영 중 | teacher /teacher/user-assign-total/ 강사 승인(fnjdev/teacher/{v}/state·approval-summary) |  |
| TP-03-02 | 범죄경력 조회 | 일부 | teacher compliance 서류 검수 틀(compliance/{v}/verify·reject) | 범죄경력 조회 전용 항목·절차 확인 안 됨 |
| TP-03-04 | 서류 메일 자동 수신·도착 집계 | 일부 | eduops submissions 캠페인 보드(도착 현황)·import-gform 구글폼 응답 연결 | 메일 자동 수신 없음 |
| TP-04-01 | 출강 이력 | 운영 중 | teacher /teacher/teachers/$seq/history 강사 이력, school-visits, eduops projects/{v}/teachers/{v}/classes |  |
| TP-05-02 | 퇴직·제외 강사 | 운영 중 | teacher /teacher/retire/ 퇴직 강사, fnjdev teacher/{v}/state |  |
| TP-07-01 | 강사비 기준 | 일부 | eduops /eduops/settlement/ 강사비·추가수당 | 차시 단가·역할별 기준표 관리 화면 확인 안 됨 |
| TP-07-03 | 원천징수·지급 | 일부 | eduops 정산 시 계좌·주민번호 확인(projects/{v}/teachers/{v}/banks·rrn) | 원천징수 계산·재무 지급 연결 없음(erp 지급은 지출·출장만) |
| TP-08-01 | 내 수업·교안·일정 | 운영 중 | teacher /teacher/my-classes/·/teacher/my-lessons/·schedule/mine |  |
| TP-08-02 | 공지·소통 게시판 | 운영 중 | teacher /teacher/boards/ 전체공지·/teacher/op-coop/ 소통게시판 |  |
| TP-08-03 | 문의 | 운영 중 | teacher /teacher/company/inquiry/ 문의 관리, 채널톡 상담 |  |
| PD-05-01 | 출고·배송 | 일부 | digital-y25 /digital/{yy}/board-equip/ 기자재 신청(수량·배송지·기간), eduops API /admin/eduops/classes/{v}/logistics 교구재 물류 | 게시판식 신청과 수업별 물류 기록뿐. 출고·배송 추적 없음, 디지털배움터·교육운영에 나뉨 |
| PD-05-02 | 회수·반납 | 일부 | digital-y25 /digital/{yy}/board-return-equip/ 기자재 회수 | 디지털배움터 게시판식 회수 신청만. 반납 확인·착불 처리 없음 |
| PD-05-03 | 이동 일정 | 일부 | eduops /eduops/entries/ 일정(차량 제안), API /admin/eduops/calendar-entries/vehicle-suggestions, /classes/{v}/logistics | 교육운영 수업 일정에 배차·물류만 붙음. 교구 이동 일정 자체 관리 없음 |
| PD-08-02 | AS 접수·처리 | 일부 | teacher /teacher/company/kiosk-inquiry/ 키오스크 문의, API /admin/fnjdev/company/{v} | 키오스크 문의 접수·조회·삭제만. AS 처리 단계·이력 없음 |
| GW-01-01 | 결재함·결재선 | 운영 중 | erp /erp/approvals/ 결재함(승인·반려·회수·일괄) + /erp/wf-lines/ 결재선 설정(5종, erp/wf/settings) |  |
| GW-01-02 | 문서 판·첨부 | 운영 중 | erp 결재 문서 '차수'(4_데이터) + /erp/approvals/$docId/edit + erp/attachments(첨부 올리기·내려받기) |  |
| GW-03-01 | 문서대장 | 일부 | erp /erp/documents/ 문서대장(erp/docs/registry), 문서번호(4_데이터) | 보존 연한 관리 없음, 결재 종류 4가지만 등록 |
| GW-05-01 | 주간 보고 작성 | 운영 중 | erp /erp/weekly/ 주간업무보고서(요일 칸·제출·ai-draft·refine) | AI 초안은 파일럿 |
| GW-05-02 | 제출 현황·피드백 | 운영 중 | erp weekly/status + /erp/expenses/status/ 월별 서류 제출 현황(제출률), 결재(팀장 확인→부서장 승인) |  |
| GW-06-02 | 사업·현장 게시판 | 일부 | digital 게시판 9종(/digital/{yy}/board-*), teacher /teacher/projects/$ps/notice/·/teacher/op-coop/ | 앱·연도별로 따로, 공통 게시판(사업·종류 구분) 없음 |
| GW-07-01 | 알림함 | 운영 중 | erp /erp/notifications/ 알림(erp/ntf/me, 읽음·모두 읽음·안 읽은 수) | 결재·지출 알림 중심 |
| GW-07-03 | 수신 설정 | 운영 중 | erp /erp/notifications/settings/ 알림 설정(ntf/me/preferences), 공통 /settings/notifications |  |
| KM-01-01 | 교안 | 운영 중 | lesson /lesson/lessons/ 교안(초안·발행·버전·보관) |  |
| KM-01-02 | 에셋·테마 | 운영 중 | lesson /lesson/assets/ 에셋 사전·/lesson/themes/ 테마 |  |
| KM-01-03 | 교재·활동지·평가 문항 | 일부 | digital /digital/{yy}/board-pds/ 교안 및 양식 게시판 | 배움터 파일 게시판뿐. 활동지·평가 문항 관리 없음 |
| AI-01-03 | 현장 대시보드 | 일부 | digital /digital/{yy}/board-zone/stats 체험존 통계(+기간별), camp /camp/dashboard/ 운영 대시보드, lesson /lesson/runs/ 수업 현황 | 배움터·캠프별 따로, 관람객·교육 인원 통합 현장 대시보드 없음 |
| AI-03-01 | 영수증 인식 | 운영 중 | erp 영수증 OCR+AI 보완(fin/receipts/ocr, ocr/llm), MM 지출 스레드 영수증 인식(8_AI 기능) |  |
| AI-03-02 | 주간보고 초안 | 운영 중 | erp /erp/weekly/ AI 초안(weekly/{v}/ai-draft·refine·suggestions) | 파일럿 |
| AI-03-03 | 강사 추천 | 운영 중 | teacher /teacher/projects/$ps/schedule/confirm(fnjdev/assist/recommend·score), staffing assist-recommend·assist-score |  |
| AI-03-05 | 말로 검색 | 일부 | ERP MCP·사내지식 MCP(8_AI 기능, erp-mcp.fnj.works·kb.fnj.works) | 외부 AI 앱에서만 가능, ERP 화면 안 자연어 검색 없음 |
| AI-05-01 | ERP 연결 | 운영 중 | ERP MCP(erp-mcp.fnj.works/mcp, erp-app manifest), /me/agent-device/confirm(erp/me/agent-apps) | 제공 도구 범위는 자료상 '추정' |
| AI-05-02 | 사내지식 연결 | 운영 중 | 사내지식 MCP(kb.fnj.works/mcp), /me/kb-link/ 사내지식 연결, admin /admin/kb/ 사람별 권한 |  |
| AI-05-04 | AI 창구 기능 목록·권한 범위 | 일부 | admin /admin/kb/ 사람별 사내지식 권한(일반권한·등급·행동, erp/kb/people/{v}/actions) | ERP MCP 기능 목록·역할별 범위, 쓰기 '계획→승인→적용' 없음 |
| SY-02-03 | 포털 사용자 | 운영 중 | teacher 강사 포털(가입·승인·/teacher/onboarding/), 워크숍 외부 참가자 /workshop/gh-2026/login·otp | 고객 포털 없음(확장 범위) |
| SY-02-04 | 로그인 보안 | 일부 | 공통 /me/devices/ 내 로그인 기기(auth/session/sessions 조회·끊기), 워크숍 OTP | 직원 로그인 2단계 인증 근거 없음 |
| SY-02-05 | 필수 항목 완료율 | 일부 | erp/org/me/emergency-contact, erp/iam/me/signature·people/{v}/signatures, mm-link/candidates, 강사 /teacher/compliance-queue/ | 항목별 등록만, 사람별 완료율 확인 화면 없음 |
| SY-02-06 | 단일 로그인 | 일부 | 프로젝트 홈 /default/ 한 로그인으로 Campus 전 앱 진입, /erp/connections/ 구글·GitLab 계정 연결 | 메신저·GitLab·교안 단일 로그인 아님(계정 연결만) |
| SY-05-01 | 메신저 | 운영 중 | Mattermost: erp/me/mm-link·iam/mm-link, 결재·지출 DM, fin/methods/{v}/mm-thread 지출 스레드(7_외부 연계) |  |
| SY-05-02 | 구글 워크스페이스 | 운영 중 | erp/me/connections/google, eduops calendar-preview/resync(캘린더 일정 생성), classes/{v}/form-sync·submissions import-gform(구글폼) |  |
| SY-05-03 | 문자·알림톡·지도 | 운영 중 | eduops /eduops/messages/ 뿌리오 문자(messages/send·senders), camp /camp/alimtalk/ 카카오 알림톡, 카카오 지도(institution/geocode·teacher/nearby) | 알림톡은 캠프만 |
| SY-05-04 | 금융 | 일부 | erp /erp/expenses/import/ 카드사 엑셀 가져오기(fin/imports, 7_외부 연계) | 파일 올리기만, 은행 연동 없음 |
| SY-07-01 | 앱·메뉴 관리 | 운영 중 | admin /admin/teams/manage 앱 카드 관리(team-project 생성·수정·삭제), /default/ 프로젝트 홈 |  |
| SY-07-03 | 사용 안내 | 운영 중 | 공통 /help-center/ 사용안내, 채널톡 상담(auth/channel-member-hash) |  |
