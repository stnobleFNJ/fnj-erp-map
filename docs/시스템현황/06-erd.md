# 전체 시스템 ERD — 분류표 기준 (개발자용)

> 만든 날 2026-12-20 · `python scripts/build_erd.py` 가 만든다(손으로 고치지 않는다). 화면으로 보려면 [erd.html](erd.html).
>
> **기준**: 개발은 분류표의 **대분류 › 중분류(모듈)** 단위로 한다. 그래서 운영 시스템의 표를 모듈에 배정해 대분류마다 ERD 를 그렸다. 배정은 [erd-분류배정.csv](erd-분류배정.csv)(초안, 개발 담당이 확인해 고친다).
>
> **근거**: 운영 PG [02-schema-pg.md](02-schema-pg.md)(카탈로그 실측 2026-12-18T01:49:12Z, PK·FK 포함) · 레거시 [03-schema-legacy.md](03-schema-legacy.md)(nest TypeORM 엔티티, **DB 실측 아님**) · 분류표 `data/01_대분류.csv`·`02_중분류.csv`.

## 읽는 법

| 표시 | 뜻 | 확실한 정도 |
|---|---|---|
| 엔티티 이름 `HR_04__hr__FNJ_HR_attendance` | `중분류 코드__스키마__표`. 레거시는 `중분류__L_표` | 배정은 초안 |
| 실선 `--` | **FK** (DB 제약) · 레거시는 TypeORM 관계 선언 | 실측 · 코드 기준 |
| 점선 `..` | **값 참조**: FK 없이 같은 값으로 잇는 칸(칸 이름 규칙) | **추정** |
| `PK` `FK` | 칸은 키와 연결에 쓰는 것만 적었다(사내지식 다이어그램 표준) | |
| `"★마스터 키 M03 …"` | **마스터 표**의 키: 이 표가 우리 마스터·공통코드의 원장(사전)이고 이 칸이 코드 값이다 | 사람이 판단(code_links.py) |
| `"코드 M03 …"` | **마스터·공통코드 칸**: 우리 코드 값을 담는 칸. 키가 아니어도 반드시 적는다. `후보` 는 쪼갬이 달라 확인 필요, `키 참조` 는 마스터 표를 FK·값 참조로 가리키는 칸 | 사람이 판단(code_links.py) · 키 참조는 FK 에서 |

## 숫자

| 항목 | 값 |
|---|---|
| 운영 PG 표 (표·뷰 221개 중 이관용·뷰 뺌, 02 문서 합계 221) | 209 |
| 레거시 엔티티 | 108 |
| 모듈에 배정한 표 / 못 한 표 | 317 / 0 |
| 표가 있는 모듈 / 분류표 중분류 | 53 / 158 |
| FK · 값 참조(추정) · 레거시 관계 | 248 · 138 · 32 |
| 마스터 표 · 마스터·공통코드 칸 · 쓰이는 코드 | 17 · 125 · 63 |
| 02 문서 3절(스키마 사이 FK)과 대조 | 일치 |

## 1. 분류 지도 — 대분류 사이 연결

모듈을 만들 때 다른 대분류의 어느 표에 기대는지 보여 준다. 굵은 실선 = FK·레거시 관계, 점선 = 값 참조(추정). 같은 대분류 안 연결은 뺐다.

```mermaid
flowchart LR
  subgraph A0["경영지원"]
    MG["MG 경영관리<br/>표 1"]
    FI["FI 재무회계<br/>표 20"]
    HR["HR 인사노무<br/>표 23"]
    GA["GA 총무구매<br/>표 0"]
  end
  subgraph A1["영업·고객"]
    SD["SD 영업수주<br/>표 2"]
    CR["CR 고객·대외협력<br/>표 17"]
    CH["CH 채널·대외 발신<br/>표 0"]
  end
  subgraph A2["사업수행"]
    PJ["PJ 사업관리<br/>표 9"]
    ED["ED 교육운영<br/>표 86"]
    TP["TP 강사·인력풀<br/>표 20"]
    CX["CX CX·시설운영<br/>표 6"]
    PD["PD 제품·교구·장비·물류<br/>표 11"]
    DV["DV 개발·제작<br/>표 11"]
    RD["RD R&D·정부과제<br/>표 0"]
    SV["SV 사회적가치<br/>표 0"]
  end
  subgraph A3["협업·지식"]
    GW["GW 전자결재·협업<br/>표 39"]
    KM["KM 지식·콘텐츠 자산<br/>표 4"]
  end
  subgraph A4["공통 기반"]
    AI["AI 데이터·AI<br/>표 20"]
    SY["SY 시스템·기준정보<br/>표 48"]
  end
  AI -.->|2| HR
  AI -.->|10| SY
  ED ==>|5| PJ
  ED ==>|22| SY
  ED -.->|18| SY
  FI ==>|4| GW
  FI ==>|1| MG
  FI -.->|4| PJ
  FI ==>|1| SD
  FI -.->|21| SY
  GW ==>|5| HR
  GW ==>|1| MG
  GW -.->|1| PJ
  GW -.->|19| SY
  HR ==>|7| GW
  HR ==>|2| MG
  HR ==>|1| SD
  HR ==>|1| SY
  HR -.->|9| SY
  KM ==>|2| ED
  KM -.->|1| HR
  KM -.->|1| SY
  PD ==>|1| ED
  PD ==>|1| SY
  PJ ==>|1| HR
  PJ -.->|6| SY
  PJ ==>|1| TP
  SD ==>|1| HR
  SY ==>|5| ED
  SY ==>|7| HR
  SY -.->|5| HR
  SY ==>|1| PJ
  TP ==>|2| CR
  TP ==>|2| PJ
  TP -.->|1| PJ
  TP ==>|9| SY
  TP -.->|14| SY
```

| 대분류 | 모듈(중분류) | 표가 있는 모듈 | 새 시스템 표 | 레거시 표 | 다른 대분류로 나가는 연결 | 들어오는 연결 |
|---|---|---|---|---|---|---|
| **MG** 경영관리 | 7 | 1 | 1 | 0 |  | 4 |
| **FI** 재무회계 | 9 | 3 | 19 | 1 | 31 |  |
| **HR** 인사노무 | 10 | 5 | 18 | 5 | 20 | 22 |
| **GA** 총무구매 | 5 | 0 | 0 | 0 |  |  |
| **SD** 영업수주 | 10 | 1 | 0 | 2 | 1 | 2 |
| **CR** 고객·대외협력 | 8 | 4 | 8 | 9 |  | 2 |
| **CH** 채널·대외 발신 | 7 | 0 | 0 | 0 |  |  |
| **PJ** 사업관리 | 10 | 2 | 7 | 2 | 8 | 14 |
| **ED** 교육운영 | 14 | 12 | 51 | 35 | 45 | 8 |
| **TP** 강사·인력풀 | 9 | 6 | 16 | 4 | 28 | 1 |
| **CX** CX·시설운영 | 10 | 1 | 6 | 0 |  |  |
| **PD** 제품·교구·장비·물류 | 11 | 2 | 1 | 10 | 2 |  |
| **DV** 개발·제작 | 9 | 1 | 0 | 11 |  |  |
| **RD** R&D·정부과제 | 6 | 0 | 0 | 0 |  |  |
| **SV** 사회적가치 | 5 | 0 | 0 | 0 |  |  |
| **GW** 전자결재·협업 | 7 | 5 | 21 | 18 | 26 | 11 |
| **KM** 지식·콘텐츠 자산 | 6 | 2 | 1 | 3 | 4 |  |
| **AI** 데이터·AI | 6 | 1 | 20 | 0 | 12 |  |
| **SY** 시스템·기준정보 | 9 | 7 | 40 | 8 | 18 | 131 |

### 대분류별 마스터·공통코드

그 대분류의 표가 담거나 가리키는 우리 코드. ★ 원장 = 그 코드의 마스터 표가 이 대분류에 있음, 값 = 코드 값을 칸에 담음, 키 참조 = 마스터 표를 FK·값 참조로 가리킴, 후보 = 쪼갬이 달라 확인 필요. 코드별 칸은 4절.

| 대분류 | ★ 원장 | 값 | 키 참조 | 후보 |
|---|---|---|---|---|
| **MG** 경영관리 | 법인 `M01` | — | — | — |
| **FI** 재무회계 | 계정과목 `M08`, 지출수단 `M12` | 은행 코드 `BANK_CODE`, 지출 증빙 종류 `PROOF_TYPE` | 법인 `M01` | 신청 상태 `REQUEST_STATUS` |
| **HR** 인사노무 | 근태·휴가 `C12`, 사업장 `M02`, 조직·직무·직책 `M03` | 고용·지급 구분 `C10`, 월 마감 상태 `CLOSE_STATUS`, 가족 관계 `FAMILY_RELATION`, 사업장 날 구분 · 공휴일 여부 `HOLIDAY_YN`, 연장·휴일근로 구분 `OVERTIME_TYPE`, 신청 상태 `REQUEST_STATUS` | 법인 `M01` | 지역·권역 `C05`, 재직 상태 `C11`, 사람 `M04`, 연장근로 사후 확인 `OVERTIME_CHECK`, 퇴사 사유 `RESIGN_REASON`, 시·도 `SIDO`, 개관 여부 `SITE_OPEN_TYPE`, 강사 상태 `TEACHER_STATUS` |
| **CR** 고객·대외협력 | 상담 유형 `CONSULT_TYPE`, 기관 `M06` | 시·도 `SIDO` | — | 기관 유형 `C04`, 교육 대상 `C06`, 상담 결과 `CONSULT_RESULT`, 발신 채널 `SEND_CHANNEL` |
| **PJ** 사업관리 | — | 수행건 단계 `C03`, 사업·수행건 `M05`, 매출 계약 `M09`, 영업 단계 `SALES_STAGE` | 사업장 `M02` | 지역·권역 `C05`, 문서 종류 `C14`, 기관 `M06` |
| **ED** 교육운영 | — | 수업 배정 상태 `ASSIGN_STATUS`, 교육 대상 `C06`, 교육 방식·운영 형태 `C07`, 강사 역할·자격 `C09`, 수업 편성 상태 `CLASS_PLAN_STATUS`, 수업 실행 상태 `CLASS_STATUS`, 기관 `M06` | — | 지역·권역 `C05`, 수업 신청 처리 상태 `CLASS_REQUEST_STATUS`, 가족 관계 `FAMILY_RELATION`, 성별 `GENDER`, 보조사업 비목 `GRANT_EXPENSE_ITEM`, 노무비 구분 `LABOR_COST_TYPE`, 학습자 출결 `LEARNER_ATTENDANCE`, 교육 프로그램 `M10`, 시·도 `SIDO` |
| **TP** 강사·인력풀 | — | 은행 코드 `BANK_CODE`, 강사 역할·자격 `C09`, 강사 제출서류 검수 `DOC_CHECK_RESULT`, 교육 프로그램 `M10`, 강사 상태 `TEACHER_STATUS` | 기관 `M06` | 기관 유형 `C04`, 정보 등급·보호 속성 `C15`, 사업·수행건 `M05` |
| **CX** CX·시설운영 | — | 성별 `GENDER` | — | 사업장 `M02` |
| **DV** 개발·제작 | — | — | — | 성별 `GENDER` |
| **GW** 전자결재·협업 | — | 결재 상태 `C13`, 문서 종류 `C14`, 서류 보존 기간 `RETENTION_PERIOD`, 발신 채널 `SEND_CHANNEL` | 법인 `M01`, 사업장 `M02`, 조직·직무·직책 `M03` | AI 요청 상태 `AI_REQUEST_STATUS` |
| **SY** 시스템·기준정보 | 휴직 종류 `ABSENCE_TYPE`, ERP 근태 대상 `ATTEND_SCOPE`, 은행 코드 `BANK_CODE`, 고용·지급 구분 `C10`, 재직 상태 `C11`, 근태·휴가 `C12`, 결재 상태 `C13`, 근태 검증 등급 `CHECK_SEVERITY`, 월 마감 상태 `CLOSE_STATUS`, 보상 방식 `COMPENSATION_TYPE`, 겸직 여부 `DUAL_JOB`, 사업장 날 구분 · 공휴일 여부 `HOLIDAY_YN`, 인사 발령·변동 종류 `HR_CHANGE_TYPE`, 4대보험 적용 판정 `INSURANCE_COVERAGE`, 사업장 `M02`, 조직·직무·직책 `M03`, 사람 `M04`, 연장근로 사후 확인 `OVERTIME_CHECK`, 연장·휴일근로 구분 `OVERTIME_TYPE`, 급여 기준 항목 `PAY_ITEM`, 퇴사 사유 `RESIGN_REASON`, 개관 여부 `SITE_OPEN_TYPE`, 근무 사유 `WORK_REASON`, 화폐박물관 근무조 `WORK_SHIFT`, 역할·권한 범위 `X04` | 로그인 계정 상태 `ACCOUNT_STATUS`, 전자서명 상태 `ESIGN_STATUS`, 시·도 `SIDO` | — | 교육 대상 `C06`, 포털 사용자 상태 `PORTAL_USER_STATUS` |

## 2. 모듈별 표 배정

분류표의 중분류 하나가 개발 모듈 하나다. **현재 ERP** 는 분류표 Q열 값이고, 표 배정과 어긋나면 ⚠ 를 붙였다.

- ⚠ 표 있음: 분류표는 `없음` 인데 운영 시스템에 표가 있다(분류표나 배정을 고칠 후보)
- ⚠ 표 없음: 분류표는 `있음`·`일부` 인데 배정된 표가 없다(다른 시스템·엑셀에 있거나 배정이 빠짐)

### MG 경영관리

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| MG-01 | 경영계획·예산 | 없음 | 2단계 핵심 | — | — |
| MG-02 | 성과관리 | 없음 | 2단계 핵심 | — | — |
| MG-03 | 경영 의사결정 | 없음 | 2단계 핵심 | — | — |
| MG-04 | 법인·지배구조 | 없음 ⚠ 표 있음 | 3단계 확장 | `org.FNJ_ORG_legal_entity` | — |
| MG-05 | 계열 법인 관리 | 없음 | 3단계 확장 | — | — |
| MG-06 | 법무·사규·리스크 | 없음 | 2단계 핵심 | — | — |
| MG-07 | 인증·수상·지식재산 | 없음 | 2단계 핵심 | — | — |

### FI 재무회계

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| FI-01 | 회계·결산 | 없음 ⚠ 표 있음 | 2단계 핵심 | `fin.FNJ_FIN_account`, `fin.FNJ_FIN_purpose` | — |
| FI-02 | 세무 | 없음 | 2단계 핵심 | — | — |
| FI-03 | 자금 | 없음 | 2단계 핵심 | — | — |
| FI-04 | 매출·채권 | 없음 | 2단계 핵심 | — | — |
| FI-05 | 지출·법인카드·출장 | 있음 | 1단계 통합 | `fin.FNJ_FIN_card_issuer`, `fin.FNJ_FIN_card_txn`, `fin.FNJ_FIN_expense_bundle`, `fin.FNJ_FIN_expense_item`, `fin.FNJ_FIN_import_batch`, `fin.FNJ_FIN_job_run`, `fin.FNJ_FIN_mm_post`, `fin.FNJ_FIN_mm_post_file`, `fin.FNJ_FIN_mm_thread`, `fin.FNJ_FIN_no_use`, `fin.FNJ_FIN_payment_method`, `fin.FNJ_FIN_payment_method_member`, `fin.FNJ_FIN_payout_exclusion`, `fin.FNJ_FIN_person_no_use`, `fin.FNJ_FIN_setting`, `fin.FNJ_FIN_trip_item` | `ExpenseItem` |
| FI-06 | 채무·지급 | 일부 | 2단계 핵심 | `fin.FNJ_FIN_bank_change` | — |
| FI-07 | 사업 원가·손익 | 일부 ⚠ 표 없음 | 2단계 핵심 | — | — |
| FI-08 | 정부지원금·보조금 | 없음 | 2단계 핵심 | — | — |
| FI-09 | 고정자산 | 없음 | 2단계 핵심 | — | — |

### HR 인사노무

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| HR-01 | 조직·직무 | 있음 | 1단계 통합 | `org.FNJ_ORG_assignment`, `org.FNJ_ORG_job_code`, `org.FNJ_ORG_site`, `org.FNJ_ORG_unit`, `org.FNJ_ORG_unit_change` | `FNJ_TEAM_Department`, `Position` |
| HR-02 | 인사 기록 | 있음 | 1단계 통합 | `hr.FNJ_HR_emergency_contact`, `org.FNJ_ORG_employment`, `org.FNJ_ORG_employment_change` | `FNJ_teacher` |
| HR-03 | 채용 | 없음 | 2단계 핵심 | — | — |
| HR-04 | 근태·휴가 | 없음 ⚠ 표 있음 | 1단계 통합 | `hr.FNJ_HR_adjustment`, `hr.FNJ_HR_attendance`, `hr.FNJ_HR_attendance_audit`, `hr.FNJ_HR_month_close`, `hr.FNJ_HR_month_close_item`, `hr.FNJ_HR_overtime`, `hr.FNJ_HR_sync_intent` | `FNJ_employee_attendance` |
| HR-05 | 급여·보험 | 없음 | 2단계 핵심 | — | — |
| HR-06 | 평가·보상·복리 | 없음 | 3단계 확장 | — | — |
| HR-07 | 교육·역량개발 | 없음 | 2단계 핵심 | — | — |
| HR-08 | 노무·안전보건 | 없음 | 2단계 핵심 | — | — |
| HR-09 | 휴가·연차 원장 | 없음 ⚠ 표 있음 | 1단계 통합 | `hr.FNJ_HR_vacation`, `hr.FNJ_HR_vacation_type` | `VacationInfo` |
| HR-10 | 근태 규칙표 | 없음 ⚠ 표 있음 | 1단계 통합 | `hr.FNJ_HR_holiday` | — |

### GA 총무구매

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| GA-01 | 구매 | 없음 | 2단계 핵심 | — | — |
| GA-02 | 외주·매입 계약 | 없음 | 2단계 핵심 | — | — |
| GA-03 | 사무 자산 | 없음 | 2단계 핵심 | — | — |
| GA-04 | 시설·일반 총무 | 없음 | 3단계 확장 | — | — |
| GA-05 | 법인 서류·보험 | 없음 | 1단계 통합 | — | — |

### SD 영업수주

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| SD-01 | 사업 기회 | 없음 | 2단계 핵심 | — | — |
| SD-02 | 참여 검토 | 없음 | 2단계 핵심 | — | — |
| SD-03 | 제안 준비 | 없음 ⚠ 표 있음 | 2단계 핵심 | — | `Proposal`, `ProposalAttachment` |
| SD-04 | 가격·투찰 | 없음 | 2단계 핵심 | — | — |
| SD-05 | 결과·사후 관리 | 없음 | 2단계 핵심 | — | — |
| SD-06 | 계약 체결 | 있음 ⚠ 표 없음 | 2단계 핵심 | — | — |
| SD-07 | 수주 현황·예측 | 없음 | 2단계 핵심 | — | — |
| SD-08 | 입찰 자격 관리 | 없음 | 2단계 핵심 | — | — |
| SD-09 | 마케팅·홍보 | 없음 | 3단계 확장 | — | — |
| SD-10 | 민간 영업 | 없음 | 2단계 핵심 | — | — |

### CR 고객·대외협력

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| CR-01 | 고객 기관 | 일부 | 2단계 핵심 | `ins.FNJ_INS_agency_master` | `FNJ_institution` |
| CR-02 | 학교·교육 장소 | 일부 | 1단계 통합 | `eduops.FNJ_EDU_institution_contact`, `ins.FNJ_INS_school_master` | — |
| CR-03 | 상담·VOC | 없음 ⚠ 표 있음 | 1단계 통합 | `consult.FNJ_CST_command_log`, `consult.FNJ_CST_customer_link`, `consult.FNJ_CST_program`, `consult.FNJ_CST_session`, `consult.FNJ_CST_summary_job` | `FNJ_content_inquiry`, `FNJ_inquiry`, `FNJ_kiosk_inquiry` |
| CR-04 | 협력사·파트너 | 없음 | 2단계 핵심 | — | — |
| CR-05 | 협약·산학협력 | 없음 | 2단계 핵심 | — | — |
| CR-06 | 발송·소통 | 없음 ⚠ 표 있음 | 1단계 통합 | — | `FNJ_MSG_Send`, `FNJ_MSG_SendTarget`, `FNJ_MSG_Sender`, `FNJ_camp_send_log`, `FNJ_camp_send_summary` |
| CR-07 | 정부부처 | 없음 | 2단계 핵심 | — | — |
| CR-08 | 공공기관(전담·위탁기관) | 없음 | 1단계 통합 | — | — |

### CH 채널·대외 발신

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| CH-01 | 발신 채널·계정 | 없음 | 1단계 통합 | — | — |
| CH-02 | 공개 데이터·게시 승인 | 없음 | 1단계 통합 | — | — |
| CH-03 | 홍보 발행 | 없음 | 2단계 핵심 | — | — |
| CH-04 | 고객 알림(노티) | 없음 | 1단계 통합 | — | — |
| CH-05 | 외부 게시·연동 | 없음 | 2단계 핵심 | — | — |
| CH-06 | 기관 공유·성과 확산 | 없음 | 2단계 핵심 | — | — |
| CH-07 | 채널 성과 | 없음 | 2단계 핵심 | — | — |

### PJ 사업관리

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| PJ-01 | 사업 원장 | 있음 | 1단계 통합 | `eduops.FNJ_EDU_project`, `org.FNJ_ORG_site_engagement`, `registry.FNJ_REG_contribution`, `registry.FNJ_REG_engagement`, `registry.FNJ_REG_entity`, `registry.FNJ_REG_entity_name`, `registry.FNJ_REG_entity_relation` | `FNJ_project_info` |
| PJ-02 | 착수·계획 | 없음 | 2단계 핵심 | — | — |
| PJ-03 | 예산·집행 | 없음 | 2단계 핵심 | — | — |
| PJ-04 | 진척·보고 | 일부 | 2단계 핵심 | — | `25DB_report` |
| PJ-05 | 과업·산출물 | 없음 | 2단계 핵심 | — | — |
| PJ-06 | 기성·정산·준공 | 없음 | 2단계 핵심 | — | — |
| PJ-07 | 성과·결과 | 없음 | 2단계 핵심 | — | — |
| PJ-08 | 이슈·변경 | 없음 | 2단계 핵심 | — | — |
| PJ-09 | 공공사업 점검·감사 | 없음 | 2단계 핵심 | — | — |
| PJ-10 | 담당 변경·인수인계 | 없음 | 1단계 통합 | — | — |

### ED 교육운영

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| ED-01 | 과정·프로그램 | 있음·AI창구 | 1단계 통합 | `eduops.FNJ_EDU_course` | — |
| ED-02 | 수요·신청 | 없음 ⚠ 표 있음 | 2단계 핵심 | `eduops.FNJ_EDU_form_response` | `temp_gh2026_application`, `temp_gh2026_class`, `temp_gh2026_teacher` |
| ED-03 | 수업 편성 | 있음·AI창구 | 1단계 통합 | `eduops.FNJ_EDU_calendar_entry`, `eduops.FNJ_EDU_calendar_entry_history`, `eduops.FNJ_EDU_calendar_group`, `eduops.FNJ_EDU_calendar_group_history`, `eduops.FNJ_EDU_class`, `eduops.FNJ_EDU_class_day`, `eduops.FNJ_EDU_class_day_history`, `eduops.FNJ_EDU_class_lesson_sync`, `eduops.FNJ_EDU_class_session` | `24DB_board_zone`, `24DB_board_zone_log`, `25DB_board_zone`, `25DB_board_zone_log`, `FNJ_class` |
| ED-04 | 강사 배정 | 있음·AI창구 | 1단계 통합 | `eduops.FNJ_EDU_staff`, `staffing.FNJ_STF_application`, `staffing.FNJ_STF_assignment`, `staffing.FNJ_STF_mode_history`, `staffing.FNJ_STF_mode_state`, `staffing.FNJ_STF_role`, `staffing.FNJ_STF_round`, `staffing.FNJ_STF_seat`, `staffing.FNJ_STF_unit_exception` | `FNJ_teacher_assignment` |
| ED-05 | 학습자·출결 | 일부 | 1단계 통합 | — | `24DB_qrcheck`, `25DB_qrcheck`, `FNJ_camp_attendance`, `FNJ_camp_guardian`, `FNJ_camp_program_attendance`, `FNJ_camp_student` |
| ED-06 | 수업 실행 | 없음 ⚠ 표 있음 | 1단계 통합 | `classroom.artifact`, `classroom.class_grant`, `classroom.class_room`, `classroom.class_run`, `classroom.conn_log`, `classroom.event`, `classroom.filter_hit`, `classroom.gen`, `classroom.join_window`, `classroom.participant`, `classroom.request`, `classroom.room_event`, `classroom.room_member`, `classroom.round`, `classroom.submission` | `FNJ_camp_artifact_token`, `FNJ_camp_gen_artifact`, `FNJ_camp_print_log`, `FNJ_camp_robot`, `FNJ_camp_robot_image`, `FNJ_camp_submission` |
| ED-07 | 현장 서류 | 있음 | 1단계 통합 | — | `24DB_board_certi`, `25DB_board_certi` |
| ED-08 | 교구·기자재 | 일부 | 1단계 통합 | — | `24DB_board_equip`, `24DB_board_equip_reply`, `24DB_board_return_equip`, `24DB_board_return_equip_reply`, `25DB_board_equip`, `25DB_board_equip_reply`, `25DB_board_return_equip`, `25DB_board_return_equip_reply` |
| ED-09 | 성과·만족도 | 없음 ⚠ 표 있음 | 2단계 핵심 | `survey.answer`, `survey.campaign`, `survey.campaign_subject`, `survey.form`, `survey.form_revision`, `survey.request`, `survey.response` | — |
| ED-10 | 운영 형태별 기능 | 일부 ⚠ 표 없음 | 1단계 통합 | — | — |
| ED-11 | 외부 시스템 보고 | 없음 ⚠ 표 있음 | 1단계 통합 | `dxcheck.FNJ_DXCHECK_event_claim`, `dxcheck.FNJ_DXCHECK_roster`, `dxcheck.FNJ_DXCHECK_run`, `dxcheck.FNJ_DXCHECK_schedule`, `dxcheck.FNJ_DXCHECK_target_attempt` | — |
| ED-12 | 기업·개인 교육 수납 | 없음 | 2단계 핵심 | — | — |
| ED-13 | 온라인 교육 운영 | 없음 ⚠ 표 있음 | 2단계 핵심 | `edu.FNJ_EDU_access_log`, `edu.FNJ_EDU_account`, `edu.FNJ_EDU_cohort` | — |
| ED-14 | 오프라인 현장 운영 | 없음 ⚠ 표 있음 | 2단계 핵심 | `eduops.FNJ_EDU_class_dispatch` | `FNJ_camp`, `FNJ_camp_class`, `FNJ_camp_cohort`, `FNJ_camp_program` |

### TP 강사·인력풀

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| TP-01 | 강사 정보 | 있음·AI창구 | 1단계 통합 | `eduops.FNJ_EDU_teacher_directory`, `ins.FNJ_INS_instructor_profile` | — |
| TP-02 | 모집·계약 | 있음 | 1단계 통합 | `ins.FNJ_INS_program`, `ins.FNJ_INS_program_requirement` | — |
| TP-03 | 서류·자격 확인 | 일부 | 1단계 통합 | `ins.FNJ_INS_compliance_item`, `ins.FNJ_INS_compliance_record`, `ins.FNJ_INS_doc_campaign`, `ins.FNJ_INS_doc_campaign_item`, `ins.FNJ_INS_doc_import_row`, `ins.FNJ_INS_doc_request`, `ins.FNJ_INS_doc_submission`, `ins.FNJ_INS_person_requirement` | — |
| TP-04 | 배정 이력·일정 | 있음·AI창구 | 1단계 통합 | `ins.FNJ_INS_enrollment` | `FNJ_teacher_project` |
| TP-05 | 평가·관리 | 없음 ⚠ 표 있음 | 1단계 통합 | — | `24DB_board_tc`, `25DB_board_tc`, `FNJ_teacher_monitoring_cache` |
| TP-06 | 양성·역량강화 | 일부 ⚠ 표 없음 | 2단계 핵심 | — | — |
| TP-07 | 강사비 정산 | 일부 | 1단계 통합 | `eduops.FNJ_EDU_settlement_extra`, `eduops.FNJ_EDU_settlement_lock`, `ins.FNJ_INS_bank_account` | — |
| TP-08 | 강사 포털 | 있음 ⚠ 표 없음 | 1단계 통합 | — | — |
| TP-09 | 외부 전문가 | 없음 | 2단계 핵심 | — | — |

### CX CX·시설운영

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| CX-01 | 운영 시설 | 없음 | 2단계 핵심 | — | — |
| CX-02 | 근무 편성 | 일부 ⚠ 표 없음 | 2단계 핵심 | — | — |
| CX-03 | 관람객·예약 | 일부 | 2단계 핵심 | `kioskpass.FNJ_KP_institution`, `kioskpass.FNJ_KP_operation_config`, `kioskpass.FNJ_KP_operation_setting`, `kioskpass.FNJ_KP_session`, `kioskpass.FNJ_KP_ticket`, `kioskpass.FNJ_KP_ticket_detail` | — |
| CX-04 | 해설·체험 프로그램 | 없음 | 2단계 핵심 | — | — |
| CX-05 | 전시물·시설 점검 | 없음 | 2단계 핵심 | — | — |
| CX-06 | 안전관리 | 없음 | 2단계 핵심 | — | — |
| CX-07 | 고객 응대 | 없음 | 2단계 핵심 | — | — |
| CX-08 | 운영 보고·품질 | 없음 | 2단계 핵심 | — | — |
| CX-09 | 전시·행사 | 없음 | 3단계 확장 | — | — |
| CX-10 | 현장 수납과 매장 | 없음 | 3단계 확장 | — | — |

### PD 제품·교구·장비·물류

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| PD-01 | 제품 정보 | 없음 | 2단계 핵심 | — | — |
| PD-02 | 생산·제조 | 없음 | 3단계 확장 | — | — |
| PD-03 | 품질·인증 | 없음 | 2단계 핵심 | — | — |
| PD-04 | 재고·창고 | 없음 | 2단계 핵심 | — | — |
| PD-05 | 배송·회수 | 일부 | 2단계 핵심 | `eduops.FNJ_EDU_class_logistics` | — |
| PD-06 | 판매·납품 | 없음 | 2단계 핵심 | — | — |
| PD-07 | 렌탈·대여 | 없음 | 2단계 핵심 | — | — |
| PD-08 | 설치·사후관리 | 일부 | 2단계 핵심 | — | `Address`, `Application`, `Deployment`, `DeploymentLog`, `Device`, `DeviceModel`, `DeviceSize`, `Installation`, `QrCode`, `Version` |
| PD-09 | 라이선스·구독 | 없음 | 3단계 확장 | — | — |
| PD-10 | 교구 관리 | 없음 | 2단계 핵심 | — | — |
| PD-11 | 교육 장비 관리 | 없음 | 2단계 핵심 | — | — |

### DV 개발·제작

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| DV-01 | 개발 프로젝트 | 없음 | 2단계 핵심 | — | — |
| DV-02 | 형상·배포 | 없음 | 1단계 통합 | — | — |
| DV-03 | 품질·검수 | 없음 | 2단계 핵심 | — | — |
| DV-04 | 유지보수 수탁 | 없음 | 2단계 핵심 | — | — |
| DV-05 | 콘텐츠 제작 | 없음 | 2단계 핵심 | — | — |
| DV-06 | 영상·디자인 | 없음 | 3단계 확장 | — | — |
| DV-07 | 자사 서비스 운영 | 없음 ⚠ 표 있음 | 2단계 핵심 | — | `DrawingDataModel`, `KI_library_rfid`, `ObjectModel`, `PS_odinol_brain_level_status`, `PS_odinol_brain_test_log`, `PS_odinol_health_test_log`, `PS_odinol_user`, `ScoreboardModel`, `SeniorData`, `TeacherTest`, `UNITY_racing_quiz` |
| DV-08 | 온라인 콘텐츠 운영 | 없음 | 2단계 핵심 | — | — |
| DV-09 | 온라인 교육 프로그램 개발 | 없음 | 2단계 핵심 | — | — |

### RD R&D·정부과제

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| RD-01 | 과제 정보 | 없음 | 3단계 확장 | — | — |
| RD-02 | 연구비 | 없음 | 3단계 확장 | — | — |
| RD-03 | 연구 인력 | 없음 | 3단계 확장 | — | — |
| RD-04 | 연구 수행·성과 | 없음 | 3단계 확장 | — | — |
| RD-05 | 기업부설연구소 | 없음 | 2단계 핵심 | — | — |
| RD-06 | 정부 지원사업 | 없음 | 3단계 확장 | — | — |

### SV 사회적가치

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| SV-01 | 사회적기업 인증 유지 | 없음 | 2단계 핵심 | — | — |
| SV-02 | 사회적가치 측정 | 없음 | 2단계 핵심 | — | — |
| SV-03 | 사회공헌 사업 | 없음 | 2단계 핵심 | — | — |
| SV-04 | 취약계층 고용·연계 | 없음 | 2단계 핵심 | — | — |
| SV-05 | 기부·지역사회 | 없음 | 3단계 확장 | — | — |

### GW 전자결재·협업

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| GW-01 | 전자결재 | 있음 | 1단계 통합 | `wf.FNJ_WF_attachment`, `wf.FNJ_WF_audit_event`, `wf.FNJ_WF_doc`, `wf.FNJ_WF_doc_print`, `wf.FNJ_WF_doc_revision`, `wf.FNJ_WF_doc_step`, `wf.FNJ_WF_doc_view_log`, `wf.FNJ_WF_notification`, `wf.FNJ_WF_setting` | — |
| GW-02 | 기안 양식 | 있음 ⚠ 표 없음 | 1단계 통합 | — | — |
| GW-03 | 문서 관리 | 없음 ⚠ 표 있음 | 1단계 통합 | — | `24DB_upload_file`, `25DB_upload_file`, `FNJ_upload_file` |
| GW-04 | 전자계약 | 없음 | 2단계 핵심 | — | — |
| GW-05 | 주간업무보고 | 있음 | 1단계 통합 | `weekly.FNJ_WEEKLY_ai_run`, `weekly.FNJ_WEEKLY_day`, `weekly.FNJ_WEEKLY_refine_turn`, `weekly.FNJ_WEEKLY_report`, `weekly.FNJ_WEEKLY_suggestion` | — |
| GW-06 | 게시판·일정·회의 | 일부 | 1단계 통합 | — | `24DB_board_op_coop`, `24DB_board_op_coop_reply`, `24DB_board_op_csu`, `24DB_board_op_csu_reply`, `25DB_board_op_coop`, `25DB_board_op_coop_reply`, `25DB_board_op_csu`, `25DB_board_op_csu_reply`, `FNJ_board_notice`, `FNJ_board_op_coop`, `FNJ_board_op_coop_reply`, `FNJ_board_project_notice`, `FNJ_company_board_notice`, `Notice`, `NoticeAttachment` |
| GW-07 | 알림 | 일부 | 1단계 통합 | `ntf.FNJ_NTF_delivery`, `ntf.FNJ_NTF_device`, `ntf.FNJ_NTF_message`, `ntf.FNJ_NTF_notification`, `ntf.FNJ_NTF_preference`, `ntf.FNJ_NTF_push_ticket`, `ntf.FNJ_NTF_site_preference` | — |

### KM 지식·콘텐츠 자산

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| KM-01 | 교안·교육 자료 | 있음·AI창구 | 1단계 통합 | `eduops.FNJ_EDU_slide_feedback` | `24DB_board_psd`, `25DB_board_psd` |
| KM-02 | 콘텐츠 카탈로그 | 없음 | 2단계 핵심 | — | — |
| KM-03 | 사진·영상 | 없음 ⚠ 표 있음 | 2단계 핵심 | — | `25DB_board_gallery` |
| KM-04 | 제안 자산 | 없음 | 2단계 핵심 | — | — |
| KM-05 | 대외 산출물·브랜드 | 없음 | 3단계 확장 | — | — |
| KM-06 | 사내지식·파일 | 있음·AI창구 ⚠ 표 없음 | 1단계 통합 | — | — |

### AI 데이터·AI

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| AI-01 | 대시보드 | 없음 | 2단계 핵심 | — | — |
| AI-02 | 보고서 자동화 | 없음 | 3단계 확장 | — | — |
| AI-03 | AI 업무 기능 | 있음 ⚠ 표 없음 | 1단계 통합 | — | — |
| AI-04 | AI 관리 | 없음 | 2단계 핵심 | — | — |
| AI-05 | 에이전트 연결 | 있음·AI창구 | 1단계 통합 | `agent_auth.agent_grant`, `agent_auth.call_log`, `agent_auth.decision`, `agent_auth.jti`, `agent_auth.outbox`, `agent_auth.password_recheck`, `agent_auth.unmask_use`, `mcp.browser`, `mcp.client`, `mcp.code`, `mcp.event`, `mcp.family`, `mcp.grant_mirror`, `mcp.inbox`, `mcp.jti`, `mcp.pending`, `mcp.person_budget`, `mcp.token`, `mcp.write_blob`, `mcp.write_plan` | — |
| AI-06 | 데이터 품질 | 없음 | 1단계 통합 | — | — |

### SY 시스템·기준정보

| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |
|---|---|---|---|---|---|
| SY-01 | 기준정보 | 일부 | 1단계 통합 | `eduops.FNJ_EDU_holiday`, `ins.FNJ_INS_bank_master`, `mst.FNJ_MST_crosswalk`, `mst.FNJ_MST_field`, `mst.FNJ_MST_group`, `mst.FNJ_MST_group_link`, `mst.FNJ_MST_release`, `mst.FNJ_MST_value`, `registry.FNJ_REG_vocab` | — |
| SY-02 | 사용자·권한 | 있음 | 1단계 통합 | `iam.FNJ_IAM_account`, `iam.FNJ_IAM_connector`, `iam.FNJ_IAM_grant_event`, `iam.FNJ_IAM_link_request`, `iam.FNJ_IAM_person`, `iam.FNJ_IAM_person_avatar`, `iam.FNJ_IAM_person_type`, `iam.FNJ_IAM_phone_verification`, `iam.FNJ_IAM_role_grant`, `iam.FNJ_IAM_session`, `iam.FNJ_IAM_signature`, `iam.FNJ_IAM_teacher_link`, `org.FNJ_ORG_kb_person_action_off`, `org.FNJ_ORG_role_grant`, `org.FNJ_ORG_unit_card_access` | `DepartmentPermissionAssignment`, `FNJ_PM_Assignment`, `Permission`, `TeamMembership`, `UserPermissionAssignment`, `temp_gh2026_login_attempt`, `temp_gh2026_otp` |
| SY-03 | 감사 기록 | 있음 | 1단계 통합 | `act.FNJ_ACT_command`, `act.FNJ_ACT_entity_rev`, `act.FNJ_ACT_event`, `act.FNJ_ACT_event_subject`, `act.FNJ_ACT_observation`, `act.FNJ_ACT_pending` | — |
| SY-04 | 개인정보·민감정보 | 없음 ⚠ 표 있음 | 1단계 통합 | `iam.FNJ_IAM_compliance_item`, `iam.FNJ_IAM_compliance_record`, `ins.FNJ_INS_reveal_log` | — |
| SY-05 | 외부 연동 | 일부 | 1단계 통합 | `registry.FNJ_REG_external_ref` | — |
| SY-06 | 운영·모니터링 | 일부 ⚠ 표 없음 | 1단계 통합 | — | — |
| SY-07 | 화면·앱 관리 | 있음 | 1단계 통합 | — | `FNJ_TEAM_TeamProject` |
| SY-08 | 채널 관리 | 없음 | 2단계 핵심 | — | — |
| SY-09 | 자료 이관 | 없음 ⚠ 표 있음 | 1단계 통합 | `org.FNJ_ORG_external_key`, `staffing.FNJ_STF_import_link`, `staffing.FNJ_STF_import_run`, `staffing.FNJ_STF_legacy_import`, `staffing.FNJ_STF_legacy_subject`, `staffing.FNJ_STF_subject_sync` | — |

## 3. 대분류별 ERD

그 대분류의 표(엔티티 이름 앞 코드가 모듈) + 밖에서 가리키는 표(이름만). 칸은 PK·FK·값 참조 칸만.

### MG 경영관리

모듈: **MG-04** 법인·지배구조(1)

```mermaid
erDiagram
  MG_04__org__FNJ_ORG_legal_entity {
    varchar code "★마스터 키 M01 법인"
    int legal_entity_id PK
  }
```

### FI 재무회계

모듈: **FI-01** 회계·결산(2) · **FI-05** 지출·법인카드·출장(17) · **FI-06** 채무·지급(1)

```mermaid
erDiagram
  direction LR
  FI_01__fin__FNJ_FIN_account {
    varchar account_code PK "★마스터 키 M08 계정과목"
    varchar accounting_code "코드 M08 계정과목"
  }
  FI_01__fin__FNJ_FIN_purpose {
    varchar purpose_code PK "코드 M08 계정과목 후보"
    varchar account_code FK "코드 M08 계정과목 키 참조"
  }
  FI_05__fin__FNJ_FIN_card_issuer {
    varchar issuer_code PK "★마스터 키 M12 지출수단"
  }
  FI_05__fin__FNJ_FIN_card_txn {
    int txn_id PK
    varchar issuer_code "코드 M12 지출수단"
    int batch_id FK
    int method_id FK
    int cancel_of_txn_id FK
  }
  FI_05__fin__FNJ_FIN_expense_bundle {
    int bundle_id PK
    varchar account_code FK "코드 M08 계정과목 키 참조"
    varchar evidence_type "코드 PROOF_TYPE 지출 증빙 종류"
    int method_id FK
    varchar purpose_code FK
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
    int used_by_person_id "값→iam.FNJ_IAM_person"
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_expense_item {
    int item_id PK
    varchar account_code FK "코드 M08 계정과목 키 참조"
    varchar evidence_type "코드 PROOF_TYPE 지출 증빙 종류"
    int method_id FK
    char period_ym FK
    int txn_id FK
    varchar purpose_code FK
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
    int doc_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
    int used_by_person_id "값→iam.FNJ_IAM_person"
    int bundle_id FK
  }
  FI_05__fin__FNJ_FIN_import_batch {
    int batch_id PK
    varchar issuer_code "코드 M12 지출수단"
    int uploaded_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_job_run {
    int job_run_id PK
  }
  FI_05__fin__FNJ_FIN_mm_post {
    int mm_post_id PK
    int mm_thread_id FK
    int author_person_id "값→iam.FNJ_IAM_person"
    int target_item_id FK
  }
  FI_05__fin__FNJ_FIN_mm_post_file {
    int mm_post_id PK, FK
    varchar file_id PK
    int attachment_id FK
  }
  FI_05__fin__FNJ_FIN_mm_thread {
    int mm_thread_id PK
    int method_id FK
    int previous_thread_id FK
  }
  FI_05__fin__FNJ_FIN_no_use {
    int no_use_id PK
    int method_id FK
    int confirmed_by_person_id "값→iam.FNJ_IAM_person"
    int cleared_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_payment_method {
    int method_id PK
    varchar kind "코드 M12 지출수단"
    int legal_entity_id FK "코드 M01 법인 키 참조"
    varchar issuer_code FK "코드 M12 지출수단 키 참조"
    varchar card_kind "코드 M12 지출수단"
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
    int owner_person_id "값→iam.FNJ_IAM_person"
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_payment_method_member {
    int member_id PK
    int method_id FK
    int person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_payout_exclusion {
    int exclusion_id PK
    int person_id "값→iam.FNJ_IAM_person"
    int created_by_person_id "값→iam.FNJ_IAM_person"
    int released_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_person_no_use {
    int no_use_id PK
    int person_id "값→iam.FNJ_IAM_person"
    int reported_by_person_id "값→iam.FNJ_IAM_person"
    int cancelled_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_setting {
    varchar key PK
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  FI_05__fin__FNJ_FIN_trip_item {
    int trip_item_id PK
    int person_id "값→iam.FNJ_IAM_person"
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
    int doc_id FK
  }
  FI_05__L_ExpenseItem {
    col id PK
  }
  FI_06__fin__FNJ_FIN_bank_change {
    int bank_change_id PK
    char bank_code "코드 BANK_CODE 은행 코드"
    varchar state "코드 REQUEST_STATUS 신청 상태 후보"
    int doc_id FK
    int person_id "값→iam.FNJ_IAM_person"
    int requested_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  SD_03__L_Proposal {
    _ outside
  }
  MG_04__org__FNJ_ORG_legal_entity {
    _ outside
  }
  PJ_01__registry__FNJ_REG_engagement {
    _ outside
  }
  GW_01__wf__FNJ_WF_attachment {
    _ outside
  }
  GW_01__wf__FNJ_WF_doc {
    _ outside
  }
  GW_01__wf__FNJ_WF_doc ||--o{ FI_06__fin__FNJ_FIN_bank_change : "doc_id"
  FI_05__fin__FNJ_FIN_import_batch ||--o{ FI_05__fin__FNJ_FIN_card_txn : "batch_id"
  FI_05__fin__FNJ_FIN_card_txn ||--o{ FI_05__fin__FNJ_FIN_card_txn : "cancel_of_txn_id"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_card_txn : "method_id"
  FI_01__fin__FNJ_FIN_account ||--o{ FI_05__fin__FNJ_FIN_expense_bundle : "account_code"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_expense_bundle : "method_id"
  FI_01__fin__FNJ_FIN_purpose ||--o{ FI_05__fin__FNJ_FIN_expense_bundle : "purpose_code"
  FI_01__fin__FNJ_FIN_account ||--o{ FI_05__fin__FNJ_FIN_expense_item : "account_code"
  GW_01__wf__FNJ_WF_doc ||--o{ FI_05__fin__FNJ_FIN_expense_item : "doc_id"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_expense_item : "method_id"
  FI_01__fin__FNJ_FIN_purpose ||--o{ FI_05__fin__FNJ_FIN_expense_item : "purpose_code"
  FI_05__fin__FNJ_FIN_card_txn ||--o{ FI_05__fin__FNJ_FIN_expense_item : "txn_id"
  FI_05__fin__FNJ_FIN_expense_bundle ||--o{ FI_05__fin__FNJ_FIN_expense_item : "bundle_id,method_id,period_ym"
  FI_05__fin__FNJ_FIN_mm_thread ||--o{ FI_05__fin__FNJ_FIN_mm_post : "mm_thread_id"
  FI_05__fin__FNJ_FIN_expense_item ||--o{ FI_05__fin__FNJ_FIN_mm_post : "target_item_id"
  GW_01__wf__FNJ_WF_attachment ||--o{ FI_05__fin__FNJ_FIN_mm_post_file : "attachment_id"
  FI_05__fin__FNJ_FIN_mm_post ||--o{ FI_05__fin__FNJ_FIN_mm_post_file : "mm_post_id"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_mm_thread : "method_id"
  FI_05__fin__FNJ_FIN_mm_thread ||--o{ FI_05__fin__FNJ_FIN_mm_thread : "previous_thread_id,method_id"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_no_use : "method_id"
  FI_05__fin__FNJ_FIN_card_issuer ||--o{ FI_05__fin__FNJ_FIN_payment_method : "issuer_code"
  MG_04__org__FNJ_ORG_legal_entity ||--o{ FI_05__fin__FNJ_FIN_payment_method : "legal_entity_id"
  FI_05__fin__FNJ_FIN_payment_method ||--o{ FI_05__fin__FNJ_FIN_payment_method_member : "method_id"
  FI_01__fin__FNJ_FIN_account ||--o{ FI_01__fin__FNJ_FIN_purpose : "account_code"
  GW_01__wf__FNJ_WF_doc ||--o{ FI_05__fin__FNJ_FIN_trip_item : "doc_id"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_06__fin__FNJ_FIN_bank_change : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_06__fin__FNJ_FIN_bank_change : "requested_by_person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ FI_05__fin__FNJ_FIN_expense_bundle : "engagement_slug (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_expense_bundle : "used_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_expense_bundle : "created_by_person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ FI_05__fin__FNJ_FIN_expense_item : "engagement_slug (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_expense_item : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_expense_item : "used_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_import_batch : "uploaded_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_mm_post : "author_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_no_use : "confirmed_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_no_use : "cleared_by_person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ FI_05__fin__FNJ_FIN_payment_method : "engagement_slug (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payment_method : "owner_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payment_method : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payment_method_member : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payout_exclusion : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payout_exclusion : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_payout_exclusion : "released_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_person_no_use : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_person_no_use : "reported_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_person_no_use : "cancelled_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_setting : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ FI_05__fin__FNJ_FIN_trip_item : "person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ FI_05__fin__FNJ_FIN_trip_item : "engagement_slug (값)"
  SD_03__L_Proposal ||--o{ FI_05__L_ExpenseItem : "ManyToOne"
```

### HR 인사노무

모듈: **HR-01** 조직·직무(7) · **HR-02** 인사 기록(4) · **HR-04** 근태·휴가(8) · **HR-09** 휴가·연차 원장(3) · **HR-10** 근태 규칙표(1)

```mermaid
erDiagram
  direction LR
  HR_01__L_FNJ_TEAM_Department {
    increment id PK
  }
  HR_01__L_Position {
    increment id PK
  }
  HR_01__org__FNJ_ORG_assignment {
    int assignment_id PK
    int org_unit_id FK "코드 M03 조직·직무·직책 키 참조"
    varchar position_code "코드 M03 조직·직무·직책"
    varchar reason "코드 RESIGN_REASON 퇴사 사유 후보"
    int employment_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  HR_01__org__FNJ_ORG_job_code {
    varchar code "★마스터 키 M03 조직·직무·직책"
    int job_code_id PK
    varchar type "코드 M03 조직·직무·직책"
  }
  HR_01__org__FNJ_ORG_site {
    varchar code "★마스터 키 M02 사업장"
    int site_id PK
    int legal_entity_id FK "코드 M01 법인 키 참조"
    varchar kind "코드 M02 사업장"
  }
  HR_01__org__FNJ_ORG_unit {
    varchar code "★마스터 키 M03 조직·직무·직책"
    int org_unit_id PK
    int site_id FK "코드 M02 사업장 키 참조"
    varchar kind "코드 M03 조직·직무·직책"
    int parent_id FK
  }
  HR_01__org__FNJ_ORG_unit_change {
    int org_unit_change_id PK
    int org_unit_id FK "코드 M03 조직·직무·직책 키 참조"
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  HR_02__hr__FNJ_HR_emergency_contact {
    int contact_id PK
    varchar relation "코드 FAMILY_RELATION 가족 관계"
    int person_id "값→iam.FNJ_IAM_person"
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  HR_02__L_FNJ_teacher {
    col seq PK
    varchar department_position "코드 M03 조직·직무·직책 후보"
    varchar teacher_type "코드 M04 사람 후보"
    varchar teacher_state "코드 C11 재직 상태 후보, TEACHER_STATUS 강사 상태 후보"
    varchar work_type_sub "코드 C10 고용·지급 구분 후보"
    varchar desired_sido1 "코드 C05 지역·권역 후보, SIDO 시·도 후보"
  }
  HR_02__org__FNJ_ORG_employment {
    int employment_id PK
    int legal_entity_id FK "코드 M01 법인 키 참조"
    varchar employment_type "코드 C10 고용·지급 구분"
    varchar grade_code "코드 M03 조직·직무·직책"
    int person_id "값→iam.FNJ_IAM_person"
  }
  HR_02__org__FNJ_ORG_employment_change {
    int employment_change_id PK
    int employment_id FK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  HR_04__hr__FNJ_HR_adjustment {
    int adjustment_id PK
    int overtime_id FK
    int origin_month_close_item_id FK
    int doc_id FK
    int month_close_id FK
    int previous_adjustment_id FK
    int revision FK
  }
  HR_04__hr__FNJ_HR_attendance {
    bigint id PK
    varchar state "코드 C12 근태·휴가"
    int user_seq "값→legacy.FNJ_teacher"
    int legacy_seq "값→legacy.FNJ_teacher"
  }
  HR_04__hr__FNJ_HR_attendance_audit {
    bigint audit_id PK
  }
  HR_04__hr__FNJ_HR_month_close {
    int month_close_id PK
    int site_id FK "코드 M02 사업장 키 참조"
    varchar state "코드 CLOSE_STATUS 월 마감 상태"
    int confirmed_by_person_id "값→iam.FNJ_IAM_person"
  }
  HR_04__hr__FNJ_HR_month_close_item {
    int month_close_item_id PK
    int month_close_id FK
    int overtime_id FK
    int doc_id FK
    int revision FK
  }
  HR_04__hr__FNJ_HR_overtime {
    int overtime_id PK
    int site_id FK "코드 M02 사업장 키 참조"
    varchar day_kind "코드 HOLIDAY_YN 사업장 날 구분 · 공휴일 여부, OVERTIME_TYPE 연장·휴일근로 구분"
    varchar status "코드 OVERTIME_CHECK 연장근로 사후 확인 후보, REQUEST_STATUS 신청 상태"
    int subject_person_id "값→iam.FNJ_IAM_person"
    int subject_employment_id FK
    int pre_doc_id FK
    int pre_revision FK
    int report_doc_id FK
    int report_revision FK
  }
  HR_04__hr__FNJ_HR_sync_intent {
    bigint sync_intent_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  HR_04__L_FNJ_employee_attendance {
    col seq PK
    int user_seq "값→legacy.FNJ_teacher"
  }
  HR_09__hr__FNJ_HR_vacation {
    bigint id PK
    varchar vacation_type "코드 C12 근태·휴가"
    varchar state "코드 REQUEST_STATUS 신청 상태"
    int user_seq "값→legacy.FNJ_teacher"
    int legacy_seq "값→legacy.FNJ_teacher"
  }
  HR_09__hr__FNJ_HR_vacation_type {
    varchar type "★마스터 키 C12 근태·휴가"
    int id PK
    int legacy_seq "값→legacy.FNJ_teacher"
  }
  HR_09__L_VacationInfo {
    col id PK
  }
  HR_10__hr__FNJ_HR_holiday {
    int holiday_id PK
    varchar kind "코드 SITE_OPEN_TYPE 개관 여부 후보, HOLIDAY_YN 사업장 날 구분 · 공휴일 여부"
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  SY_07__L_FNJ_TEAM_TeamProject {
    _ outside
  }
  SD_03__L_Proposal {
    _ outside
  }
  MG_04__org__FNJ_ORG_legal_entity {
    _ outside
  }
  GW_01__wf__FNJ_WF_doc {
    _ outside
  }
  GW_01__wf__FNJ_WF_doc_revision {
    _ outside
  }
  GW_01__wf__FNJ_WF_doc ||--o{ HR_04__hr__FNJ_HR_adjustment : "doc_id"
  HR_04__hr__FNJ_HR_month_close ||--o{ HR_04__hr__FNJ_HR_adjustment : "month_close_id"
  HR_04__hr__FNJ_HR_month_close_item ||--o{ HR_04__hr__FNJ_HR_adjustment : "origin_month_close_item_id"
  HR_04__hr__FNJ_HR_overtime ||--o{ HR_04__hr__FNJ_HR_adjustment : "overtime_id"
  HR_04__hr__FNJ_HR_adjustment ||--o{ HR_04__hr__FNJ_HR_adjustment : "previous_adjustment_id"
  GW_01__wf__FNJ_WF_doc_revision ||--o{ HR_04__hr__FNJ_HR_adjustment : "doc_id,revision"
  HR_01__org__FNJ_ORG_site ||--o{ HR_04__hr__FNJ_HR_month_close : "site_id"
  HR_04__hr__FNJ_HR_month_close ||--o{ HR_04__hr__FNJ_HR_month_close_item : "month_close_id"
  HR_04__hr__FNJ_HR_overtime ||--o{ HR_04__hr__FNJ_HR_month_close_item : "overtime_id"
  GW_01__wf__FNJ_WF_doc_revision ||--o{ HR_04__hr__FNJ_HR_month_close_item : "doc_id,revision"
  GW_01__wf__FNJ_WF_doc ||--o{ HR_04__hr__FNJ_HR_overtime : "pre_doc_id"
  GW_01__wf__FNJ_WF_doc ||--o{ HR_04__hr__FNJ_HR_overtime : "report_doc_id"
  HR_01__org__FNJ_ORG_site ||--o{ HR_04__hr__FNJ_HR_overtime : "site_id"
  HR_02__org__FNJ_ORG_employment ||--o{ HR_04__hr__FNJ_HR_overtime : "subject_employment_id"
  GW_01__wf__FNJ_WF_doc_revision ||--o{ HR_04__hr__FNJ_HR_overtime : "pre_doc_id,pre_revision"
  GW_01__wf__FNJ_WF_doc_revision ||--o{ HR_04__hr__FNJ_HR_overtime : "report_doc_id,report_revision"
  HR_02__org__FNJ_ORG_employment ||--o{ HR_01__org__FNJ_ORG_assignment : "employment_id"
  HR_01__org__FNJ_ORG_unit ||--o{ HR_01__org__FNJ_ORG_assignment : "org_unit_id"
  MG_04__org__FNJ_ORG_legal_entity ||--o{ HR_02__org__FNJ_ORG_employment : "legal_entity_id"
  HR_02__org__FNJ_ORG_employment ||--o{ HR_02__org__FNJ_ORG_employment_change : "employment_id"
  MG_04__org__FNJ_ORG_legal_entity ||--o{ HR_01__org__FNJ_ORG_site : "legal_entity_id"
  HR_01__org__FNJ_ORG_unit ||--o{ HR_01__org__FNJ_ORG_unit : "parent_id"
  HR_01__org__FNJ_ORG_site ||--o{ HR_01__org__FNJ_ORG_unit : "site_id"
  HR_01__org__FNJ_ORG_unit ||--o{ HR_01__org__FNJ_ORG_unit_change : "org_unit_id"
  HR_02__L_FNJ_teacher ||..o{ HR_04__hr__FNJ_HR_attendance : "user_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_04__hr__FNJ_HR_attendance : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_02__hr__FNJ_HR_emergency_contact : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_02__hr__FNJ_HR_emergency_contact : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_04__hr__FNJ_HR_month_close : "confirmed_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_04__hr__FNJ_HR_overtime : "subject_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_04__hr__FNJ_HR_sync_intent : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation : "user_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation : "legacy_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation_type : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_01__org__FNJ_ORG_assignment : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_02__org__FNJ_ORG_employment : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_02__org__FNJ_ORG_employment_change : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ HR_01__org__FNJ_ORG_unit_change : "actor_person_id (값)"
  HR_01__L_FNJ_TEAM_Department ||--o{ HR_01__L_FNJ_TEAM_Department : "ManyToOne"
  SY_07__L_FNJ_TEAM_TeamProject ||--o{ HR_01__L_FNJ_TEAM_Department : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||--o{ HR_02__L_FNJ_teacher : "ManyToOne"
  SD_03__L_Proposal ||--o{ HR_09__L_VacationInfo : "OneToOne"
  HR_02__L_FNJ_teacher ||..o{ HR_04__L_FNJ_employee_attendance : "user_seq (값)"
```

### SD 영업수주

모듈: **SD-03** 제안 준비(2)

```mermaid
erDiagram
  SD_03__L_Proposal {
    col id PK
  }
  SD_03__L_ProposalAttachment {
    col id PK
  }
  HR_09__L_VacationInfo {
    _ outside
  }
  SD_03__L_Proposal ||--o{ SD_03__L_ProposalAttachment : "ManyToOne"
  HR_09__L_VacationInfo ||--o{ SD_03__L_Proposal : "OneToOne"
```

### CR 고객·대외협력

모듈: **CR-01** 고객 기관(2) · **CR-02** 학교·교육 장소(2) · **CR-03** 상담·VOC(8) · **CR-06** 발송·소통(5)

```mermaid
erDiagram
  direction LR
  CR_01__ins__FNJ_INS_agency_master {
    int id PK
  }
  CR_01__L_FNJ_institution {
    int id PK
    varchar category "코드 C04 기관 유형 후보"
    varchar school_level "코드 C06 교육 대상 후보"
    varchar sido "코드 SIDO 시·도"
  }
  CR_02__eduops__FNJ_EDU_institution_contact {
    int id PK
  }
  CR_02__ins__FNJ_INS_school_master {
    varchar code PK "★마스터 키 M06 기관"
    varchar office_code "코드 SIDO 시·도 후보"
    varchar level "코드 C04 기관 유형 후보"
  }
  CR_03__consult__FNJ_CST_command_log {
    bigint id PK
    bigint session_id FK
  }
  CR_03__consult__FNJ_CST_customer_link {
    bigint id PK
  }
  CR_03__consult__FNJ_CST_program {
    varchar code PK "★마스터 키 CONSULT_TYPE 상담 유형"
  }
  CR_03__consult__FNJ_CST_session {
    bigint id PK
    varchar program_code FK "코드 CONSULT_TYPE 상담 유형"
    varchar status "코드 CONSULT_RESULT 상담 결과 후보"
  }
  CR_03__consult__FNJ_CST_summary_job {
    bigint id PK
    bigint session_id FK
  }
  CR_03__L_FNJ_content_inquiry {
    int seq PK
  }
  CR_03__L_FNJ_inquiry {
    int seq PK
  }
  CR_03__L_FNJ_kiosk_inquiry {
    int seq PK
  }
  CR_06__L_FNJ_MSG_Send {
    int id PK
    varchar message_type "코드 SEND_CHANNEL 발신 채널 후보"
  }
  CR_06__L_FNJ_MSG_SendTarget {
    int id PK
  }
  CR_06__L_FNJ_MSG_Sender {
    int id PK
  }
  CR_06__L_FNJ_camp_send_log {
    increment id PK
  }
  CR_06__L_FNJ_camp_send_summary {
    increment id PK
  }
  CR_03__consult__FNJ_CST_session ||--o{ CR_03__consult__FNJ_CST_command_log : "session_id"
  CR_03__consult__FNJ_CST_program ||--o{ CR_03__consult__FNJ_CST_session : "program_code"
  CR_03__consult__FNJ_CST_session ||--o{ CR_03__consult__FNJ_CST_summary_job : "session_id"
```

### PJ 사업관리

모듈: **PJ-01** 사업 원장(8) · **PJ-04** 진척·보고(1)

```mermaid
erDiagram
  PJ_01__eduops__FNJ_EDU_project {
    int id PK
    varchar code "코드 M05 사업·수행건 후보"
    int program_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
    varchar registry_entity_id "값→registry.FNJ_REG_entity"
  }
  PJ_01__L_FNJ_project_info {
    int seq PK
    varchar project_code "코드 M05 사업·수행건 후보"
  }
  PJ_01__org__FNJ_ORG_site_engagement {
    int site_engagement_id PK
    int site_id FK "코드 M02 사업장 키 참조"
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
  }
  PJ_01__registry__FNJ_REG_contribution {
    bigint contribution_id PK
    int who_person_id "값→iam.FNJ_IAM_person"
  }
  PJ_01__registry__FNJ_REG_engagement {
    varchar entity_id PK, FK
    enum kind "코드 M09 매출 계약"
    varchar stage "코드 C03 수행건 단계, SALES_STAGE 영업 단계"
    enum outcome "코드 M09 매출 계약 후보, SALES_STAGE 영업 단계"
    varchar region "코드 C05 지역·권역 후보"
    varchar business_id FK
    varchar client_id FK
  }
  PJ_01__registry__FNJ_REG_entity {
    varchar id PK
    enum kind "코드 M05 사업·수행건, M06 기관 후보, C14 문서 종류 후보"
    enum status "코드 M05 사업·수행건"
    varchar merged_into FK
    int owner_person_id "값→iam.FNJ_IAM_person"
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  PJ_01__registry__FNJ_REG_entity_name {
    int name_id PK
    varchar entity_id FK
    int decided_by_person_id "값→iam.FNJ_IAM_person"
  }
  PJ_01__registry__FNJ_REG_entity_relation {
    int relation_id PK
    varchar from_id FK
    varchar to_id FK
    int decided_by_person_id "값→iam.FNJ_IAM_person"
  }
  PJ_04__L_25DB_report {
    col seq PK
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  TP_02__ins__FNJ_INS_program {
    _ outside
  }
  HR_01__org__FNJ_ORG_site {
    _ outside
  }
  TP_02__ins__FNJ_INS_program ||--o{ PJ_01__eduops__FNJ_EDU_project : "program_id"
  HR_01__org__FNJ_ORG_site ||--o{ PJ_01__org__FNJ_ORG_site_engagement : "site_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_engagement : "business_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_engagement : "client_id"
  PJ_01__registry__FNJ_REG_entity ||--o| PJ_01__registry__FNJ_REG_engagement : "entity_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_entity : "merged_into"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_entity_name : "entity_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_entity_relation : "from_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ PJ_01__registry__FNJ_REG_entity_relation : "to_id"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__eduops__FNJ_EDU_project : "created_by_person_id (값)"
  PJ_01__registry__FNJ_REG_entity ||..o{ PJ_01__eduops__FNJ_EDU_project : "registry_entity_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ PJ_01__org__FNJ_ORG_site_engagement : "engagement_slug (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__registry__FNJ_REG_contribution : "who_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__registry__FNJ_REG_entity : "owner_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__registry__FNJ_REG_entity : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__registry__FNJ_REG_entity_name : "decided_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ PJ_01__registry__FNJ_REG_entity_relation : "decided_by_person_id (값)"
```

### ED 교육운영

모듈: **ED-01** 과정·프로그램(1) · **ED-02** 수요·신청(4) · **ED-03** 수업 편성(14) · **ED-04** 강사 배정(10) · **ED-05** 학습자·출결(6) · **ED-06** 수업 실행(21) · **ED-07** 현장 서류(2) · **ED-08** 교구·기자재(8) · **ED-09** 성과·만족도(7) · **ED-11** 외부 시스템 보고(5) · **ED-13** 온라인 교육 운영(3) · **ED-14** 오프라인 현장 운영(5)

```mermaid
erDiagram
  direction LR
  ED_01__eduops__FNJ_EDU_course {
    int id PK
    varchar target_type "코드 M10 교육 프로그램 후보, C06 교육 대상 후보"
    int project_id FK
  }
  ED_02__eduops__FNJ_EDU_form_response {
    int id PK
    int project_id FK
    int class_id FK
    int matched_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_02__L_temp_gh2026_application {
    increment id PK
  }
  ED_02__L_temp_gh2026_class {
    increment id PK
    varchar school_grade "코드 C06 교육 대상 후보"
  }
  ED_02__L_temp_gh2026_teacher {
    increment id PK
  }
  ED_03__eduops__FNJ_EDU_calendar_entry {
    int id PK
    int project_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
    int updated_by_person_id "값→iam.FNJ_IAM_person"
    int group_id FK
  }
  ED_03__eduops__FNJ_EDU_calendar_entry_history {
    int id PK
    int entry_id FK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  ED_03__eduops__FNJ_EDU_calendar_group {
    int id PK
    int project_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_03__eduops__FNJ_EDU_calendar_group_history {
    int id PK
    int group_id FK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  ED_03__eduops__FNJ_EDU_class {
    int id PK
    varchar status "코드 CLASS_PLAN_STATUS 수업 편성 상태"
    varchar intake_source "코드 CLASS_REQUEST_STATUS 수업 신청 처리 상태 후보"
    varchar module_type "코드 C07 교육 방식·운영 형태 후보"
    varchar main_delivery_mode "코드 C07 교육 방식·운영 형태"
    varchar assist_delivery_mode "코드 C07 교육 방식·운영 형태"
    varchar school_level "코드 C06 교육 대상"
    varchar region "코드 C05 지역·권역 후보"
    varchar grade "코드 C06 교육 대상"
    varchar class_mode "코드 C07 교육 방식·운영 형태"
    int project_id FK
    int course_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_03__eduops__FNJ_EDU_class_day {
    int id PK
    int class_id FK
  }
  ED_03__eduops__FNJ_EDU_class_day_history {
    int id PK
    int class_day_id FK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  ED_03__eduops__FNJ_EDU_class_lesson_sync {
    int class_id PK, FK
  }
  ED_03__eduops__FNJ_EDU_class_session {
    int id PK
    varchar pay_category "코드 LABOR_COST_TYPE 노무비 구분 후보, GRANT_EXPENSE_ITEM 보조사업 비목 후보"
    int class_day_id FK
    int main_person_id FK
    int assist_person_id FK
  }
  ED_03__L_24DB_board_zone {
    col seq PK
  }
  ED_03__L_24DB_board_zone_log {
    col seq PK
    varchar gender "코드 GENDER 성별 후보"
    varchar sido "코드 SIDO 시·도 후보"
  }
  ED_03__L_25DB_board_zone {
    col seq PK
  }
  ED_03__L_25DB_board_zone_log {
    col seq PK
    varchar gender "코드 GENDER 성별 후보"
    varchar sido "코드 SIDO 시·도 후보"
  }
  ED_03__L_FNJ_class {
    int id PK
    varchar school_grade "코드 C06 교육 대상 후보"
  }
  ED_04__eduops__FNJ_EDU_staff {
    int person_id PK, FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_04__L_FNJ_teacher_assignment {
    int id PK
    varchar school_grade "코드 C06 교육 대상 후보"
  }
  ED_04__staffing__FNJ_STF_application {
    int application_id PK
    varchar status "코드 ASSIGN_STATUS 수업 배정 상태"
    int round_id FK
    int person_id FK
    int decided_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_04__staffing__FNJ_STF_assignment {
    int assignment_id PK
    varchar end_reason "코드 ASSIGN_STATUS 수업 배정 상태 후보"
    int seat_id FK
    int person_id FK
    int application_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_04__staffing__FNJ_STF_mode_history {
    bigint epoch PK
  }
  ED_04__staffing__FNJ_STF_mode_state {
    smallint id PK
  }
  ED_04__staffing__FNJ_STF_role {
    varchar role_key PK
    varchar assignee_kind "코드 C09 강사 역할·자격"
    varchar alias_of FK
  }
  ED_04__staffing__FNJ_STF_round {
    int round_id PK
    int seat_id FK
    int closed_by_person_id "값→iam.FNJ_IAM_person"
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_04__staffing__FNJ_STF_seat {
    int seat_id PK
    varchar role_key FK
  }
  ED_04__staffing__FNJ_STF_unit_exception {
    int exception_id PK
    int seat_id FK
    int person_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  ED_05__L_24DB_qrcheck {
    col seq PK
  }
  ED_05__L_25DB_qrcheck {
    col seq PK
  }
  ED_05__L_FNJ_camp_attendance {
    increment id PK
  }
  ED_05__L_FNJ_camp_guardian {
    increment id PK
    varchar relation "코드 FAMILY_RELATION 가족 관계 후보"
  }
  ED_05__L_FNJ_camp_program_attendance {
    increment id PK
  }
  ED_05__L_FNJ_camp_student {
    increment id PK
  }
  ED_06__classroom__artifact {
    bigint id PK
    bigint run_id FK
    bigint round_id FK
    bigint participant_id FK
  }
  ED_06__classroom__class_grant {
    bigint id PK
    int grantee_person_id FK
    bigint replaces_grant_id FK
    int granted_by_person_id FK
    int revoked_by_person_id FK
  }
  ED_06__classroom__class_room {
    bigint id PK
    varchar state "코드 CLASS_STATUS 수업 실행 상태 후보"
    int host_person_id FK
    bigint current_run_id FK
  }
  ED_06__classroom__class_run {
    bigint id PK
    varchar state "코드 CLASS_STATUS 수업 실행 상태"
    bigint grant_id FK
    int host_person_id FK
    bigint room_id FK
  }
  ED_06__classroom__conn_log {
    bigint id PK
    bigint run_id FK
    bigint room_id FK
    int person_id "값→iam.FNJ_IAM_person"
  }
  ED_06__classroom__event {
    bigint id PK
    bigint run_id FK
    int actor_person_id FK
    bigint participant_id FK
    bigint round_id FK
  }
  ED_06__classroom__filter_hit {
    bigint id PK
    bigint run_id FK
    bigint participant_id FK
  }
  ED_06__classroom__gen {
    bigint id PK
    bigint run_id FK
    bigint participant_id FK
    int host_person_id "값→iam.FNJ_IAM_person"
    bigint round_id FK
  }
  ED_06__classroom__join_window {
    bigint id PK
  }
  ED_06__classroom__participant {
    bigint id PK
    varchar status "코드 LEARNER_ATTENDANCE 학습자 출결 후보"
    bigint run_id FK
    bigint member_id FK
  }
  ED_06__classroom__request {
    bigint id PK
  }
  ED_06__classroom__room_event {
    bigint id PK
    bigint room_id FK
    int actor_person_id FK
    bigint member_id FK
  }
  ED_06__classroom__room_member {
    bigint id PK
    bigint room_id FK
  }
  ED_06__classroom__round {
    bigint id PK
    bigint run_id FK
  }
  ED_06__classroom__submission {
    bigint id PK
    bigint run_id FK
    bigint round_id FK
    bigint participant_id FK
  }
  ED_06__L_FNJ_camp_artifact_token {
    increment id PK
  }
  ED_06__L_FNJ_camp_gen_artifact {
    increment id PK
  }
  ED_06__L_FNJ_camp_print_log {
    increment id PK
  }
  ED_06__L_FNJ_camp_robot {
    increment id PK
  }
  ED_06__L_FNJ_camp_robot_image {
    increment id PK
  }
  ED_06__L_FNJ_camp_submission {
    increment id PK
  }
  ED_07__L_24DB_board_certi {
    _ no_key
  }
  ED_07__L_25DB_board_certi {
    _ no_key
  }
  ED_08__L_24DB_board_equip {
    _ no_key
  }
  ED_08__L_24DB_board_equip_reply {
    col seq PK
  }
  ED_08__L_24DB_board_return_equip {
    _ no_key
  }
  ED_08__L_24DB_board_return_equip_reply {
    col seq PK
  }
  ED_08__L_25DB_board_equip {
    _ no_key
  }
  ED_08__L_25DB_board_equip_reply {
    col seq PK
  }
  ED_08__L_25DB_board_return_equip {
    _ no_key
  }
  ED_08__L_25DB_board_return_equip_reply {
    col seq PK
  }
  ED_09__survey__answer {
    bigint response_id PK, FK
    varchar item_id PK
  }
  ED_09__survey__campaign {
    bigint id PK
    bigint form_revision_id FK
  }
  ED_09__survey__campaign_subject {
    bigint campaign_id PK, FK
    int person_id PK, FK
    varchar role PK
  }
  ED_09__survey__form {
    bigint id PK
    int created_by_person_id FK
  }
  ED_09__survey__form_revision {
    bigint id PK
    bigint form_id FK
    int created_by_person_id FK
    int updated_by_person_id FK
    int published_by_person_id FK
  }
  ED_09__survey__request {
    bigint id PK
  }
  ED_09__survey__response {
    bigint id PK
    bigint campaign_id FK
  }
  ED_11__dxcheck__FNJ_DXCHECK_event_claim {
    text slot PK
    uuid event_uuid PK
  }
  ED_11__dxcheck__FNJ_DXCHECK_roster {
    uuid id PK
    int created_by_person_id FK
  }
  ED_11__dxcheck__FNJ_DXCHECK_run {
    uuid id PK
    uuid schedule_id FK
  }
  ED_11__dxcheck__FNJ_DXCHECK_schedule {
    uuid id PK
    uuid roster_id FK
    int created_by_person_id FK
    int cancelled_by_person_id FK
  }
  ED_11__dxcheck__FNJ_DXCHECK_target_attempt {
    uuid id PK
    uuid schedule_id FK
  }
  ED_13__edu__FNJ_EDU_access_log {
    bigint id PK
    int account_id FK
  }
  ED_13__edu__FNJ_EDU_account {
    int id PK
    varchar school_code "코드 M06 기관"
    int cohort_id FK
  }
  ED_13__edu__FNJ_EDU_cohort {
    int id PK
  }
  ED_14__eduops__FNJ_EDU_class_dispatch {
    int id PK
    int class_day_id FK
    int staff_person_id FK
  }
  ED_14__L_FNJ_camp {
    increment id PK
  }
  ED_14__L_FNJ_camp_class {
    increment id PK
  }
  ED_14__L_FNJ_camp_cohort {
    increment id PK
  }
  ED_14__L_FNJ_camp_program {
    increment id PK
  }
  PJ_01__eduops__FNJ_EDU_project {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  ED_06__classroom__class_run ||--o{ ED_06__classroom__artifact : "run_id"
  ED_06__classroom__participant ||--o{ ED_06__classroom__artifact : "run_id,participant_id"
  ED_06__classroom__round ||--o{ ED_06__classroom__artifact : "run_id,round_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__class_grant : "granted_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__class_grant : "grantee_person_id"
  ED_06__classroom__class_grant ||--o{ ED_06__classroom__class_grant : "replaces_grant_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__class_grant : "revoked_by_person_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__class_room : "current_run_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__class_room : "host_person_id"
  ED_06__classroom__class_grant ||--o{ ED_06__classroom__class_run : "grant_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__class_run : "host_person_id"
  ED_06__classroom__class_room ||--o{ ED_06__classroom__class_run : "room_id"
  ED_06__classroom__class_room ||--o{ ED_06__classroom__conn_log : "room_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__conn_log : "run_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__event : "actor_person_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__event : "run_id"
  ED_06__classroom__participant ||--o{ ED_06__classroom__event : "run_id,participant_id"
  ED_06__classroom__round ||--o{ ED_06__classroom__event : "run_id,round_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__filter_hit : "run_id"
  ED_06__classroom__participant ||--o{ ED_06__classroom__filter_hit : "run_id,participant_id"
  ED_06__classroom__participant ||--o{ ED_06__classroom__gen : "run_id,participant_id"
  ED_06__classroom__round ||--o{ ED_06__classroom__gen : "run_id,round_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__gen : "run_id"
  ED_06__classroom__room_member ||--o{ ED_06__classroom__participant : "member_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__participant : "run_id"
  ED_06__classroom__room_member ||--o{ ED_06__classroom__room_event : "room_id,member_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_06__classroom__room_event : "actor_person_id"
  ED_06__classroom__class_room ||--o{ ED_06__classroom__room_event : "room_id"
  ED_06__classroom__class_room ||--o{ ED_06__classroom__room_member : "room_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__round : "run_id"
  ED_06__classroom__participant ||--o{ ED_06__classroom__submission : "run_id,participant_id"
  ED_06__classroom__round ||--o{ ED_06__classroom__submission : "run_id,round_id"
  ED_06__classroom__class_run ||--o{ ED_06__classroom__submission : "run_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_11__dxcheck__FNJ_DXCHECK_roster : "created_by_person_id"
  ED_11__dxcheck__FNJ_DXCHECK_schedule ||--o{ ED_11__dxcheck__FNJ_DXCHECK_run : "schedule_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_11__dxcheck__FNJ_DXCHECK_schedule : "cancelled_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_11__dxcheck__FNJ_DXCHECK_schedule : "created_by_person_id"
  ED_11__dxcheck__FNJ_DXCHECK_roster ||--o{ ED_11__dxcheck__FNJ_DXCHECK_schedule : "roster_id"
  ED_11__dxcheck__FNJ_DXCHECK_schedule ||--o{ ED_11__dxcheck__FNJ_DXCHECK_target_attempt : "schedule_id"
  ED_13__edu__FNJ_EDU_account ||--o{ ED_13__edu__FNJ_EDU_access_log : "account_id"
  ED_13__edu__FNJ_EDU_cohort ||--o{ ED_13__edu__FNJ_EDU_account : "cohort_id"
  ED_03__eduops__FNJ_EDU_calendar_group ||--o{ ED_03__eduops__FNJ_EDU_calendar_entry : "group_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ ED_03__eduops__FNJ_EDU_calendar_entry : "project_id"
  ED_03__eduops__FNJ_EDU_calendar_entry ||--o{ ED_03__eduops__FNJ_EDU_calendar_entry_history : "entry_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ ED_03__eduops__FNJ_EDU_calendar_group : "project_id"
  ED_03__eduops__FNJ_EDU_calendar_group ||--o{ ED_03__eduops__FNJ_EDU_calendar_group_history : "group_id"
  ED_01__eduops__FNJ_EDU_course ||--o{ ED_03__eduops__FNJ_EDU_class : "course_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ ED_03__eduops__FNJ_EDU_class : "project_id"
  ED_03__eduops__FNJ_EDU_class ||--o{ ED_03__eduops__FNJ_EDU_class_day : "class_id"
  ED_03__eduops__FNJ_EDU_class_day ||--o{ ED_03__eduops__FNJ_EDU_class_day_history : "class_day_id"
  ED_03__eduops__FNJ_EDU_class_day ||--o{ ED_14__eduops__FNJ_EDU_class_dispatch : "class_day_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_14__eduops__FNJ_EDU_class_dispatch : "staff_person_id"
  ED_03__eduops__FNJ_EDU_class ||--o| ED_03__eduops__FNJ_EDU_class_lesson_sync : "class_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_03__eduops__FNJ_EDU_class_session : "assist_person_id"
  ED_03__eduops__FNJ_EDU_class_day ||--o{ ED_03__eduops__FNJ_EDU_class_session : "class_day_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_03__eduops__FNJ_EDU_class_session : "main_person_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ ED_01__eduops__FNJ_EDU_course : "project_id"
  ED_03__eduops__FNJ_EDU_class ||--o{ ED_02__eduops__FNJ_EDU_form_response : "class_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ ED_02__eduops__FNJ_EDU_form_response : "project_id"
  SY_02__iam__FNJ_IAM_person ||--o| ED_04__eduops__FNJ_EDU_staff : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_04__staffing__FNJ_STF_application : "person_id"
  ED_04__staffing__FNJ_STF_round ||--o{ ED_04__staffing__FNJ_STF_application : "round_id"
  ED_04__staffing__FNJ_STF_application ||--o{ ED_04__staffing__FNJ_STF_assignment : "application_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_04__staffing__FNJ_STF_assignment : "person_id"
  ED_04__staffing__FNJ_STF_seat ||--o{ ED_04__staffing__FNJ_STF_assignment : "seat_id"
  ED_04__staffing__FNJ_STF_role ||--o{ ED_04__staffing__FNJ_STF_role : "alias_of"
  ED_04__staffing__FNJ_STF_seat ||--o{ ED_04__staffing__FNJ_STF_round : "seat_id"
  ED_04__staffing__FNJ_STF_role ||--o{ ED_04__staffing__FNJ_STF_seat : "role_key"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_04__staffing__FNJ_STF_unit_exception : "person_id"
  ED_04__staffing__FNJ_STF_seat ||--o{ ED_04__staffing__FNJ_STF_unit_exception : "seat_id"
  ED_09__survey__response ||--o{ ED_09__survey__answer : "response_id"
  ED_09__survey__form_revision ||--o{ ED_09__survey__campaign : "form_revision_id"
  ED_09__survey__campaign ||--o{ ED_09__survey__campaign_subject : "campaign_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_09__survey__campaign_subject : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_09__survey__form : "created_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_09__survey__form_revision : "created_by_person_id"
  ED_09__survey__form ||--o{ ED_09__survey__form_revision : "form_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_09__survey__form_revision : "published_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ ED_09__survey__form_revision : "updated_by_person_id"
  ED_09__survey__campaign ||--o{ ED_09__survey__response : "campaign_id"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_06__classroom__conn_log : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_06__classroom__gen : "host_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_entry : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_entry : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_entry_history : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_group : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_group : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_calendar_group_history : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_class : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_class : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_03__eduops__FNJ_EDU_class_day_history : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_02__eduops__FNJ_EDU_form_response : "matched_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__eduops__FNJ_EDU_staff : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__staffing__FNJ_STF_application : "decided_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__staffing__FNJ_STF_assignment : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__staffing__FNJ_STF_round : "closed_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__staffing__FNJ_STF_round : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ ED_04__staffing__FNJ_STF_unit_exception : "created_by_person_id (값)"
  ED_02__L_temp_gh2026_class ||--o{ ED_02__L_temp_gh2026_application : "ManyToOne"
  ED_02__L_temp_gh2026_teacher ||--o{ ED_02__L_temp_gh2026_application : "ManyToOne"
```

### TP 강사·인력풀

모듈: **TP-01** 강사 정보(2) · **TP-02** 모집·계약(2) · **TP-03** 서류·자격 확인(8) · **TP-04** 배정 이력·일정(2) · **TP-05** 평가·관리(3) · **TP-07** 강사비 정산(3)

```mermaid
erDiagram
  direction LR
  TP_01__eduops__FNJ_EDU_teacher_directory {
    int person_id PK, FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_01__ins__FNJ_INS_instructor_profile {
    int person_id PK, FK
    enum kind "코드 C09 강사 역할·자격 후보"
    enum affiliation_type "코드 C04 기관 유형 후보"
    varchar school_code FK "코드 M06 기관 키 참조"
    int agency_id FK
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_02__ins__FNJ_INS_program {
    int program_id PK
    enum state "코드 M10 교육 프로그램"
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
  }
  TP_02__ins__FNJ_INS_program_requirement {
    int id PK
    int program_id FK
    varchar item_code FK
  }
  TP_03__ins__FNJ_INS_compliance_item {
    varchar code PK
    enum type "코드 C15 정보 등급·보호 속성 후보"
  }
  TP_03__ins__FNJ_INS_compliance_record {
    int id PK
    enum status "코드 DOC_CHECK_RESULT 강사 제출서류 검수"
    int person_id FK
    varchar item_code FK
    int verified_by_person_id "값→iam.FNJ_IAM_person"
    int submitted_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_03__ins__FNJ_INS_doc_campaign {
    int id PK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_03__ins__FNJ_INS_doc_campaign_item {
    int id PK
    int campaign_id FK
    varchar item_code FK
  }
  TP_03__ins__FNJ_INS_doc_import_row {
    int id PK
    int campaign_id FK
    int request_id FK
    int matched_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_03__ins__FNJ_INS_doc_request {
    int id PK
    int campaign_id FK
    int person_id FK
  }
  TP_03__ins__FNJ_INS_doc_submission {
    int id PK
    varchar status "코드 DOC_CHECK_RESULT 강사 제출서류 검수"
    int request_id FK
    int submitted_by_person_id "값→iam.FNJ_IAM_person"
    int reviewed_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_03__ins__FNJ_INS_person_requirement {
    int id PK
    int person_id FK
    varchar item_code FK
    int requested_by_person_id "값→iam.FNJ_IAM_person"
    int resolved_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_04__ins__FNJ_INS_enrollment {
    int enrollment_id PK
    varchar role "코드 C09 강사 역할·자격"
    enum state "코드 TEACHER_STATUS 강사 상태"
    int person_id FK
    int program_id FK
    int approved_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_04__L_FNJ_teacher_project {
    int seq PK
    varchar project_code "코드 M05 사업·수행건 후보"
    varchar teacher_state "코드 TEACHER_STATUS 강사 상태 후보"
  }
  TP_05__L_24DB_board_tc {
    _ no_key
  }
  TP_05__L_25DB_board_tc {
    _ no_key
  }
  TP_05__L_FNJ_teacher_monitoring_cache {
    int teacher_seq PK
  }
  TP_07__eduops__FNJ_EDU_settlement_extra {
    int id PK
    int project_id FK
    int person_id FK
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_07__eduops__FNJ_EDU_settlement_lock {
    int id PK
    int project_id FK
    int locked_by_person_id "값→iam.FNJ_IAM_person"
  }
  TP_07__ins__FNJ_INS_bank_account {
    int id PK
    varchar bank_code FK "코드 BANK_CODE 은행 코드"
    int person_id FK
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  PJ_01__eduops__FNJ_EDU_project {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  CR_01__ins__FNJ_INS_agency_master {
    _ outside
  }
  SY_01__ins__FNJ_INS_bank_master {
    _ outside
  }
  CR_02__ins__FNJ_INS_school_master {
    _ outside
  }
  PJ_01__registry__FNJ_REG_engagement {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person ||--o{ TP_07__eduops__FNJ_EDU_settlement_extra : "person_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ TP_07__eduops__FNJ_EDU_settlement_extra : "project_id"
  PJ_01__eduops__FNJ_EDU_project ||--o{ TP_07__eduops__FNJ_EDU_settlement_lock : "project_id"
  SY_02__iam__FNJ_IAM_person ||--o| TP_01__eduops__FNJ_EDU_teacher_directory : "person_id"
  SY_01__ins__FNJ_INS_bank_master ||--o{ TP_07__ins__FNJ_INS_bank_account : "bank_code"
  SY_02__iam__FNJ_IAM_person ||--o{ TP_07__ins__FNJ_INS_bank_account : "person_id"
  TP_03__ins__FNJ_INS_compliance_item ||--o{ TP_03__ins__FNJ_INS_compliance_record : "item_code"
  SY_02__iam__FNJ_IAM_person ||--o{ TP_03__ins__FNJ_INS_compliance_record : "person_id"
  TP_03__ins__FNJ_INS_doc_campaign ||--o{ TP_03__ins__FNJ_INS_doc_campaign_item : "campaign_id"
  TP_03__ins__FNJ_INS_compliance_item ||--o{ TP_03__ins__FNJ_INS_doc_campaign_item : "item_code"
  TP_03__ins__FNJ_INS_doc_campaign ||--o{ TP_03__ins__FNJ_INS_doc_import_row : "campaign_id"
  TP_03__ins__FNJ_INS_doc_request ||--o{ TP_03__ins__FNJ_INS_doc_import_row : "request_id"
  TP_03__ins__FNJ_INS_doc_campaign ||--o{ TP_03__ins__FNJ_INS_doc_request : "campaign_id"
  SY_02__iam__FNJ_IAM_person ||--o{ TP_03__ins__FNJ_INS_doc_request : "person_id"
  TP_03__ins__FNJ_INS_doc_request ||--o{ TP_03__ins__FNJ_INS_doc_submission : "request_id"
  SY_02__iam__FNJ_IAM_person ||--o{ TP_04__ins__FNJ_INS_enrollment : "person_id"
  TP_02__ins__FNJ_INS_program ||--o{ TP_04__ins__FNJ_INS_enrollment : "program_id"
  CR_01__ins__FNJ_INS_agency_master ||--o{ TP_01__ins__FNJ_INS_instructor_profile : "agency_id"
  SY_02__iam__FNJ_IAM_person ||--o| TP_01__ins__FNJ_INS_instructor_profile : "person_id"
  CR_02__ins__FNJ_INS_school_master ||--o{ TP_01__ins__FNJ_INS_instructor_profile : "school_code"
  TP_03__ins__FNJ_INS_compliance_item ||--o{ TP_03__ins__FNJ_INS_person_requirement : "item_code"
  SY_02__iam__FNJ_IAM_person ||--o{ TP_03__ins__FNJ_INS_person_requirement : "person_id"
  TP_03__ins__FNJ_INS_compliance_item ||--o{ TP_02__ins__FNJ_INS_program_requirement : "item_code"
  TP_02__ins__FNJ_INS_program ||--o{ TP_02__ins__FNJ_INS_program_requirement : "program_id"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_07__eduops__FNJ_EDU_settlement_extra : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_07__eduops__FNJ_EDU_settlement_lock : "locked_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_01__eduops__FNJ_EDU_teacher_directory : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_07__ins__FNJ_INS_bank_account : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_compliance_record : "verified_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_compliance_record : "submitted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_doc_campaign : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_doc_import_row : "matched_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_doc_submission : "submitted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_doc_submission : "reviewed_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_04__ins__FNJ_INS_enrollment : "approved_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_01__ins__FNJ_INS_instructor_profile : "updated_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_person_requirement : "requested_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ TP_03__ins__FNJ_INS_person_requirement : "resolved_by_person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ TP_02__ins__FNJ_INS_program : "engagement_slug (값)"
```

### CX CX·시설운영

모듈: **CX-03** 관람객·예약(6)

```mermaid
erDiagram
  CX_03__kioskpass__FNJ_KP_institution {
    varchar institution_code PK "코드 M02 사업장 후보"
  }
  CX_03__kioskpass__FNJ_KP_operation_config {
    int config_id PK
    varchar institution_code FK
  }
  CX_03__kioskpass__FNJ_KP_operation_setting {
    varchar institution_code PK, FK
  }
  CX_03__kioskpass__FNJ_KP_session {
    varchar session_id PK
    varchar institution_code FK
  }
  CX_03__kioskpass__FNJ_KP_ticket {
    uuid ticket_id PK
    varchar session_id FK
    varchar institution_code FK
  }
  CX_03__kioskpass__FNJ_KP_ticket_detail {
    int ticket_detail_id PK
    varchar gender "코드 GENDER 성별"
    uuid ticket_id FK
  }
  CX_03__kioskpass__FNJ_KP_institution ||--o{ CX_03__kioskpass__FNJ_KP_operation_config : "institution_code"
  CX_03__kioskpass__FNJ_KP_institution ||--o| CX_03__kioskpass__FNJ_KP_operation_setting : "institution_code"
  CX_03__kioskpass__FNJ_KP_institution ||--o{ CX_03__kioskpass__FNJ_KP_session : "institution_code"
  CX_03__kioskpass__FNJ_KP_institution ||--o{ CX_03__kioskpass__FNJ_KP_ticket : "institution_code"
  CX_03__kioskpass__FNJ_KP_session ||--o{ CX_03__kioskpass__FNJ_KP_ticket : "session_id"
  CX_03__kioskpass__FNJ_KP_ticket ||--o{ CX_03__kioskpass__FNJ_KP_ticket_detail : "ticket_id"
```

### PD 제품·교구·장비·물류

모듈: **PD-05** 배송·회수(1) · **PD-08** 설치·사후관리(10)

```mermaid
erDiagram
  PD_05__eduops__FNJ_EDU_class_logistics {
    int id PK
    int class_id FK
    int staff_person_id FK
  }
  PD_08__L_Address {
    _ no_key
  }
  PD_08__L_Application {
    _ no_key
  }
  PD_08__L_Deployment {
    _ no_key
  }
  PD_08__L_DeploymentLog {
    _ no_key
  }
  PD_08__L_Device {
    _ no_key
  }
  PD_08__L_DeviceModel {
    _ no_key
  }
  PD_08__L_DeviceSize {
    _ no_key
  }
  PD_08__L_Installation {
    _ no_key
  }
  PD_08__L_QrCode {
    col qrCode PK
  }
  PD_08__L_Version {
    _ no_key
  }
  ED_03__eduops__FNJ_EDU_class {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  ED_03__eduops__FNJ_EDU_class ||--o{ PD_05__eduops__FNJ_EDU_class_logistics : "class_id"
  SY_02__iam__FNJ_IAM_person ||--o{ PD_05__eduops__FNJ_EDU_class_logistics : "staff_person_id"
  PD_08__L_Application ||--o{ PD_08__L_Version : "ManyToOne"
  PD_08__L_Address ||--o{ PD_08__L_DeploymentLog : "ManyToOne"
  PD_08__L_Deployment ||--o{ PD_08__L_DeploymentLog : "ManyToOne"
  PD_08__L_Device ||--o{ PD_08__L_DeploymentLog : "ManyToOne"
  PD_08__L_Address ||--o{ PD_08__L_Deployment : "ManyToOne"
  PD_08__L_Device ||--o{ PD_08__L_Deployment : "ManyToOne"
  PD_08__L_QrCode ||--o{ PD_08__L_Device : "OneToOne"
  PD_08__L_DeviceModel ||--o{ PD_08__L_DeviceSize : "ManyToOne"
  PD_08__L_Device ||--o{ PD_08__L_QrCode : "OneToOne"
  PD_08__L_Application ||--o{ PD_08__L_Installation : "ManyToOne"
  PD_08__L_Device ||--o{ PD_08__L_Installation : "ManyToOne"
  PD_08__L_Version ||--o{ PD_08__L_Installation : "ManyToOne"
```

### DV 개발·제작

모듈: **DV-07** 자사 서비스 운영(11)

```mermaid
erDiagram
  DV_07__L_DrawingDataModel {
    col id PK
  }
  DV_07__L_KI_library_rfid {
    increment id PK
  }
  DV_07__L_ObjectModel {
    col id PK
  }
  DV_07__L_PS_odinol_brain_level_status {
    _ no_key
  }
  DV_07__L_PS_odinol_brain_test_log {
    _ no_key
  }
  DV_07__L_PS_odinol_health_test_log {
    _ no_key
  }
  DV_07__L_PS_odinol_user {
    col gender "코드 GENDER 성별 후보"
  }
  DV_07__L_ScoreboardModel {
    col id PK
  }
  DV_07__L_SeniorData {
    col id PK
  }
  DV_07__L_TeacherTest {
    col seq PK
  }
  DV_07__L_UNITY_racing_quiz {
    col id PK
  }
```

### GW 전자결재·협업

모듈: **GW-01** 전자결재(9) · **GW-03** 문서 관리(3) · **GW-05** 주간업무보고(5) · **GW-06** 게시판·일정·회의(15) · **GW-07** 알림(7)

```mermaid
erDiagram
  direction LR
  GW_01__wf__FNJ_WF_attachment {
    int attachment_id PK
    int uploaded_by_person_id "값→iam.FNJ_IAM_person"
    int removed_by_person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_audit_event {
    bigint audit_event_id PK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_doc {
    int doc_id PK
    varchar doc_type "코드 C14 문서 종류"
    int site_id FK "코드 M02 사업장 키 참조"
    int legal_entity_id FK "코드 M01 법인 키 참조"
    int org_unit_id FK "코드 M03 조직·직무·직책 키 참조"
    varchar status "코드 C13 결재 상태"
    varchar retention_class "코드 RETENTION_PERIOD 서류 보존 기간"
    int author_person_id "값→iam.FNJ_IAM_person"
    int subject_person_id "값→iam.FNJ_IAM_person"
    int subject_employment_id FK
    int attribution_assignment_id FK
    varchar engagement_slug "값→registry.FNJ_REG_engagement"
  }
  GW_01__wf__FNJ_WF_doc_print {
    int doc_print_id PK
    int doc_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_doc_revision {
    int doc_revision_id PK
    int doc_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_doc_step {
    int doc_step_id PK
    varchar step_role "코드 C13 결재 상태"
    varchar state "코드 C13 결재 상태"
    int doc_id FK
    int assignee_person_id "값→iam.FNJ_IAM_person"
    int acted_by_person_id "값→iam.FNJ_IAM_person"
    int revision FK
  }
  GW_01__wf__FNJ_WF_doc_view_log {
    bigint view_log_id PK
    int doc_id FK
    int viewer_person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_notification {
    bigint notification_id PK
    varchar channel "코드 SEND_CHANNEL 발신 채널"
    int doc_id FK
    int person_id "값→iam.FNJ_IAM_person"
  }
  GW_01__wf__FNJ_WF_setting {
    varchar key PK
    int updated_by_person_id "값→iam.FNJ_IAM_person"
  }
  GW_03__L_24DB_upload_file {
    _ no_key
  }
  GW_03__L_25DB_upload_file {
    _ no_key
  }
  GW_03__L_FNJ_upload_file {
    int seq PK
  }
  GW_05__weekly__FNJ_WEEKLY_ai_run {
    int ai_run_id PK
    varchar status "코드 AI_REQUEST_STATUS AI 요청 상태 후보"
    int report_id FK
    int requested_by_person_id "값→iam.FNJ_IAM_person"
  }
  GW_05__weekly__FNJ_WEEKLY_day {
    int day_id PK
    int report_id FK
  }
  GW_05__weekly__FNJ_WEEKLY_refine_turn {
    int turn_id PK
    int ai_run_id FK
    int person_id "값→iam.FNJ_IAM_person"
  }
  GW_05__weekly__FNJ_WEEKLY_report {
    int report_id PK
    int person_id "값→iam.FNJ_IAM_person"
    int doc_id FK
  }
  GW_05__weekly__FNJ_WEEKLY_suggestion {
    int suggestion_id PK
    int report_id FK
    int ai_run_id FK
  }
  GW_06__L_24DB_board_op_coop {
    _ no_key
  }
  GW_06__L_24DB_board_op_coop_reply {
    col seq PK
  }
  GW_06__L_24DB_board_op_csu {
    _ no_key
  }
  GW_06__L_24DB_board_op_csu_reply {
    col seq PK
  }
  GW_06__L_25DB_board_op_coop {
    _ no_key
  }
  GW_06__L_25DB_board_op_coop_reply {
    col seq PK
  }
  GW_06__L_25DB_board_op_csu {
    _ no_key
  }
  GW_06__L_25DB_board_op_csu_reply {
    col seq PK
  }
  GW_06__L_FNJ_board_notice {
    int seq PK
  }
  GW_06__L_FNJ_board_op_coop {
    int seq PK
  }
  GW_06__L_FNJ_board_op_coop_reply {
    int seq PK
  }
  GW_06__L_FNJ_board_project_notice {
    int seq PK
  }
  GW_06__L_FNJ_company_board_notice {
    int seq PK
  }
  GW_06__L_Notice {
    col id PK
  }
  GW_06__L_NoticeAttachment {
    col id PK
  }
  GW_07__ntf__FNJ_NTF_delivery {
    bigint delivery_id PK
    varchar channel "코드 SEND_CHANNEL 발신 채널"
    bigint notification_id FK
    bigint message_id FK
  }
  GW_07__ntf__FNJ_NTF_device {
    bigint device_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  GW_07__ntf__FNJ_NTF_message {
    bigint message_id PK
    varchar channel "코드 SEND_CHANNEL 발신 채널"
    int person_id "값→iam.FNJ_IAM_person"
  }
  GW_07__ntf__FNJ_NTF_notification {
    bigint notification_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  GW_07__ntf__FNJ_NTF_preference {
    int person_id PK "값→iam.FNJ_IAM_person"
  }
  GW_07__ntf__FNJ_NTF_push_ticket {
    bigint ticket_id PK
    bigint message_id FK
    bigint device_id FK
  }
  GW_07__ntf__FNJ_NTF_site_preference {
    int site_id PK, FK "코드 M02 사업장 키 참조"
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  HR_01__org__FNJ_ORG_assignment {
    _ outside
  }
  HR_02__org__FNJ_ORG_employment {
    _ outside
  }
  MG_04__org__FNJ_ORG_legal_entity {
    _ outside
  }
  HR_01__org__FNJ_ORG_site {
    _ outside
  }
  HR_01__org__FNJ_ORG_unit {
    _ outside
  }
  PJ_01__registry__FNJ_REG_engagement {
    _ outside
  }
  GW_07__ntf__FNJ_NTF_message ||--o{ GW_07__ntf__FNJ_NTF_delivery : "message_id"
  GW_07__ntf__FNJ_NTF_notification ||--o{ GW_07__ntf__FNJ_NTF_delivery : "notification_id"
  GW_07__ntf__FNJ_NTF_device ||--o{ GW_07__ntf__FNJ_NTF_push_ticket : "device_id"
  GW_07__ntf__FNJ_NTF_message ||--o{ GW_07__ntf__FNJ_NTF_push_ticket : "message_id"
  HR_01__org__FNJ_ORG_site ||--o| GW_07__ntf__FNJ_NTF_site_preference : "site_id"
  GW_05__weekly__FNJ_WEEKLY_report ||--o{ GW_05__weekly__FNJ_WEEKLY_ai_run : "report_id"
  GW_05__weekly__FNJ_WEEKLY_report ||--o{ GW_05__weekly__FNJ_WEEKLY_day : "report_id"
  GW_05__weekly__FNJ_WEEKLY_ai_run ||--o{ GW_05__weekly__FNJ_WEEKLY_refine_turn : "ai_run_id"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_05__weekly__FNJ_WEEKLY_report : "doc_id"
  GW_05__weekly__FNJ_WEEKLY_ai_run ||--o{ GW_05__weekly__FNJ_WEEKLY_suggestion : "ai_run_id"
  GW_05__weekly__FNJ_WEEKLY_report ||--o{ GW_05__weekly__FNJ_WEEKLY_suggestion : "report_id"
  HR_01__org__FNJ_ORG_assignment ||--o{ GW_01__wf__FNJ_WF_doc : "attribution_assignment_id"
  MG_04__org__FNJ_ORG_legal_entity ||--o{ GW_01__wf__FNJ_WF_doc : "legal_entity_id"
  HR_01__org__FNJ_ORG_unit ||--o{ GW_01__wf__FNJ_WF_doc : "org_unit_id"
  HR_01__org__FNJ_ORG_site ||--o{ GW_01__wf__FNJ_WF_doc : "site_id"
  HR_02__org__FNJ_ORG_employment ||--o{ GW_01__wf__FNJ_WF_doc : "subject_employment_id"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_01__wf__FNJ_WF_doc_print : "doc_id"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_01__wf__FNJ_WF_doc_revision : "doc_id"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_01__wf__FNJ_WF_doc_step : "doc_id"
  GW_01__wf__FNJ_WF_doc_revision ||--o{ GW_01__wf__FNJ_WF_doc_step : "doc_id,revision"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_01__wf__FNJ_WF_doc_view_log : "doc_id"
  GW_01__wf__FNJ_WF_doc ||--o{ GW_01__wf__FNJ_WF_notification : "doc_id"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_07__ntf__FNJ_NTF_device : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_07__ntf__FNJ_NTF_message : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_07__ntf__FNJ_NTF_notification : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_07__ntf__FNJ_NTF_preference : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_05__weekly__FNJ_WEEKLY_ai_run : "requested_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_05__weekly__FNJ_WEEKLY_refine_turn : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_05__weekly__FNJ_WEEKLY_report : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_attachment : "uploaded_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_attachment : "removed_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_audit_event : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc : "author_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc : "subject_person_id (값)"
  PJ_01__registry__FNJ_REG_engagement ||..o{ GW_01__wf__FNJ_WF_doc : "engagement_slug (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc_print : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc_revision : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc_step : "assignee_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc_step : "acted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_doc_view_log : "viewer_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_notification : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ GW_01__wf__FNJ_WF_setting : "updated_by_person_id (값)"
  GW_06__L_Notice ||--o{ GW_06__L_NoticeAttachment : "ManyToOne"
```

### KM 지식·콘텐츠 자산

모듈: **KM-01** 교안·교육 자료(3) · **KM-03** 사진·영상(1)

```mermaid
erDiagram
  KM_01__eduops__FNJ_EDU_slide_feedback {
    int id PK
    int course_id FK
    int class_id FK
    int person_id "값→iam.FNJ_IAM_person"
    int teacher_seq "값→legacy.FNJ_teacher"
  }
  KM_01__L_24DB_board_psd {
    _ no_key
  }
  KM_01__L_25DB_board_psd {
    _ no_key
  }
  KM_03__L_25DB_board_gallery {
    _ no_key
  }
  ED_03__eduops__FNJ_EDU_class {
    _ outside
  }
  ED_01__eduops__FNJ_EDU_course {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  HR_02__L_FNJ_teacher {
    _ outside
  }
  ED_03__eduops__FNJ_EDU_class ||--o{ KM_01__eduops__FNJ_EDU_slide_feedback : "class_id"
  ED_01__eduops__FNJ_EDU_course ||--o{ KM_01__eduops__FNJ_EDU_slide_feedback : "course_id"
  SY_02__iam__FNJ_IAM_person ||..o{ KM_01__eduops__FNJ_EDU_slide_feedback : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ KM_01__eduops__FNJ_EDU_slide_feedback : "teacher_seq (값)"
```

### AI 데이터·AI

모듈: **AI-05** 에이전트 연결(20)

```mermaid
erDiagram
  direction LR
  AI_05__agent_auth__agent_grant {
    uuid grant_id PK
    uuid decision_id FK
    int person_id "값→iam.FNJ_IAM_person"
    int legacy_seq "값→legacy.FNJ_teacher"
  }
  AI_05__agent_auth__call_log {
    bigint id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__agent_auth__decision {
    uuid decision_id PK
    int person_id "값→iam.FNJ_IAM_person"
    int legacy_seq "값→legacy.FNJ_teacher"
  }
  AI_05__agent_auth__jti {
    varchar slot PK
    varchar issuer PK
    varchar jti PK
  }
  AI_05__agent_auth__outbox {
    uuid event_id PK
    uuid grant_id FK
    uuid decision_id FK
  }
  AI_05__agent_auth__password_recheck {
    uuid recheck_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__agent_auth__unmask_use {
    bigint id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__mcp__browser {
    text slot PK
    text browser_hash PK
  }
  AI_05__mcp__client {
    text slot PK
    text client_id PK
  }
  AI_05__mcp__code {
    text slot PK, FK
    text code_hash PK
    text pending_id FK
    uuid grant_id FK
  }
  AI_05__mcp__event {
    text slot PK
    uuid event_id PK
  }
  AI_05__mcp__family {
    text slot PK, FK
    uuid grant_id PK, FK
    text client_id FK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__mcp__grant_mirror {
    text slot PK
    uuid grant_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__mcp__inbox {
    text slot PK
    uuid event_id PK
  }
  AI_05__mcp__jti {
    text slot PK
    text issuer PK
    text jti PK
  }
  AI_05__mcp__pending {
    text slot PK, FK
    text pending_id PK
    text browser_hash FK
    text client_id FK
  }
  AI_05__mcp__person_budget {
    text slot PK
    int person_id PK "값→iam.FNJ_IAM_person"
  }
  AI_05__mcp__token {
    text slot PK, FK
    text token_hash PK
    uuid grant_id FK
  }
  AI_05__mcp__write_blob {
    text slot PK
    uuid blob_id PK
    int person_id "값→iam.FNJ_IAM_person"
  }
  AI_05__mcp__write_plan {
    text slot PK, FK
    uuid plan_id PK
    int person_id "값→iam.FNJ_IAM_person"
    uuid blob_id FK
  }
  SY_02__iam__FNJ_IAM_person {
    _ outside
  }
  HR_02__L_FNJ_teacher {
    _ outside
  }
  AI_05__agent_auth__decision ||--o{ AI_05__agent_auth__agent_grant : "decision_id"
  AI_05__agent_auth__decision ||--o{ AI_05__agent_auth__outbox : "decision_id"
  AI_05__agent_auth__agent_grant ||--o{ AI_05__agent_auth__outbox : "grant_id"
  AI_05__mcp__grant_mirror ||--o{ AI_05__mcp__code : "slot,grant_id"
  AI_05__mcp__pending ||--o{ AI_05__mcp__code : "slot,pending_id"
  AI_05__mcp__client ||--o{ AI_05__mcp__family : "slot,client_id"
  AI_05__mcp__grant_mirror ||--o| AI_05__mcp__family : "slot,grant_id"
  AI_05__mcp__browser ||--o{ AI_05__mcp__pending : "slot,browser_hash"
  AI_05__mcp__client ||--o{ AI_05__mcp__pending : "slot,client_id"
  AI_05__mcp__family ||--o{ AI_05__mcp__token : "slot,grant_id"
  AI_05__mcp__write_blob ||--o{ AI_05__mcp__write_plan : "slot,blob_id"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__agent_grant : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ AI_05__agent_auth__agent_grant : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__call_log : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__decision : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ AI_05__agent_auth__decision : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__password_recheck : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__unmask_use : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__mcp__family : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__mcp__grant_mirror : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__mcp__person_budget : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__mcp__write_blob : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__mcp__write_plan : "person_id (값)"
```

### SY 시스템·기준정보

모듈: **SY-01** 기준정보(9) · **SY-02** 사용자·권한(22) · **SY-03** 감사 기록(6) · **SY-04** 개인정보·민감정보(3) · **SY-05** 외부 연동(1) · **SY-07** 화면·앱 관리(1) · **SY-09** 자료 이관(6)

```mermaid
erDiagram
  direction LR
  SY_01__eduops__FNJ_EDU_holiday {
    int id PK
  }
  SY_01__ins__FNJ_INS_bank_master {
    varchar code PK "★마스터 키 BANK_CODE 은행 코드"
  }
  SY_01__mst__FNJ_MST_crosswalk {
    varchar source PK
    varchar raw_value PK
    varchar first_release FK
    varchar last_release FK
  }
  SY_01__mst__FNJ_MST_field {
    varchar group_id PK, FK
    varchar field_key PK
    varchar first_release FK
    varchar last_release FK
  }
  SY_01__mst__FNJ_MST_group {
    varchar group_id PK
    varchar first_release FK
    varchar last_release FK
  }
  SY_01__mst__FNJ_MST_group_link {
    varchar link_key PK
    varchar child_group FK
    varchar parent_group FK
    varchar first_release FK
    varchar last_release FK
  }
  SY_01__mst__FNJ_MST_release {
    varchar source_commit PK
  }
  SY_01__mst__FNJ_MST_value {
    varchar code PK "★마스터 키 마스터 코드 거울"
    varchar group_id PK, FK
    varchar field_key PK, FK
    varchar valid_from_release FK
    varchar valid_to_release FK
  }
  SY_01__registry__FNJ_REG_vocab {
    varchar domain PK
    varchar code PK
  }
  SY_02__iam__FNJ_IAM_account {
    int account_id PK
    enum status "코드 PORTAL_USER_STATUS 포털 사용자 상태 후보, ACCOUNT_STATUS 로그인 계정 상태"
    int person_id FK
  }
  SY_02__iam__FNJ_IAM_connector {
    int connector_id PK
    int person_id FK
  }
  SY_02__iam__FNJ_IAM_grant_event {
    bigint grant_event_id PK
    int grant_id FK
    int person_id "값→iam.FNJ_IAM_person"
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__iam__FNJ_IAM_link_request {
    int request_id PK
    int person_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__iam__FNJ_IAM_person {
    int person_id PK
    varchar type_code FK "코드 M04 사람"
    enum status "코드 M04 사람"
  }
  SY_02__iam__FNJ_IAM_person_avatar {
    int person_id PK, FK
  }
  SY_02__iam__FNJ_IAM_person_type {
    varchar code PK "★마스터 키 M04 사람"
  }
  SY_02__iam__FNJ_IAM_phone_verification {
    int id PK
  }
  SY_02__iam__FNJ_IAM_role_grant {
    int grant_id PK
    enum scope_type "코드 X04 역할·권한 범위"
    varchar role "코드 X04 역할·권한 범위"
    int person_id FK
    int granted_by_person_id "값→iam.FNJ_IAM_person"
    int revoked_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__iam__FNJ_IAM_session {
    uuid session_id PK
    int person_id FK
    int legacy_seq "값→legacy.FNJ_teacher"
    int revoked_by_person_id FK
  }
  SY_02__iam__FNJ_IAM_signature {
    int signature_id PK
    varchar status "코드 ESIGN_STATUS 전자서명 상태"
    int person_id FK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__iam__FNJ_IAM_teacher_link {
    int link_id PK
    int person_id FK
    int teacher_seq "값→legacy.FNJ_teacher"
  }
  SY_02__L_DepartmentPermissionAssignment {
    increment id PK
  }
  SY_02__L_FNJ_PM_Assignment {
    increment id PK
    int user_seq "값→legacy.FNJ_teacher"
  }
  SY_02__L_Permission {
    increment id PK
  }
  SY_02__L_TeamMembership {
    increment id PK
  }
  SY_02__L_UserPermissionAssignment {
    increment id PK
  }
  SY_02__L_temp_gh2026_login_attempt {
    increment id PK
  }
  SY_02__L_temp_gh2026_otp {
    increment id PK
  }
  SY_02__org__FNJ_ORG_kb_person_action_off {
    int person_id PK "값→iam.FNJ_IAM_person"
    varchar action PK
    int created_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__org__FNJ_ORG_role_grant {
    int role_grant_id PK
    varchar role "코드 X04 역할·권한 범위"
    int site_id FK "코드 M02 사업장 키 참조"
    int person_id "값→iam.FNJ_IAM_person"
    int granted_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_02__org__FNJ_ORG_unit_card_access {
    int unit_card_access_id PK
    int org_unit_id FK "코드 M03 조직·직무·직책 키 참조"
    int granted_by_person_id "값→iam.FNJ_IAM_person"
    int revoked_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_03__act__FNJ_ACT_command {
    uuid command_id PK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  SY_03__act__FNJ_ACT_entity_rev {
    varchar entity_type PK
    varchar entity_id PK
  }
  SY_03__act__FNJ_ACT_event {
    bigint event_id PK
    int actor_person_id "값→iam.FNJ_IAM_person"
  }
  SY_03__act__FNJ_ACT_event_subject {
    bigint event_id PK
    int person_id PK "값→iam.FNJ_IAM_person"
    varchar role PK
  }
  SY_03__act__FNJ_ACT_observation {
    bigint observation_id PK
  }
  SY_03__act__FNJ_ACT_pending {
    varchar item_type PK
    bigint item_id PK
    varchar consumer PK
  }
  SY_04__iam__FNJ_IAM_compliance_item {
    varchar item_code PK
  }
  SY_04__iam__FNJ_IAM_compliance_record {
    bigint compliance_record_id PK
    int person_id "값→iam.FNJ_IAM_person"
    varchar item_code FK
    int decided_by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_04__ins__FNJ_INS_reveal_log {
    int id PK
    int person_id FK
    int by_person_id "값→iam.FNJ_IAM_person"
  }
  SY_05__registry__FNJ_REG_external_ref {
    int ref_id PK
    varchar entity_id FK
  }
  SY_07__L_FNJ_TEAM_TeamProject {
    increment id PK
  }
  SY_09__org__FNJ_ORG_external_key {
    int external_key_id PK
    int target_id "코드 M03 조직·직무·직책 키 참조 · 값→org.FNJ_ORG_unit"
    varchar source_key "값→legacy.FNJ_TEAM_Department"
  }
  SY_09__staffing__FNJ_STF_import_link {
    int assignment_id PK, FK
    int legacy_assignment_id FK
    int run_id FK
  }
  SY_09__staffing__FNJ_STF_import_run {
    int run_id PK
  }
  SY_09__staffing__FNJ_STF_legacy_import {
    int legacy_assignment_id PK
    int current_assignment_id FK
    int current_application_id FK
    int seat_id FK
    int person_id FK
    int last_changed_run_id FK
  }
  SY_09__staffing__FNJ_STF_legacy_subject {
    int legacy_class_id PK
    varchar school_grade "코드 C06 교육 대상 후보"
    varchar sido "코드 SIDO 시·도"
    int last_changed_run_id FK
  }
  SY_09__staffing__FNJ_STF_subject_sync {
    varchar subject_type PK
    varchar subject_id PK
    bigint aligned_epoch FK
  }
  HR_01__L_FNJ_TEAM_Department {
    _ outside
  }
  HR_02__L_FNJ_teacher {
    _ outside
  }
  HR_01__org__FNJ_ORG_site {
    _ outside
  }
  HR_01__org__FNJ_ORG_unit {
    _ outside
  }
  PJ_01__registry__FNJ_REG_entity {
    _ outside
  }
  ED_04__staffing__FNJ_STF_application {
    _ outside
  }
  ED_04__staffing__FNJ_STF_assignment {
    _ outside
  }
  ED_04__staffing__FNJ_STF_mode_history {
    _ outside
  }
  ED_04__staffing__FNJ_STF_seat {
    _ outside
  }
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_account : "person_id"
  SY_04__iam__FNJ_IAM_compliance_item ||--o{ SY_04__iam__FNJ_IAM_compliance_record : "item_code"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_connector : "person_id"
  SY_02__iam__FNJ_IAM_role_grant ||--o{ SY_02__iam__FNJ_IAM_grant_event : "grant_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_link_request : "person_id"
  SY_02__iam__FNJ_IAM_person_type ||--o{ SY_02__iam__FNJ_IAM_person : "type_code"
  SY_02__iam__FNJ_IAM_person ||--o| SY_02__iam__FNJ_IAM_person_avatar : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_role_grant : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_session : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_session : "revoked_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_signature : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_teacher_link : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_04__ins__FNJ_INS_reveal_log : "person_id"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_crosswalk : "first_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_crosswalk : "last_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_field : "first_release"
  SY_01__mst__FNJ_MST_group ||--o{ SY_01__mst__FNJ_MST_field : "group_id"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_field : "last_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_group : "first_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_group : "last_release"
  SY_01__mst__FNJ_MST_group ||--o{ SY_01__mst__FNJ_MST_group_link : "child_group"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_group_link : "first_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_group_link : "last_release"
  SY_01__mst__FNJ_MST_group ||--o{ SY_01__mst__FNJ_MST_group_link : "parent_group"
  SY_01__mst__FNJ_MST_field ||--o{ SY_01__mst__FNJ_MST_value : "group_id,field_key"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_value : "valid_from_release"
  SY_01__mst__FNJ_MST_release ||--o{ SY_01__mst__FNJ_MST_value : "valid_to_release"
  HR_01__org__FNJ_ORG_site ||--o{ SY_02__org__FNJ_ORG_role_grant : "site_id"
  HR_01__org__FNJ_ORG_unit ||--o{ SY_02__org__FNJ_ORG_unit_card_access : "org_unit_id"
  PJ_01__registry__FNJ_REG_entity ||--o{ SY_05__registry__FNJ_REG_external_ref : "entity_id"
  ED_04__staffing__FNJ_STF_assignment ||--o| SY_09__staffing__FNJ_STF_import_link : "assignment_id"
  SY_09__staffing__FNJ_STF_legacy_import ||--o{ SY_09__staffing__FNJ_STF_import_link : "legacy_assignment_id"
  SY_09__staffing__FNJ_STF_import_run ||--o{ SY_09__staffing__FNJ_STF_import_link : "run_id"
  ED_04__staffing__FNJ_STF_application ||--o{ SY_09__staffing__FNJ_STF_legacy_import : "current_application_id"
  ED_04__staffing__FNJ_STF_assignment ||--o{ SY_09__staffing__FNJ_STF_legacy_import : "current_assignment_id"
  SY_09__staffing__FNJ_STF_import_run ||--o{ SY_09__staffing__FNJ_STF_legacy_import : "last_changed_run_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_09__staffing__FNJ_STF_legacy_import : "person_id"
  ED_04__staffing__FNJ_STF_seat ||--o{ SY_09__staffing__FNJ_STF_legacy_import : "seat_id"
  SY_09__staffing__FNJ_STF_import_run ||--o{ SY_09__staffing__FNJ_STF_legacy_subject : "last_changed_run_id"
  ED_04__staffing__FNJ_STF_mode_history ||--o{ SY_09__staffing__FNJ_STF_subject_sync : "aligned_epoch"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_03__act__FNJ_ACT_command : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_03__act__FNJ_ACT_event : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_03__act__FNJ_ACT_event_subject : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_04__iam__FNJ_IAM_compliance_record : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_04__iam__FNJ_IAM_compliance_record : "decided_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_grant_event : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_grant_event : "actor_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_link_request : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_role_grant : "granted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_role_grant : "revoked_by_person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__iam__FNJ_IAM_session : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__iam__FNJ_IAM_signature : "created_by_person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__iam__FNJ_IAM_teacher_link : "teacher_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_04__ins__FNJ_INS_reveal_log : "by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_kb_person_action_off : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_kb_person_action_off : "created_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_role_grant : "person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_role_grant : "granted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_unit_card_access : "granted_by_person_id (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ SY_02__org__FNJ_ORG_unit_card_access : "revoked_by_person_id (값)"
  HR_01__L_FNJ_TEAM_Department ||--o{ SY_02__L_DepartmentPermissionAssignment : "ManyToOne"
  SY_02__L_Permission ||--o{ SY_02__L_DepartmentPermissionAssignment : "ManyToOne"
  SY_07__L_FNJ_TEAM_TeamProject ||--o{ SY_02__L_DepartmentPermissionAssignment : "ManyToOne"
  SY_07__L_FNJ_TEAM_TeamProject ||--o{ SY_02__L_TeamMembership : "ManyToOne"
  HR_02__L_FNJ_teacher ||--o{ SY_02__L_TeamMembership : "ManyToOne"
  SY_02__L_Permission ||--o{ SY_02__L_UserPermissionAssignment : "ManyToOne"
  SY_07__L_FNJ_TEAM_TeamProject ||--o{ SY_02__L_UserPermissionAssignment : "ManyToOne"
  HR_02__L_FNJ_teacher ||--o{ SY_02__L_UserPermissionAssignment : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||--o{ SY_02__L_FNJ_PM_Assignment : "ManyToOne"
  HR_02__L_FNJ_teacher ||--o{ SY_02__L_FNJ_PM_Assignment : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||..o{ SY_09__org__FNJ_ORG_external_key : "source_key (값)"
  HR_01__org__FNJ_ORG_unit ||..o{ SY_09__org__FNJ_ORG_external_key : "target_id (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__L_FNJ_PM_Assignment : "user_seq (값)"
```

## 4. 마스터·공통코드 칸

우리 마스터·공통코드(`master-code/common_code.json`)가 어느 모듈의 어느 칸에 들어가는지. ★ 는 그 코드의 원장인 **마스터 표의 키**. 도메인 표는 `mst` 에 FK 를 걸지 않으므로 이 칸들은 ERD 선으로는 안 보인다 — 개발할 때 코드 값을 이 사전에 맞춘다. 대응표는 [code_links.py](../../scripts/code_links.py)(코드 반영 분포도 [05-코드매칭.md](05-코드매칭.md)와 같은 표).

| 코드 | 이름 | 마스터 키(원장) | 쓰는 칸 (모듈) |
|---|---|---|---|
| `ABSENCE_TYPE` | 휴직 종류 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `ACCOUNT_STATUS` | 로그인 계정 상태 | — | `iam.FNJ_IAM_account.status` (SY-02) |
| `AI_REQUEST_STATUS` | AI 요청 상태 | — | `weekly.FNJ_WEEKLY_ai_run.status` (GW-05) 후보 |
| `ASSIGN_STATUS` | 수업 배정 상태 | — | `staffing.FNJ_STF_application.status` (ED-04)<br/>`staffing.FNJ_STF_assignment.end_reason` (ED-04) 후보 |
| `ATTEND_SCOPE` | ERP 근태 대상 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `BANK_CODE` | 은행 코드 | ★ `ins.FNJ_INS_bank_master.code` (SY-01) | `fin.FNJ_FIN_bank_change.bank_code` (FI-06)<br/>`ins.FNJ_INS_bank_account.bank_code` (TP-07) |
| `C03` | 수행건 단계 | — | `registry.FNJ_REG_engagement.stage` (PJ-01) |
| `C04` | 기관 유형 | — | `ins.FNJ_INS_instructor_profile.affiliation_type` (TP-01) 후보<br/>`ins.FNJ_INS_school_master.level` (CR-02) 후보<br/>`legacy.FNJ_institution.category` (CR-01) 후보 |
| `C05` | 지역·권역 | — | `eduops.FNJ_EDU_class.region` (ED-03) 후보<br/>`legacy.FNJ_teacher.desired_sido1` (HR-02) 후보<br/>`registry.FNJ_REG_engagement.region` (PJ-01) 후보 |
| `C06` | 교육 대상 | — | `eduops.FNJ_EDU_class.school_level` (ED-03)<br/>`eduops.FNJ_EDU_class.grade` (ED-03)<br/>`eduops.FNJ_EDU_course.target_type` (ED-01) 후보<br/>`legacy.FNJ_class.school_grade` (ED-03) 후보<br/>`legacy.FNJ_institution.school_level` (CR-01) 후보<br/>`legacy.FNJ_teacher_assignment.school_grade` (ED-04) 후보<br/>`legacy.temp_gh2026_class.school_grade` (ED-02) 후보<br/>`staffing.FNJ_STF_legacy_subject.school_grade` (SY-09) 후보 |
| `C07` | 교육 방식·운영 형태 | — | `eduops.FNJ_EDU_class.module_type` (ED-03) 후보<br/>`eduops.FNJ_EDU_class.main_delivery_mode` (ED-03)<br/>`eduops.FNJ_EDU_class.assist_delivery_mode` (ED-03)<br/>`eduops.FNJ_EDU_class.class_mode` (ED-03) |
| `C09` | 강사 역할·자격 | — | `ins.FNJ_INS_enrollment.role` (TP-04)<br/>`ins.FNJ_INS_instructor_profile.kind` (TP-01) 후보<br/>`staffing.FNJ_STF_role.assignee_kind` (ED-04) |
| `C10` | 고용·지급 구분 | ★ `mst.FNJ_MST_value.code` (SY-01) | `legacy.FNJ_teacher.work_type_sub` (HR-02) 후보<br/>`org.FNJ_ORG_employment.employment_type` (HR-02) |
| `C11` | 재직 상태 | ★ `mst.FNJ_MST_value.code` (SY-01) | `legacy.FNJ_teacher.teacher_state` (HR-02) 후보 |
| `C12` | 근태·휴가 | ★ `mst.FNJ_MST_value.code` (SY-01)<br/>★ `hr.FNJ_HR_vacation_type.type` (HR-09) | `hr.FNJ_HR_attendance.state` (HR-04)<br/>`hr.FNJ_HR_vacation.vacation_type` (HR-09) |
| `C13` | 결재 상태 | ★ `mst.FNJ_MST_value.code` (SY-01) | `wf.FNJ_WF_doc.status` (GW-01)<br/>`wf.FNJ_WF_doc_step.step_role` (GW-01)<br/>`wf.FNJ_WF_doc_step.state` (GW-01) |
| `C14` | 문서 종류 | — | `registry.FNJ_REG_entity.kind` (PJ-01) 후보<br/>`wf.FNJ_WF_doc.doc_type` (GW-01) |
| `C15` | 정보 등급·보호 속성 | — | `ins.FNJ_INS_compliance_item.type` (TP-03) 후보 |
| `CHECK_SEVERITY` | 근태 검증 등급 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `CLASS_PLAN_STATUS` | 수업 편성 상태 | — | `eduops.FNJ_EDU_class.status` (ED-03) |
| `CLASS_REQUEST_STATUS` | 수업 신청 처리 상태 | — | `eduops.FNJ_EDU_class.intake_source` (ED-03) 후보 |
| `CLASS_STATUS` | 수업 실행 상태 | — | `classroom.class_room.state` (ED-06) 후보<br/>`classroom.class_run.state` (ED-06) |
| `CLOSE_STATUS` | 월 마감 상태 | ★ `mst.FNJ_MST_value.code` (SY-01) | `hr.FNJ_HR_month_close.state` (HR-04) |
| `COMPENSATION_TYPE` | 보상 방식 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `CONSULT_RESULT` | 상담 결과 | — | `consult.FNJ_CST_session.status` (CR-03) 후보 |
| `CONSULT_TYPE` | 상담 유형 | ★ `consult.FNJ_CST_program.code` (CR-03) | `consult.FNJ_CST_session.program_code` (CR-03) |
| `DOC_CHECK_RESULT` | 강사 제출서류 검수 | — | `ins.FNJ_INS_compliance_record.status` (TP-03)<br/>`ins.FNJ_INS_doc_submission.status` (TP-03) |
| `DUAL_JOB` | 겸직 여부 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `ESIGN_STATUS` | 전자서명 상태 | — | `iam.FNJ_IAM_signature.status` (SY-02) |
| `FAMILY_RELATION` | 가족 관계 | — | `hr.FNJ_HR_emergency_contact.relation` (HR-02)<br/>`legacy.FNJ_camp_guardian.relation` (ED-05) 후보 |
| `GENDER` | 성별 | — | `kioskpass.FNJ_KP_ticket_detail.gender` (CX-03)<br/>`legacy.24DB_board_zone_log.gender` (ED-03) 후보<br/>`legacy.25DB_board_zone_log.gender` (ED-03) 후보<br/>`legacy.PS_odinol_user.gender` (DV-07) 후보 |
| `GRANT_EXPENSE_ITEM` | 보조사업 비목 | — | `eduops.FNJ_EDU_class_session.pay_category` (ED-03) 후보 |
| `HOLIDAY_YN` | 사업장 날 구분 · 공휴일 여부 | ★ `mst.FNJ_MST_value.code` (SY-01) | `hr.FNJ_HR_holiday.kind` (HR-10)<br/>`hr.FNJ_HR_overtime.day_kind` (HR-04) |
| `HR_CHANGE_TYPE` | 인사 발령·변동 종류 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `INSURANCE_COVERAGE` | 4대보험 적용 판정 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `LABOR_COST_TYPE` | 노무비 구분 | — | `eduops.FNJ_EDU_class_session.pay_category` (ED-03) 후보 |
| `LEARNER_ATTENDANCE` | 학습자 출결 | — | `classroom.participant.status` (ED-06) 후보 |
| `M01` | 법인 | ★ `org.FNJ_ORG_legal_entity.code` (MG-04) | `fin.FNJ_FIN_payment_method.legal_entity_id` (FI-05) → 키 참조<br/>`org.FNJ_ORG_employment.legal_entity_id` (HR-02) → 키 참조<br/>`org.FNJ_ORG_site.legal_entity_id` (HR-01) → 키 참조<br/>`wf.FNJ_WF_doc.legal_entity_id` (GW-01) → 키 참조 |
| `M02` | 사업장 | ★ `mst.FNJ_MST_value.code` (SY-01)<br/>★ `org.FNJ_ORG_site.code` (HR-01) | `hr.FNJ_HR_month_close.site_id` (HR-04) → 키 참조<br/>`hr.FNJ_HR_overtime.site_id` (HR-04) → 키 참조<br/>`kioskpass.FNJ_KP_institution.institution_code` (CX-03) 후보<br/>`ntf.FNJ_NTF_site_preference.site_id` (GW-07) → 키 참조<br/>`org.FNJ_ORG_role_grant.site_id` (SY-02) → 키 참조<br/>`org.FNJ_ORG_site.kind` (HR-01)<br/>`org.FNJ_ORG_site_engagement.site_id` (PJ-01) → 키 참조<br/>`org.FNJ_ORG_unit.site_id` (HR-01) → 키 참조<br/>`wf.FNJ_WF_doc.site_id` (GW-01) → 키 참조 |
| `M03` | 조직·직무·직책 | ★ `mst.FNJ_MST_value.code` (SY-01)<br/>★ `org.FNJ_ORG_job_code.code` (HR-01)<br/>★ `org.FNJ_ORG_unit.code` (HR-01) | `legacy.FNJ_teacher.department_position` (HR-02) 후보<br/>`org.FNJ_ORG_assignment.org_unit_id` (HR-01) → 키 참조<br/>`org.FNJ_ORG_assignment.position_code` (HR-01)<br/>`org.FNJ_ORG_employment.grade_code` (HR-02)<br/>`org.FNJ_ORG_external_key.target_id` (SY-09) → 키 참조<br/>`org.FNJ_ORG_job_code.type` (HR-01)<br/>`org.FNJ_ORG_unit.kind` (HR-01)<br/>`org.FNJ_ORG_unit_card_access.org_unit_id` (SY-02) → 키 참조<br/>`org.FNJ_ORG_unit_change.org_unit_id` (HR-01) → 키 참조<br/>`wf.FNJ_WF_doc.org_unit_id` (GW-01) → 키 참조 |
| `M04` | 사람 | ★ `mst.FNJ_MST_value.code` (SY-01)<br/>★ `iam.FNJ_IAM_person_type.code` (SY-02) | `iam.FNJ_IAM_person.type_code` (SY-02)<br/>`iam.FNJ_IAM_person.status` (SY-02)<br/>`legacy.FNJ_teacher.teacher_type` (HR-02) 후보 |
| `M05` | 사업·수행건 | — | `eduops.FNJ_EDU_project.code` (PJ-01) 후보<br/>`legacy.FNJ_project_info.project_code` (PJ-01) 후보<br/>`legacy.FNJ_teacher_project.project_code` (TP-04) 후보<br/>`registry.FNJ_REG_entity.kind` (PJ-01)<br/>`registry.FNJ_REG_entity.status` (PJ-01) |
| `M06` | 기관 | ★ `ins.FNJ_INS_school_master.code` (CR-02) | `edu.FNJ_EDU_account.school_code` (ED-13)<br/>`ins.FNJ_INS_instructor_profile.school_code` (TP-01) → 키 참조<br/>`registry.FNJ_REG_entity.kind` (PJ-01) 후보 |
| `M08` | 계정과목 | ★ `fin.FNJ_FIN_account.account_code` (FI-01) | `fin.FNJ_FIN_account.accounting_code` (FI-01)<br/>`fin.FNJ_FIN_expense_bundle.account_code` (FI-05) → 키 참조<br/>`fin.FNJ_FIN_expense_item.account_code` (FI-05) → 키 참조<br/>`fin.FNJ_FIN_purpose.purpose_code` (FI-01) 후보<br/>`fin.FNJ_FIN_purpose.account_code` (FI-01) → 키 참조 |
| `M09` | 매출 계약 | — | `registry.FNJ_REG_engagement.kind` (PJ-01)<br/>`registry.FNJ_REG_engagement.outcome` (PJ-01) 후보 |
| `M10` | 교육 프로그램 | — | `eduops.FNJ_EDU_course.target_type` (ED-01) 후보<br/>`ins.FNJ_INS_program.state` (TP-02) |
| `M12` | 지출수단 | ★ `fin.FNJ_FIN_card_issuer.issuer_code` (FI-05) | `fin.FNJ_FIN_card_txn.issuer_code` (FI-05)<br/>`fin.FNJ_FIN_import_batch.issuer_code` (FI-05)<br/>`fin.FNJ_FIN_payment_method.kind` (FI-05)<br/>`fin.FNJ_FIN_payment_method.issuer_code` (FI-05) → 키 참조<br/>`fin.FNJ_FIN_payment_method.card_kind` (FI-05) |
| `OVERTIME_CHECK` | 연장근로 사후 확인 | ★ `mst.FNJ_MST_value.code` (SY-01) | `hr.FNJ_HR_overtime.status` (HR-04) 후보 |
| `OVERTIME_TYPE` | 연장·휴일근로 구분 | ★ `mst.FNJ_MST_value.code` (SY-01) | `hr.FNJ_HR_overtime.day_kind` (HR-04) |
| `PAY_ITEM` | 급여 기준 항목 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `PORTAL_USER_STATUS` | 포털 사용자 상태 | — | `iam.FNJ_IAM_account.status` (SY-02) 후보 |
| `PROOF_TYPE` | 지출 증빙 종류 | — | `fin.FNJ_FIN_expense_bundle.evidence_type` (FI-05)<br/>`fin.FNJ_FIN_expense_item.evidence_type` (FI-05) |
| `REQUEST_STATUS` | 신청 상태 | — | `fin.FNJ_FIN_bank_change.state` (FI-06) 후보<br/>`hr.FNJ_HR_overtime.status` (HR-04)<br/>`hr.FNJ_HR_vacation.state` (HR-09) |
| `RESIGN_REASON` | 퇴사 사유 | ★ `mst.FNJ_MST_value.code` (SY-01) | `org.FNJ_ORG_assignment.reason` (HR-01) 후보 |
| `RETENTION_PERIOD` | 서류 보존 기간 | — | `wf.FNJ_WF_doc.retention_class` (GW-01) |
| `SALES_STAGE` | 영업 단계 | — | `registry.FNJ_REG_engagement.stage` (PJ-01)<br/>`registry.FNJ_REG_engagement.outcome` (PJ-01) |
| `SEND_CHANNEL` | 발신 채널 | — | `legacy.FNJ_MSG_Send.message_type` (CR-06) 후보<br/>`ntf.FNJ_NTF_delivery.channel` (GW-07)<br/>`ntf.FNJ_NTF_message.channel` (GW-07)<br/>`wf.FNJ_WF_notification.channel` (GW-01) |
| `SIDO` | 시·도 | — | `ins.FNJ_INS_school_master.office_code` (CR-02) 후보<br/>`legacy.24DB_board_zone_log.sido` (ED-03) 후보<br/>`legacy.25DB_board_zone_log.sido` (ED-03) 후보<br/>`legacy.FNJ_institution.sido` (CR-01)<br/>`legacy.FNJ_teacher.desired_sido1` (HR-02) 후보<br/>`staffing.FNJ_STF_legacy_subject.sido` (SY-09) |
| `SITE_OPEN_TYPE` | 개관 여부 | ★ `mst.FNJ_MST_value.code` (SY-01) | `hr.FNJ_HR_holiday.kind` (HR-10) 후보 |
| `TEACHER_STATUS` | 강사 상태 | — | `ins.FNJ_INS_enrollment.state` (TP-04)<br/>`legacy.FNJ_teacher.teacher_state` (HR-02) 후보<br/>`legacy.FNJ_teacher_project.teacher_state` (TP-04) 후보 |
| `WORK_REASON` | 근무 사유 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `WORK_SHIFT` | 화폐박물관 근무조 | ★ `mst.FNJ_MST_value.code` (SY-01) | — |
| `X04` | 역할·권한 범위 | ★ `mst.FNJ_MST_value.code` (SY-01) | `iam.FNJ_IAM_role_grant.scope_type` (SY-02)<br/>`iam.FNJ_IAM_role_grant.role` (SY-02)<br/>`org.FNJ_ORG_role_grant.role` (SY-02) |

## 5. 레거시 ↔ 새 시스템 다리

사람 번호가 둘(레거시 `FNJ_teacher.seq` / IAM `person_id`), 조직이 둘(레거시 부서 / `org.unit`)이라 다리 표로 잇는다. 레거시 번호를 아직 쓰는 새 시스템 표도 함께 그렸다.

```mermaid
erDiagram
  direction LR
  AI_05__agent_auth__agent_grant {
    uuid grant_id PK
    uuid decision_id FK
    int person_id
    int legacy_seq
  }
  AI_05__agent_auth__decision {
    uuid decision_id PK
    int person_id
    int legacy_seq
  }
  KM_01__eduops__FNJ_EDU_slide_feedback {
    int id PK
    int person_id
    int teacher_seq
  }
  HR_04__hr__FNJ_HR_attendance {
    bigint id PK
    int user_seq
    int legacy_seq
  }
  HR_09__hr__FNJ_HR_vacation {
    bigint id PK
    int user_seq
    int legacy_seq
  }
  HR_09__hr__FNJ_HR_vacation_type {
    int id PK
    int legacy_seq
  }
  SY_02__iam__FNJ_IAM_person {
    int person_id PK
  }
  SY_02__iam__FNJ_IAM_session {
    uuid session_id PK
    int person_id FK
    int legacy_seq
    int revoked_by_person_id FK
  }
  SY_02__iam__FNJ_IAM_teacher_link {
    int link_id PK
    int person_id FK
    int teacher_seq
  }
  SY_02__L_FNJ_PM_Assignment {
    increment id PK
    int user_seq
  }
  HR_01__L_FNJ_TEAM_Department {
    increment id PK
  }
  SY_07__L_FNJ_TEAM_TeamProject {
    increment id PK
  }
  HR_04__L_FNJ_employee_attendance {
    col seq PK
    int user_seq
  }
  HR_02__L_FNJ_teacher {
    col seq PK
  }
  SY_09__org__FNJ_ORG_external_key {
    int external_key_id PK
    int target_id
    varchar source_key
  }
  HR_01__org__FNJ_ORG_unit {
    int org_unit_id PK
    int parent_id FK
  }
  AI_05__agent_auth__decision ||--o{ AI_05__agent_auth__agent_grant : "decision_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_session : "person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_session : "revoked_by_person_id"
  SY_02__iam__FNJ_IAM_person ||--o{ SY_02__iam__FNJ_IAM_teacher_link : "person_id"
  HR_01__org__FNJ_ORG_unit ||--o{ HR_01__org__FNJ_ORG_unit : "parent_id"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__agent_grant : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ AI_05__agent_auth__agent_grant : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ AI_05__agent_auth__decision : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ AI_05__agent_auth__decision : "legacy_seq (값)"
  SY_02__iam__FNJ_IAM_person ||..o{ KM_01__eduops__FNJ_EDU_slide_feedback : "person_id (값)"
  HR_02__L_FNJ_teacher ||..o{ KM_01__eduops__FNJ_EDU_slide_feedback : "teacher_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_04__hr__FNJ_HR_attendance : "user_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_04__hr__FNJ_HR_attendance : "legacy_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation : "user_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation : "legacy_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_09__hr__FNJ_HR_vacation_type : "legacy_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__iam__FNJ_IAM_session : "legacy_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__iam__FNJ_IAM_teacher_link : "teacher_seq (값)"
  HR_01__L_FNJ_TEAM_Department ||--o{ HR_01__L_FNJ_TEAM_Department : "ManyToOne"
  SY_07__L_FNJ_TEAM_TeamProject ||--o{ HR_01__L_FNJ_TEAM_Department : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||--o{ SY_02__L_FNJ_PM_Assignment : "ManyToOne"
  HR_02__L_FNJ_teacher ||--o{ SY_02__L_FNJ_PM_Assignment : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||--o{ HR_02__L_FNJ_teacher : "ManyToOne"
  HR_01__L_FNJ_TEAM_Department ||..o{ SY_09__org__FNJ_ORG_external_key : "source_key (값)"
  HR_01__org__FNJ_ORG_unit ||..o{ SY_09__org__FNJ_ORG_external_key : "target_id (값)"
  HR_02__L_FNJ_teacher ||..o{ HR_04__L_FNJ_employee_attendance : "user_seq (값)"
  HR_02__L_FNJ_teacher ||..o{ SY_02__L_FNJ_PM_Assignment : "user_seq (값)"
```

## 값 참조 규칙

FK 가 없는 칸 중 이름이 아래와 맞는 것을 점선으로 그렸다. **추정**이므로 nest `prisma/DOMAINS.md` 연결 칸으로 확인한다.

| 칸 이름 | 가리키는 표 | 뜻 | 찾은 수 |
|---|---|---|---|
| `^(?:[a-z]+_)*person_id$` | `iam.FNJ_IAM_person`.person_id | IAM 사람 번호 | 116 |
| `^(?:legacy_seq|teacher_seq|user_seq)$` | `legacy.FNJ_teacher`.seq | 레거시 직원·강사 번호 | 12 |
| `^engagement_slug$` | `registry.FNJ_REG_engagement`.entity_id | 사업 원장 수행건 id | 7 |
| `^registry_entity_id$` | `registry.FNJ_REG_entity`.id | 사업 원장 id | 1 |
| `^site_id$` | `org.FNJ_ORG_site`.site_id | 사업장 | 0 |
| `^org_unit_id$` | `org.FNJ_ORG_unit`.org_unit_id | 조직 단위 | 0 |
| `^legal_entity_id$` | `org.FNJ_ORG_legal_entity`.legal_entity_id | 법인 | 0 |
| `^doc_id$` | `wf.FNJ_WF_doc`.doc_id | 결재 문서 | 0 |

## 확인할 것

1. **모듈 배정**([erd-분류배정.csv](erd-분류배정.csv))은 초안이다. 모듈 담당이 자기 모듈 표가 맞는지 확인하고 CSV 를 고친 뒤 다시 만든다.
2. **⚠ 표시**(2절): 분류표 `현재 ERP` 값과 실제 표가 어긋나는 모듈. 분류표를 고칠 일이면 `/new-version` 으로.
3. **값 참조(점선)** 를 코드로 확정·삭제한다.
4. **레거시 표 이름**: 03 문서에서 클래스 이름만 남은 엔티티는 MariaDB 실측이 필요하다.
