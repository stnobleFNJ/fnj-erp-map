# 근태 업무 정리: 프로세스와 데이터 구조

> 작성 2026-12-18. 프로세스마다 "누가 → 어느 화면 → 어느 API → 어느 표·칸" 순서로 적고, 그 단계가 읽고 쓰는 표를 같은 자리에서 보여 준다.
>
> **근거와 기준**
> - 코드: nest `developer/server/nestjs-server-vm` main c28b8a1(2026-12-17) · 근태 앱 `developer/fnj-works` main 233b191(2026-09-10) · 관리자 FE `developer/fnj-works-admin` main f3e5a84(2026-12-17)
> - DB: 운영 PG `erp_iam` 카탈로그와 **집계 건수 실측**(2026-12-18 10:54 KST, 읽기 전용, 행 내용은 읽지 않음). 레거시 MariaDB 는 실측하지 않았다(코드의 엔티티 기준)
> - 사내지식: 근태 관련 문서·결정·장부(13절 근거 목록)
> - 건수 표기: "실측" = `COUNT(*)`, 그 밖은 표시한 대로

---

## 0. 한 화면 요약

| 구분 | 내용 |
|---|---|
| 대상 | FNJ 임직원(강사 제외). 사업장 4곳: **본사(hq)** · **국립항공박물관(aviation)** · **서울로봇인공지능과학관(science)** · **화폐박물관(currency)** |
| 직원 앱 | `https://fnj.or.kr/app/fnj-works/` (근태 앱 v2, cafe24 정적) — 출퇴근 등록·오늘 상태·내 기록 |
| 출퇴근 방식 | 본사 = **위치 확인**(GPS + 카카오 주소 변환) · 박물관·과학관 = **QR 스캔**(현장 화면의 3분짜리 QR) |
| 관리자 화면 | ERP Campus(fnj-works-admin)의 사업장 카드 4개 `/fnj-works{,-aviation,-science,-currency}`: 직원 목록·**부서별 근태 리포트**·수정 이력·퇴사자. ERP 사이드바 `/erp/vacation`(휴가 관리)·`/erp/hr-close`(HR 월 마감)·`/erp/overtime/new`(야근 작성, 검증용) |
| 서버 | nest(VM101) `/admin/hr/**`(근태·휴가) · `/admin/erp/**`(야근·HR 월·마스터 코드) · `GET /qrcode`(QR 발급) |
| 저장소 | PG `erp_iam`: **hr**(근태 원장) · org(사업장·조직·고용) · wf(결재 문서) · iam(사람·근태 권한) · mst(근태 마스터 코드 23묶음). 레거시 MariaDB `fnjdev`: 직원 마스터 `FNJ_teacher`·부서 `FNJ_TEAM_Department`·근태 카드 `FNJ_TEAM_TeamProject`·근태 권한 `FNJ_PM_Assignment`·옛 출퇴근 `FNJ_employee_attendance`(읽기만) |
| 실사용 현황 | 출퇴근 **57,374건**(이관 49,422 + v2 새 기록 7,952). 최근 월 약 2,400건 · 약 65명. **휴가·야근·월 마감·조정 표는 0건**(기능은 있으나 운영 데이터 없음) |

### 프로세스 목록

| # | 프로세스 | 주체 | 상태 | 쓰는 표(쓰기 ✎ / 읽기 👁) |
|---|---|---|---|---|
| P1 | 출퇴근 등록(위치) | 본사 직원 | 운영 | ✎ `hr.attendance` · 👁 `FNJ_teacher` |
| P2 | 출퇴근 등록(QR) | 박물관·과학관 근무자 | 운영 | ✎ `hr.attendance` |
| P3 | 오늘 상태·내 기록 | 직원 | 운영 | 👁 `hr.attendance` |
| P4 | 부서별 근태 리포트(월) | 부서 관리자·임원·개발자 | 운영 | 👁 `hr.attendance` · `hr.holiday` · `FNJ_teacher` · `FNJ_TEAM_Department` · `FNJ_PM_Assignment` |
| P5 | 수기·대리 입력·수정·삭제 | 편집 권한 관리자 | 운영 | ✎ `hr.attendance` · ✎ `hr.attendance_audit` |
| P6 | 수정 이력 조회 | 관리자(본인 것은 누구나) | 운영 | 👁 `hr.attendance_audit` |
| P7 | 휴가 신청·승인·잔여 | 직원 / 편집 권한 관리자 | 기능 있음 · **0건**(실무는 HR 엑셀) | ✎ `hr.vacation` · ✎ `hr.attendance_audit` · 👁 `FNJ_teacher.has_vacation` · `hr.vacation_type` |
| P8 | 야근 사전신청 → 보고 → 결재 | 직원 / 부서장 | 화면 숨김(12-13) · **0건**(실무는 hwpx 서식) | ✎ `hr.overtime` · ✎ `wf.doc`·`doc_revision`·`doc_step` · 👁 `org.employment`·`assignment`·`unit`·`site`, `hr.holiday` |
| P9 | HR 월 마감(읽기)·조정 | 경영지원(HR)·조직장 | 화면 숨김(12-13) · **0건** | 👁 `hr.overtime` · (✎ 예정) `hr.month_close`·`month_close_item`·`adjustment` |
| P10 | 공휴일 관리 | 개발자(데이터 적재) | 2026년만 | `hr.holiday` |
| P11 | 근태 권한 부여 | 개발자·인사 | 운영(원천 전환 중) | `FNJ_PM_Assignment` ↔ `iam.role_grant(attendance_*)` · `org.external_key` |
| P12 | 사업장 카드 진입 | 시스템 | 운영 | `FNJ_TEAM_TeamProject` · `org.unit_card_access` |
| P13 | 모바일 홈 요약 | 직원 | 운영 | 👁 `hr.vacation`·`FNJ_teacher.has_vacation`·`hr.overtime` |
| P14 | 비상연락처 | 직원·HR | 기능 있음 · 0건 | ✎ `hr.emergency_contact` |
| P15 | 레거시 v1 → v2 이관 | 개발 | 완료(2026-09-09) | `FNJ_employee_attendance` → `hr.attendance` |

---

## 1. 시스템 구성

```mermaid
flowchart LR
  subgraph 직원
    EMP[본사 직원 휴대폰]
    MUS[박물관·과학관 근무자 휴대폰]
    QRS[현장 QR 화면<br/>fnj.or.kr/app/fnj-works/qr]
  end
  subgraph 관리자
    ADM[ERP Campus fnj-works-admin<br/>fnj.works/campus]
  end
  subgraph cafe24[cafe24 fnj.or.kr]
    APP[근태 앱 v2<br/>/app/fnj-works/]
    MDB[(MariaDB fnjdev<br/>FNJ_teacher · FNJ_TEAM_Department<br/>FNJ_TEAM_TeamProject · FNJ_PM_Assignment<br/>FNJ_employee_attendance 읽기만)]
  end
  subgraph VM101[nest service.fnj.i234.me]
    HR[/admin/hr/** 근태·휴가/]
    ERP[/admin/erp/** 야근·HR 월·마스터/]
    QRC[GET /qrcode]
    AUTH[/admin/auth/** 로그인·capabilities/]
  end
  subgraph PG[(PG erp_iam CT134)]
    HRS[hr]
    ORG[org]
    WF[wf]
    IAM[iam]
    MST[mst]
  end
  EMP --> APP
  MUS --> APP
  QRS -->|1분마다| QRC
  MUS -.스캔.-> QRS
  APP -->|JWT| HR
  APP --> AUTH
  ADM --> HR
  ADM --> ERP
  HR --> HRS
  HR -->|직원·부서·권한| MDB
  HR -->|권한 iam 원천| IAM
  ERP --> HRS
  ERP --> ORG
  ERP --> WF
  ERP --> MST
```

- **로그인**: 근태 앱은 `POST /admin/auth/login` → JWT. JWT 사람 키는 레거시 `FNJ_teacher.seq`(근태 표의 `user_seq`). 강사 계정은 hr 전체가 403(`INSTRUCTOR_FORBIDDEN`), 직원 전용이다.
- **두 개의 사람 키가 공존한다**: 근태·휴가(`hr.attendance`·`hr.vacation`)는 레거시 `user_seq`, 야근·월 마감·조직(`hr.overtime`·`org.*`)은 IAM `person_id`. 다리는 `iam.teacher_link`(seq ↔ person)와 `org.external_key`(레거시 부서 ↔ org_unit).
- **두 개의 조직 트리가 공존한다**: 근태 리포트·권한 범위는 레거시 `FNJ_TEAM_Department`(부모 사슬), 야근·HR 월은 `org.unit`. 사업장은 레거시에서 "근태 카드"(`FNJ_TEAM_TeamProject.url LIKE 'fnj-works%'` + `root_department_id`), ERP 에서 `org.site`(code `hq`·`aviation`·`science`·`currency`)다.

---

## 2. 데이터 모델 한눈에

```mermaid
erDiagram
  FNJ_teacher ||--o{ HR_attendance : "user_seq (값)"
  FNJ_teacher ||--o{ HR_vacation : "user_seq (값)"
  FNJ_teacher }o--|| FNJ_TEAM_Department : "department_relation"
  FNJ_TEAM_Department }o--o| FNJ_TEAM_Department : parent
  FNJ_TEAM_TeamProject ||--o| FNJ_TEAM_Department : "root_department_id (근태 카드)"
  FNJ_PM_Assignment }o--|| FNJ_TEAM_Department : "department_id (can_edit)"
  HR_attendance ||--o{ HR_attendance_audit : "entity_id (값, FK 없음)"
  HR_vacation ||--o{ HR_attendance_audit : "entity_id (값)"
  HR_vacation_type ||--o{ HR_vacation : "vacation_type (값)"
  IAM_teacher_link }o--|| FNJ_teacher : "teacher_seq (값)"
  IAM_role_grant }o--|| ORG_unit : "scope_id (attendance_*)"
  ORG_external_key }o--|| ORG_unit : "레거시 부서 ↔ 단위"
  ORG_site ||--o{ ORG_unit : site_id
  ORG_unit ||--o{ ORG_assignment : org_unit_id
  ORG_employment ||--o{ ORG_assignment : employment_id
  ORG_site ||--o{ HR_overtime : site_id
  ORG_employment ||--o{ HR_overtime : subject_employment_id
  WF_doc ||--o| HR_overtime : "pre_doc_id / report_doc_id"
  WF_doc_revision ||--o| HR_overtime : "근거 revision 고정"
  ORG_site ||--o{ HR_month_close : site_id
  HR_month_close ||--o{ HR_month_close_item : month_close_id
  HR_overtime ||--o{ HR_month_close_item : overtime_id
  HR_overtime ||--o{ HR_adjustment : overtime_id
  HR_month_close_item ||--o{ HR_adjustment : origin_item
  ORG_unit ||--o{ ORG_unit_card_access : "카드 진입 규칙"
```

| 층 | 표 | 운영 건수(실측) | 정본인가 |
|---|---|---|---|
| hr 근태 원장 | `FNJ_HR_attendance` | 57,374 | ✅ 출퇴근 기록의 정본(2026-09-09~) |
| | `FNJ_HR_attendance_audit` | 18 | ✅ 근태·휴가 수정 이력(2026-11-25~, append-only) |
| | `FNJ_HR_vacation` · `FNJ_HR_vacation_type` | 0 · 0 | ✅ 휴가 정본(데이터 없음) |
| | `FNJ_HR_holiday` | 20 (2026년 v1) | ✅ 공휴일(연도·버전) |
| | `FNJ_HR_overtime` · `month_close` · `month_close_item` · `adjustment` | 0 · 0 · 0 · 0 | ✅ 야근·월 마감(데이터 없음) |
| | `FNJ_HR_emergency_contact` | 0 | ✅ 비상연락처 |
| | `FNJ_HR_sync_intent` | 17 (모두 `kb_notify` done) | 고용 변경 → 레거시·IAM·KB 동기화 큐 |
| org 조직 | `site` 4 · `unit` 33 · `employment` 109 · `assignment` 88 · `external_key` 138 · `unit_card_access` 1 · `role_grant` 6 · `job_code` 20 · `employment_change` 38 | | ✅ ERP 조직·고용 정본 |
| iam | `role_grant` 중 `attendance_editor`(org_unit) 19 · `attendance_viewer`(global) 4 · `attendance_viewer`(org_unit) 1 (모두 유효) | | 근태 권한 iam 원천 |
| wf | `doc` 중 야근(`overtime_pre`·`overtime_report*`) **0** (있는 것은 expense·trip·weekly) | | 결재 엔진 |
| mst | `group` 23 · `field` 41 · `value` 155 · `crosswalk` 26 · `release` 1 | | 근태 관련 마스터 코드 거울(읽기만) |
| 레거시 | `FNJ_teacher` · `FNJ_TEAM_Department` · `FNJ_TEAM_TeamProject` · `FNJ_PM_Assignment` · `FNJ_employee_attendance` | 미실측 | 직원 마스터·부서·근태 카드·근태 권한은 **아직 레거시가 정본** |

표마다 칸 정의는 12절(부록)에 있다.

---

## 3. 주체와 권한

| 주체 | 할 수 있는 일 | 판정 근거(코드) |
|---|---|---|
| 직원(본인) | 본인 출퇴근 등록·오늘 상태·내 기록·본인 휴가 신청/조회·본인 수정 이력 읽기 | JWT seq = 대상 seq |
| 편집 관리자(부서 PM) | 범위 안 직원의 근태 수기·대리 입력, 수정, 삭제, 휴가 승인·반려 | `HrAuthzService.canEdit`: `FNJ_PM_Assignment(can_edit=1)` 의 부서가 **대상 직원 부서 또는 그 상위**. 직급 문자열은 보지 않는다(2026-09-18 결정) |
| 열람 관리자 | 범위 안 직원의 리포트·목록·이력 조회 | `viewScope`: 열람 배정 부서 + 모든 하위 = `ids`, 최상위 부서 전부 = `all`, 본인 부서 = `self`, 없음 = `none`(빈 200) |
| 임원 | 전사 열람(+일부 편집) | 레거시: 8개 최상위 부서 전부 배정 → `all` / iam: `attendance_viewer` global |
| 개발자(developer) | 전부(다른 org 지정 포함) | `role = developer` |
| 데모 계정 | 조회만 | 전역 읽기 전용 인터셉터 |
| 자기 휴가 승인 | **불가**(developer 포함) | `HR_SELF_APPROVAL` 403 |
| HR 월 마감 열람 | `can.hrClose` · `viewAll` · 조직장(자기 단위 하위) · site_super(그 사업장) | `/admin/erp/hr/month` |

**권한 원천 전환(P11)**: 판정 규칙은 그대로 두고 "배정 데이터"만 갈아 끼우는 구조다.
- env `ATTENDANCE_AUTHZ_SOURCE` = `legacy`(기본, `FNJ_PM_Assignment`) | `iam`(`iam.role_grant` 의 `attendance_editor`·`attendance_viewer` → `org.external_key` 역매핑으로 레거시 부서 id 로 환원).
- iam 원천 장애 시 **레거시로 되돌아가지 않고 503**(`ATTENDANCE_AUTHZ_UNAVAILABLE`, 2026-10-13 결정 B2). 스테이징 리프레시 직후의 칼럼 부재만 예외.
- **운영·스테이징 모두 `iam` 이다**(사내지식 erp-access-model-current, 2026-11-20 Secure Files 확인). 운영 iam 의 attendance 권한은 24행(editor org_unit 19 · viewer global 4 · viewer org_unit 1, 2026-12-18 실측. 2026-11-11 에는 17·4·1).
- ⚠️ 코드 기본값은 `legacy` 라 슬롯 오버레이에서 이 키가 빠지면 조용히 레거시 원천(`FNJ_PM_Assignment`)으로 돌아간다(부팅 로그 1줄만 남음).
- 권한 부여 화면 = admin `/erp/grants`(API `role-grants?kind=attendance`). 2026-12-03 결정: 권한은 사람 화면 한 곳에서만 고치고 저장 전 확인 단계를 둔다.
- 퇴사 때 근태 권한 회수(재입사 시 자동 복원 안 함)는 결정됐지만 **보류**(nest #282, 권한 정비 묶음 #290).

---

## 4. P1 출퇴근 등록 — 위치 확인(본사)

```mermaid
sequenceDiagram
  actor E as 본사 직원
  participant A as 근태 앱 /app/fnj-works
  participant K as 카카오 지도 SDK
  participant N as nest /admin/hr/attendance
  participant H as hr.FNJ_HR_attendance
  E->>A: 홈에서 [출근] 또는 [퇴근]
  A->>A: navigator.geolocation (현재 좌표)
  A->>K: coord2Address(좌표) → 주소 글
  A->>N: POST {state:'in'|'out', latitude, longitude, location:주소, platform:'web'}
  N->>N: JWT seq = 본인(user_seq 생략), org=fnj, ip=req.ip
  N->>H: INSERT (created_by='self', logged_at=now)
  N-->>A: {code:'S1000'}
  A->>N: GET today2 → 상태 카드 갱신
```

| 단계 | 화면·API | 표·칸 | 규칙 |
|---|---|---|---|
| 1. 모드 판정 | 앱 `isQrDepartment(user)` | 👁 JWT 의 `department` 문자열 | `'항공박물관'` 정확 일치 · `'인공지능'` 포함 · `'화폐박물관'` 포함이면 QR, 아니면 위치. **부서명 문자열 판정**(부서 id 아님) |
| 2. 좌표·주소 | 브라우저 geolocation + 카카오 `coord2Address` | — | 주소 변환 실패해도 좌표로 등록 |
| 3. 등록 | `POST /admin/hr/attendance` | ✎ `org`='fnj' · `user_seq` · `user_name` · `state` · `latitude` · `longitude` · `location` · `ip` · `platform`='web' · `created_by`='self' · `logged_at`=서버 시각 | **중복 검사 없음**(하루 in/out 여러 건 허용, 구 express 동형). 본인 기록은 이력 표에 쓰지 않는다 |
| 4. 상태 갱신 | `GET /admin/hr/attendance/today2` | 👁 그날(KST) 행 | 0 출근 전 / 1 근무 중 / 2 퇴근. **출근 = 그날 첫 in, 퇴근 = 그날 마지막 out** |

실측: v2 본인 기록 7,882건 전부 `platform='web'`, 좌표 있음. 수기·대리 70건은 좌표 없음.

## 5. P2 출퇴근 등록 — QR(박물관·과학관)

```mermaid
sequenceDiagram
  participant S as 현장 QR 화면(/qr, 태블릿)
  participant N as nest
  actor M as 근무자
  participant A as 근태 앱
  loop 1분마다
    S->>N: GET /qrcode (인증 없음)
    N-->>S: <img> 3분 만료 서명 토큰 QR
  end
  M->>A: [출근]/[퇴근] → 카메라 스캔
  A->>A: checkQrToken: JWT 디코드 + exp 확인(앱만 검증)
  A->>N: POST {state, latitude:0, longitude:0, location:'QR 출석'}
  N->>N: hr.FNJ_HR_attendance INSERT (created_by='self')
```

| 단계 | 화면·API | 표·칸 | 규칙·주의 |
|---|---|---|---|
| 1. QR 표시 | 앱 `/qr`(로그인 없이 열림, 현장 태블릿) → `GET {service}/qrcode` | — | 1분마다 새 QR, 토큰 만료 3분 |
| 2. 스캔·검증 | 앱 `QrScanDialog` → `checkQrToken` | — | ⚠️ **서버는 등록 때 QR 토큰을 다시 검증하지 않는다**(구 express 와 같음). 만료 판정은 앱이 유일한 방어선 |
| 3. 등록 | `POST /admin/hr/attendance` | ✎ `latitude`=0 · `longitude`=0 · `location`='QR 출석' | 위치 모드와 같은 표·같은 API. 표에 "QR 이었음" 칸은 없고 좌표 0·location 글로만 구분된다 |

근태 QR 태블릿 안드로이드 앱(옛 `android-tablet-template` 기반)의 패키지·여는 주소는 레포에 템플릿 기본값뿐이라 확인되지 않는다.

## 6. P3 오늘 상태·내 기록(직원)

| API | 표 | 규칙 |
|---|---|---|
| `GET /admin/hr/attendance/today2?[user_seq]` | 👁 `hr.attendance`(KST 하루) | `{status 0/1/2, inTime(첫 in), outTime(마지막 out)}` |
| `GET /admin/hr/attendance/today?state=in\|out` | 👁 같은 표 | 그 state 최신 1건 |
| `GET /admin/hr/attendance/:seq?limit` | 👁 같은 표 | 최신순, **기본 상한 2000**(500 시절 과거 연도가 잘린 사고 → 상향) |

앱 화면: `/main` 홈(상태 카드 + 버튼 1개) · `/list` 내 리포트(연도별 묶음) · `/sign` 로그인 · `/qr` QR 표시. 휴가 화면은 앱에 없다(라우터 미등록).

## 7. P4 부서별 근태 리포트(관리자, 월)

**화면**: `/fnj-works/users/report`, `/fnj-works-aviation/users/report`, `/fnj-works-science/users/report`, `/fnj-works-currency/users/report` (4 사업장 공용 컴포넌트). 사람 × 날짜 그리드, 주말·공휴일 음영, 칸 = 출/퇴 시각 + 신호(누락·수기·수정됨). 엑셀 내보내기.

```mermaid
flowchart TD
  R[GET /admin/hr/attendance/report?v=2&year&month&project&department_id] --> S1[1. 조회 범위 viewScope<br/>FNJ_PM_Assignment 또는 iam.role_grant]
  S1 --> S2[2. 사업장 필터 project = 근태 카드 url<br/>FNJ_TEAM_TeamProject.root_department_id]
  S2 --> S3[3. 부서 필터 department_id 하위 전개<br/>FNJ_TEAM_Department.parent]
  S3 --> S4[4. 재직 직원 목록<br/>FNJ_teacher]
  S4 --> S5[5. 그 달 출퇴근 행<br/>hr.FNJ_HR_attendance org,user_seq,logged_at]
  S5 --> S6[6. 공휴일 그 해 최신 version<br/>hr.FNJ_HR_holiday]
  S6 --> S7[7. 칸 접기: 첫 in·마지막 out + 원 기록 events<br/>can_edit = 편집 범위 포함 여부]
```

| 단계 | 표·칸 | 규칙 |
|---|---|---|
| 범위 | `FNJ_PM_Assignment(user_seq, department_id, can_edit)` 또는 `iam.FNJ_IAM_role_grant(role, scope_type, scope_id, revoked_at)` + `org.FNJ_ORG_external_key` | 서버 강제. FE 가 보낸 값으로 넓어지지 않는다. 범위 밖 = 빈 200 |
| 사업장 | `FNJ_TEAM_TeamProject(url, root_department_id)` | root 있는 카드 = 최상위 조상이 그 root 인 부서. 본사(root 없음) = 다른 카드 root 밖 잔여 + 부서 없는 직원 |
| 부서 | `FNJ_TEAM_Department(id, parent)` · `FNJ_teacher.department_relation` | 관계형 부서로만 판정. `department_detail` 문자열은 표시용 |
| 기록 | `hr.FNJ_HR_attendance` 인덱스 `ix_hr_attendance_user_time(org, user_seq, logged_at desc)` | KST 월 범위 |
| 공휴일 | `hr.FNJ_HR_holiday(year, version, date, name)` | 그 해 행이 없으면 주말만 표시. **2027년 행 없음(실측)** |
| 요약 | — | `manual` = admin 지문 기록 수, `edited` = 수정 지문 있는 현재 기록 수, `record_days` = 출근 기록 있는 날 수 |
| 월 마감 | — | 근태 리포트에는 마감 잠금이 **없다**(ERP 월 마감은 야근 서류 확정이지 출퇴근 잠금이 아님) |

구 모양(`v` 없음)과 구 v1 리포트 `GET /admin/attendance?year&month`(MariaDB, 읽기만)도 같은 범위 강제를 받는다.

## 8. P5 수기·대리 입력, 수정, 삭제 · P6 수정 이력

```mermaid
sequenceDiagram
  actor M as 편집 관리자
  participant F as 리포트 칸 다이얼로그
  participant N as nest
  participant H as hr.attendance
  participant U as hr.attendance_audit
  M->>F: 빈 칸 [추가] / 시각 누름
  F->>N: POST {user_seq, state, logged_at:'YYYY-MM-DD HH:mm:ss'} (좌표 없음)
  N->>N: canEdit(대상) 403 → 같은 트랜잭션 시작
  N->>H: INSERT created_by='admin:<seq>'
  N->>U: INSERT action=create_manual|create_proxy, after
  Note over N,U: 이력을 못 쓰면 근태 쓰기도 롤백
  M->>F: 시각 수정 / 삭제
  F->>N: PATCH /:id {state?, logged_at?, location?, user_seq} · DELETE /:id?user_seq
  N->>H: SELECT … FOR UPDATE → UPDATE(updated_by='admin:<seq>') / DELETE
  N->>U: INSERT action=update|delete, before, after
```

| 동작 | API | ✎ 표·칸 | 검사 순서·규칙 |
|---|---|---|---|
| 수기 입력(시각 지정) | `POST /admin/hr/attendance` + `logged_at` | `hr.attendance`: `created_by`='admin:<seq>' · `logged_at`=요청 시각 / `audit`: `create_manual` | `logged_at` 은 편집 권한자만(없으면 400). 좌표를 보내면 앱 경로로 처리되므로 FE 는 보내지 않는다 |
| 대리 기록 | 같은 API + `user_seq`(타인) | `audit`: `create_proxy` | 대상 = 본인 기본, 타인은 canEdit |
| 수정 | `PATCH /admin/hr/attendance/:id` | `state`·`logged_at`·`location` · `updated_by` / `audit`: `update`(before·after) | ① 편집 배정 유무 403 → ② 행 404 → ③ `user_seq` 대조 409 `HR_USER_MISMATCH` → ④ 대상 canEdit 403. 사람·org 는 못 바꿈(삭제 후 재입력). 같은 값이면 이력 없음 |
| 삭제 | `DELETE /admin/hr/attendance/:id?user_seq` | 행 삭제 / `audit`: `delete`(before) | 같은 순서. 이력의 `entity_id` 는 FK 가 없어 지운 행의 이력도 남는다 |
| 이력 조회 | `GET /admin/hr/attendance/audit?target_seq&entity&from&to&page&limit` | 👁 `hr.attendance_audit` + 대상 소속·휴가 종류 이름은 읽을 때 붙임 | 범위 = 지금 근태를 볼 수 있는 범위, 본인 것은 항상. 범위 밖 지정 = 빈 목록. 화면 = 리포트의 "수정 이력" 탭(기본 최근 30일) |

이력 `before/after` 에는 state·시각·장소 글만 담는다(좌표·IP·기기·메모 제외).
이력은 60초 주기 워커가 공통 행위 기록 `act`(사건 `attendance.edited`)로도 옮긴다(nest v1.44.0, 스위치 `ACT_ATTENDANCE_LINK`). 이것이 알림으로 나가는지는 문서·코드 어디에도 없다(근태 전용 알림 = 없음).
**409 대조가 있는 이유**: PG id(이관본 1~약 4.9만)와 구 MariaDB seq(1~약 5만)가 같은 숫자 공간이라, 옛 화면이 옛 seq 로 고치면 남의 행을 건드릴 수 있다.

실측: admin 지문 70건, 수정 지문 72건, 이력 18건(create_proxy 12 · create_manual 2 · update 4). 이력 표는 2026-11-25 생겨서 그 전 수정은 이력이 없다(행의 `updated_by` 지문과 서버 로그 `[hr] attendance.<create|update|delete>` 줄만 남아 있다).

## 9. P7 휴가 신청·승인·잔여

**화면**: 관리 = ERP `/erp/vacation`(전사 1곳, 2026-10-13 PM 승인: 사업장 카드가 아니라 인사 업무). 옛 `/fnj-works/users/vacation` 은 여기로 넘어간다. 직원 신청 화면은 근태 앱에 아직 없다.

```mermaid
stateDiagram-v2
  [*] --> pending: POST /admin/hr/vacation (본인 또는 대리)
  pending --> approved: PATCH /:id vacation_state=approved
  pending --> rejected: PATCH rejected
  approved --> rejected: 정정 허용
  rejected --> approved: 정정 허용
  pending --> canceled: 신청자 취소
  canceled --> [*]: 이후 PATCH 409 HR_VACATION_STATE
```

| 단계 | API | 표·칸 | 규칙 |
|---|---|---|---|
| 유형 | `GET /admin/hr/vacation/type` | 👁 `hr.FNJ_HR_vacation_type(org, type_number, type, name, size)` | **운영 0행**(2026-09-09 이관 범위 밖) |
| 신청 | `POST /admin/hr/vacation` | ✎ `hr.FNJ_HR_vacation`: `user_seq`·`user_name`·`user_department(_detail)`·`vacation_type(_name)`·`start_at/start_date`·`end_at/end_date`·`width`(일수)·`half`·`memo`·`state`='pending' | 대리 신청이면 `audit` 에 `create_proxy`(메모 원문 제외) |
| 목록(관리) | `GET /admin/hr/vacation/all?state&user_seq&from&to` | 👁 같은 표 | 범위 = 근태 리포트와 같은 viewScope. 행마다 `can_edit`(본인 신청은 false) |
| 승인·반려 | `PATCH /admin/hr/vacation/:id {vacation_state}` | ✎ `state` · `confirm`='admin:<seq>' · `confirm_name` / `audit`: `confirm` | 편집 배정 403 → 행 404 → 대조 409 → canEdit 403 → 상태 규칙. **자기 휴가는 승인 불가**. 같은 상태 재요청은 쓰지 않고 200 |
| 잔여 | `GET /admin/hr/vacation/calc` | 👁 **부여 = MariaDB `FNJ_teacher.has_vacation`**(fnj 만) · 사용 = approved `width` 합 · 대기 = pending 합 | 부여 원천 PG 이관은 nest 이슈 #112 백로그 |

실측: `hr.vacation` **0건**, `vacation_type` **0건**.
- 2026-09-09 이관 결정(MR !248): prod 로 옮긴 것은 출석 표뿐이고 휴가·유형·공지는 재설계 때 편입한다. v1 휴가는 7행이었다.
- **지금 실무**: 연차 기준일 등은 HR 엑셀에 수기로 관리한다(회의 초안 안건 1-1). 휴가는 재설계 대상이다(nest #30, 안건 5-2).
- 연차 규칙(기준일·단위·1년 미만·이월·사용 촉진·시작 잔여·특별휴가)은 모두 **미결**(13절 안건 1).

## 10. P8 야근(초과근무) 사전신청 → 보고 → 결재 · P9 HR 월 마감

**화면**: `/erp/overtime/new`(검증용 진입, 2026-10-08 F5. 직원 신청의 원래 자리는 근태 앱인데 아직 화면이 없다) · 결재함 `/erp/approvals` · HR 월 `/erp/hr-close`(읽기).

```mermaid
sequenceDiagram
  actor E as 직원
  participant N as nest /admin/erp/overtime
  participant W as wf 결재 엔진
  participant H as hr.FNJ_HR_overtime
  actor B as 부서장
  E->>N: POST /overtime/preview (저장 없음: 인정분·범주·주 누계·결재자·지연)
  E->>N: POST /overtime/pre {assignment_id, plan_start/end, meals, purpose, idempotency_key}
  N->>H: INSERT status=open, request_timing=on_time|late
  N->>W: wf.doc(overtime_pre) + revision + step(부서장 1단)
  B->>W: 승인 → 승인 훅이 pre_revision 고정
  E->>N: POST /overtime/:id/report {actual_start/end, meals, items, over_plan_reason?}
  N->>W: wf.doc(overtime_report)
  B->>W: 승인 → report_revision 고정
  Note over H: 인정분 = 승인된 신청 시간 − 식사 60분/회<br/>보고만(report-only)은 승인된 보고 시간
  participant M as /admin/erp/hr/month (HR 월)
  M->>H: site_id·period_ym 별 인정 합계·건수·누락 보고·주 경고
```

| 단계 | API | 표·칸 | 규칙 |
|---|---|---|---|
| 미리보기 | `POST /admin/erp/overtime/preview` | 👁 `org.assignment`·`employment`(work_end) · `hr.holiday` | 평일 = 연장, 주말·공휴일 = 휴일(8시간 이내/초과), 22~06시 = 야간(중첩 가능) |
| 사전신청 | `POST /overtime/pre` · 수정 `PUT /overtime/:id/pre` | ✎ `hr.overtime`: `site_id`·`subject_person_id`·`subject_employment_id`·`plan_start_at/end_at`·`attributed_date`·`iso_week`·`period_ym`·`day_kind`·`requested_at`·`pre_deadline_at`·`request_timing`·`pre_doc_id` / ✎ `wf.doc`·`doc_revision`(payload·calc)·`doc_step` | 마감: 평일 = 소정 종료 30분 전, 주말·공휴일 = 계획 시작 전. 같은 사람 시간 겹침 거부(사람 단위 잠금). 최상위 장 본인이면 전결 |
| 보고 | `POST /overtime/:id/report` · `PUT …/report` | ✎ `report_doc_id`·`actual_start_at/end_at` | 사전신청 승인 뒤만. 실제 > 계획이면 사유 필수 |
| 보고만 | `POST /overtime/report-only` | ✎ `request_timing`='report_only' | |
| 반려·취소 | 결재 훅 | ✎ `status` | 사전신청 반려·취소 = 업무 건 닫힘. 보고 반려 = 보고 연결만 끊김(다시 올릴 수 있음) |
| 목록 | `GET /overtime?ym&person_id` | 👁 | 주 경고 = 같은 ISO 주 12시간 초과(차단 아님) |
| HR 월 | `GET /admin/erp/hr/month?site_id&ym` | 👁 `hr.overtime` + `org` | 사업장 경계 밖 403. **확인·보완 반려·월 확정(`month_close`·`month_close_item`·`adjustment` 쓰기)은 다음 차수**, 지금은 읽기만 |
| 조정 | (예정) | `hr.adjustment(overtime_id, applied_ym, previous/new/delta_minutes, reason, doc_id, revision, calc)` | 확정 뒤 다음 달에 증감만 반영, 체인 `previous_adjustment_id` |

실측: `hr.overtime` 0건, wf 에 야근 문서 0건, `month_close`·`item`·`adjustment` 0건.
- **2026-12-13 화면에서 숨김**(admin v2.31.0, 이슈 66): 결재함 [야근 작성] · 홈 "이번 주 야근" · 사이드바 "월 마감" · 결재선 설정의 야근 줄 등. 스위치는 env 가 아니라 코드 상수 `OVERTIME_VISIBLE = false`. 라우트·서버 API·기존 문서 보기는 남아 있다. 이유 = 운영 야근 문서 0건.
- **지금 실무**: 사전신청서·완료 보고서를 hwpx 서식으로 쓰고, overtime-forms 스킬이 팀 공용 수합 엑셀(SSoT)에서 hwpx 를 만든다.
- 설계 3층: 신청 = pre 문서 · 실적 = `hr.attendance` · 인정 = `month_close_item.recognized_minutes`. 보존 등급 `wf.doc.retention_class` = labor_3y. 회의 초안 권고 흐름 = 사전 승인 → 퇴근 QR 로 시간 계산 → 같으면 자동 확정(미결).

## 11. P10~P15 그 밖의 프로세스

| # | 프로세스 | API·화면 | 표·칸 | 비고 |
|---|---|---|---|---|
| P10 | 공휴일 | (관리 API 없음, 데이터 적재) | `hr.FNJ_HR_holiday(year, version, date, name, kind)` UNIQUE(year, version, date) | 덮어쓰지 않고 version 을 올린다. 운영 = 2026년 v1 20행뿐 → **2027년 리포트는 주말만 음영, 야근 휴일 판정도 공휴일을 모른다** |
| P11 | 근태 권한 부여 | 레거시: PM 배정 화면(`FNJ_PM_Assignment`) / iam: ERP 권한 화면(`/erp/grants`, role `attendance_editor`·`attendance_viewer`) | `iam.FNJ_IAM_role_grant(person_id, scope_type, scope_id, role, granted_by, revoked_at)` | 이관 스크립트 `scripts/attendance-grant-migrate.ts`: can_edit=1 → editor, 0 → viewer, 8루트 전부 = global viewer. 회수된 행은 되살리지 않음 |
| P12 | 사업장 카드 진입 | 로그인 abilities · `GET /admin/auth/capabilities` | `FNJ_TEAM_TeamProject(url LIKE 'fnj-works%')` · `org.FNJ_ORG_unit_card_access(org_unit_id, card_id, include_children, revoked_at)` | 단위(+하위) → 카드 규칙, 사람별로 펼치지 않고 요청 때 판정. 운영 규칙 1행 |
| P13 | 모바일 홈 요약 | `GET /admin/erp/me/...`(홈 "이번 달 숫자", #306) | 👁 연차 잔여(`FNJ_teacher.has_vacation` − approved) · 이번 주 야근 인정분 | 원천 없으면 null(칸 숨김) |
| P14 | 비상연락처 | 본인 입력 + HR 대리, 조직도에 노출 | `hr.FNJ_HR_emergency_contact(person_id UNIQUE, name, relation, phone_normalized)` | 운영 0건 |
| P15 | v1 → v2 이관 | 2026-09-09 | `FNJ_employee_attendance` 49,387행 · `SWA_employee_attendance` 35행 → `hr.attendance`(`source_table`·`legacy_seq` 멱등 키, `created_by`='migration') | 이관본 마지막 시각 2026-10-17(병행 기간 잔여분 추가 이관). v1 쓰기 API 는 2026-10-08 제거, v1 조회만 남음(전체 원본 조회는 developer 만) |

### 마스터 코드(mst, 근태 관련 23묶음)

`GET /admin/erp/master/groups` · `/groups/:groupId`(읽기만, 정본 = `developer/erp/fnj-erp-map`). 묶음: 4대보험 적용 · 결재 상태 · 겸직 여부 · 고용·지급 구분 · 근무 사유 · 근무조 · 근태 검증 등급 · 근태·휴가 · 급여 기준 항목 · 보상 방식 · 사람 · 사업장 · 사업장 날 구분 · 역할·권한 범위 · 연장·휴일근로 구분 · 연장근로 사후 확인 · 월 마감 상태 · 인사 변동 종류 · 재직 상태 · 조직·직무·직책 · 퇴사 사유 · 휴직 종류 · ERP 근태 대상. 도메인 표는 아직 mst 에 FK 를 걸지 않는다(생성 상수 `master-codes.generated.ts` 로 쓴다).

---

## 12. 발견한 문제·위험 (실측 기준)

| # | 내용 | 근거 | 영향 |
|---|---|---|---|
| 1 | **공휴일이 2026년뿐** | `hr.holiday` = 2026 v1 20행 | 2027-01 부터 리포트 음영·야근 휴일 판정이 공휴일을 모름 |
| 2 | **휴가가 시스템에 없다**: 휴가 0건 · 휴가 유형 0건 · 근태 앱에 신청 화면 없음 | 실측 + 앱 라우터 | 잔여 계산(`calc`·모바일 홈)이 "부여 − 0" 이 된다 |
| 3 | 야근·월 마감 기능 배포됐으나 사용 0건 | `hr.overtime` 0 · wf 야근 문서 0 | 직원 신청 화면(근태 앱) 미구현, admin 은 검증용 진입뿐 |
| 4 | QR 토큰을 서버가 재검증하지 않음 | 앱 `qr.ts` 주석 | 앱만 우회하면 현장 밖에서도 QR 모드 등록 가능 |
| 5 | QR 대상 판정이 부서명 문자열 | 앱 `isQrDepartment` | 부서명 개편·신규 관 추가 때 앱 수정 필요 |
| 6 | 이관 데이터에 `logged_at` = 1970-01-01 인 출근 행이 있다 | `min(logged_at)` 실측 | 연도별 묶음·통계에 1970년이 나타날 수 있음(건수는 세지 않음) |
| 7 | 근태 원장은 사람 키가 레거시 seq, 야근·조직은 person_id | 스키마 | 퇴사·계정 통합 때 두 키 대조 필요(`iam.teacher_link`) |
| 8 | 근태 앱 `.env.*` 에 구 express `api.fnj.i234.me` 가 남아 있다 | 레포 | 실제 호출은 `VITE_SERVICE_API_BASE_URL`(nest)만. 잔여 설정 |
| 9 | `org=swa` 35행(마지막 2025-09-11)이 남아 있고 API 는 swa 를 받지 않는다 | 실측 + `hr.types.ts` | 조회 불가 데이터 |
| 10 | 권한 원천 env 가 빠지면 legacy 로 조용히 돌아간다(코드 기본값) | `attendance-grant-switch.ts` | 운영은 iam(2026-11-20). 회수된 레거시 배정이 살아날 수 있음 |
| 11 | 퇴사자 근태 권한 자동 회수 미구현 | 결정 보류 #282 | 퇴사자 배정이 남을 수 있음 |

---

## 13. 사내지식 기록 (결정·사고·장부)

### 13.1 확정 결정 (시간순)

| 날짜 | 결정 | 근거(fnj:note/…) |
|---|---|---|
| 2026-09-04 | 재직 판정은 `FNJ_teacher.db_state` 만. 근태 기록으로 퇴사를 추정하지 않는다 | decisions-fnj-works-nest |
| 2026-09-09 | v2 전환. prod 이관은 출석 표만(휴가·유형·공지는 재설계 때). 전환 시점 델타 적용 조건으로 승인 | decisions-fnj-works-nest, legacy-api-cutover-idempotent-delta-migration |
| 2026-09-12 | 집계(근무일수·지각·조퇴)는 도메인 설계 뒤로. 쓰기는 관리자만. 권한은 코드가 아니라 데이터(배정)로 | erp-employee-domain-rules |
| 2026-09-18 | 근태 쓰기 단기 권한 = developer 또는 `FNJ_PM_Assignment.can_edit`(상위 부서 포함). 직급 문자열은 보지 않음 | decisions-fnj-works-nest |
| 2026-10-08 | 박물관 인원은 FNJ 직고용, 현장 관리자 승인 = 고용주 승인, 발주처 인원은 결재자 불가, 주 12시간 초과는 경고, 인정 = 신청 시간, 조직도 정본 = ERP | korean-hr-erp-domain-precedents-2026 §5 |
| 2026-10-09 | 근태 노출 범위를 서버가 강제(예외 없음). 임원 3명은 8개 루트 열람 배정, 소속 부서 없는 40명은 자동 연결하지 않음 | decisions-fnj-works-nest |
| 2026-10-13 | 근태·카드 권한 원천을 IAM 으로 이관. iam 장애 시 레거시 폴백 없이 거부(B2) | decisions-fnj-works-nest |
| 2026-10-13 | 휴가 관리는 사업장 카드가 아니라 ERP 사이드바 1곳 | 코드 `features/erp/vacation` 주석 |
| 2026-10-19 | 옛 근태 앱 재조회·구 express 중지는 결정권자 직접 지시 때만(9-09 "2주 병행 후 중지" 대체) | decisions-fnj-works-nest |
| 2026-10-28 | 알림(ntf) = 알림함 + MM, 조용한 시간 기본 꺼짐 | decisions-fnj-works-nest |
| 2026-12-03 | 권한은 사람 화면 한 곳에서 고치고 저장 전 확인 | decisions-fnj-works-admin |
| 2026-12-10 | 모바일 홈 "이번 주 야근" = ISO 주. 연차 칸은 원천 없으면 null | decisions-fnj-works-nest |
| 2026-12-13 | 야근·월 마감 화면 숨김(`OVERTIME_VISIBLE=false`) | decisions-fnj-works-admin |
| 2026-12-17 | 결재 상태 철자를 마스터 C13 으로 일괄 전환. mst 스키마 신설, 마스터 코드 v7.1(근태 관련 23묶음) 적재 | decisions-fnj-works-nest, ledger-erp-pg-2026-12 |
| 보류(2026-12-07) | 퇴사 시 ERP 역할·카드·근태 권한 회수, 재입사 자동 복원 안 함(#282 → #290 묶음) | decisions-fnj-works-nest |

### 13.2 미결 안건 (ERP 도메인 회의 초안, 기준 2026-12-10, 결과 칸 모두 비어 있음)

| 안건 | 항목 | 지금 상태·권고 | 이 문서의 해당 프로세스 |
|---|---|---|---|
| 1 연차 | 기준일 · 단위 · 1년 미만 · 이월 · 사용 촉진 · 시작 잔여 · 특별휴가 | 기준일은 HR 엑셀 수기 | P7 |
| 2 휴일근무·대휴 | 휴일 대체/보상휴가 분리, 합의서 규칙화, 기한, 단위 | 두 제도 모두 근로자대표 서면합의 있음. 권고 = 따로 만든다 | P8, P10 |
| 3 야근 | 흐름 · 시각 · 30분 단위 · 식사 · 사후 신청(급여 마감 전) · 승인자 | 권고 = 사전 승인 → 퇴근 QR 로 시간 계산 → 같으면 자동 확정 | P8 |
| 4 출퇴근·마감 | 누락 정정 신청 · 지각·조퇴는 기록만 · 월 마감은 HR + 마감 뒤 잠금 · 회사 휴일 = HR 달력 · 사람 키 `user_seq` 전환(출퇴근의 93% 가 사업장 직원) | 근태 리포트에 마감 잠금 없음(지금) | P4, P5, P9, P10 |
| 5 사업장 | hr 확장(A안) · 휴가 재설계(#30) · 휴일 기준(월 휴관, 야근은 토·일 휴일) · FNJ 고용 전체 · 사업장 고용 59건 적재 · 현장 장 1단 결재 + 월 마감 hr_admin 확정 | | P7~P10 |

### 13.3 사고·함정 이력

| 날짜 | 사고 | 원인 → 조치 | 근거 |
|---|---|---|---|
| 2026-06-12 | 화폐박물관만 위치 모드로 뜸 | QR 부서 판정에 화폐박물관 누락 → `includes('화폐박물관')` 추가. 부서명 문자열 판정이 근본 원인 | case-fnj-works-qr-mode-currency-museum-missing |
| 2026-09-09 | v2 직후 세션 갇힘(로그아웃 메뉴 사라짐) | 헤더가 name 있을 때만 메뉴 렌더 → v2.0.1 에서 항상 렌더·토큰에서 복원·부팅 정규화 | case-spa-cutover-stale-session-trap |
| 2026-09-09 | 홈 진입만으로 `today2` 230회+ 호출 | 저장값 파싱 결과를 훅 의존성에 사용 → 캐시 | fnj-works-repo-overview |
| 2026-09-09 | QR 흰 화면, QR 부서 61명 등록 불가 | 이펙트 안 동기 throw → 포털 마운트 대기·safeStop | fe-bible §14 |
| 2026-09-09 | 내 리포트 과거 연도 누락 | 상한 500 → 2000(164명 중 33명 초과) | fnj-works-repo-overview |
| 2026-09-12 | 관리자 화면이 MariaDB 를 봐서 새 앱 기록이 안 보임 → 관리자가 수기 입력해 중복 | 리포트를 PG 로 전환 | 코드 주석 |
| 2026-09-12 | 부서 관리자 리포트 403 | `isHrAdmin` 검사 → v1.3.1 에서 되돌림 | erp-attendance-access-matrix-2026-09-12 |
| 2026-09-18 | 항공박물관 총괄 수정 403 | `is_pm` 이 실데이터 0 → PM 배정 can_edit 로 판정 | 코드 주석(hr-authz) |
| v2 | 근태 2건 중복 등록 가능 | 스캔 콜백 클로저의 낡은 state → ref | fe-bible §14 |

함정: `FNJ_PM_Assignment` 는 MariaDB 라 어느 슬롯에서 바꿔도 전 환경에 즉시 적용된다 · 이관 중에는 두 저장소가 동시에 진실 · PG id 와 옛 seq 가 같은 숫자 공간.

### 13.4 장부(운영 변경) 기록

| 시각 | 장부 | 내용 |
|---|---|---|
| 2026-11-25 16:48 | ledger-nest | nest v1.42.0 근태 쓰기 로그에 수정 전 값·행위자·대상 |
| 2026-11-25 22:35 | ledger-erp-pg-2026-11 | hr 마이그 `20261125150000_hr_attendance_audit` → `hr.FNJ_HR_attendance_audit` 신설 |
| 2026-11-25 22:37 | ledger-nest | nest v1.43.0 근태·휴가 수정 이력 1단계(#189) |
| 2026-11-26 02:24 | ledger-nest | nest v1.44.0 이력 → act 워커(60초, `ACT_ATTENDANCE_LINK`) |
| 2026-11-26 02:29 | ledger-nest | admin v2.21.0 부서별 근태 "수정 이력" 탭 |
| 2026-12-13 20:06 | ledger-nest-2026-12-02 | admin v2.31.0 야근 진입점·표시 숨김(#66) |
| 2026-12-13 21:07 | ledger-erp-pg-2026-12 | 카드 22 설명에서 '월 마감' 제거(fnjdev UPDATE) |
| 2026-12-17 19:32 | ledger-erp-pg-2026-12 | mst 스키마 신설, 마스터 코드 v7.1 적재, wf 상태 철자 전환 |
| 2026-12-17 | ledger-nest-2026-12-03 | nest v1.59.0 `GET /admin/erp/master/groups` |

2026-10 근태 권한 role_grant 발급 기록은 archive 장부(erp-pg-ops-log-2026-10)에 사람별로 있다(개인 정보라 여기 옮기지 않음).

### 13.5 사내지식 문서끼리 어긋나는 점

1. 구 express(`api.fnj.i234.me`) — fnj-works-repo-overview 는 "2주 병행 후 폐기 예정". 2026-10-19 결정은 "결정권자 직접 지시 때만 중지". 지금 떠 있는지는 어느 문서도 확인하지 못함.
2. 권한 원천 — access matrix·domain-rules 는 `FNJ_PM_Assignment`, erp-access-model-current 는 운영 iam. 지금 기준은 iam.
3. 조회 범위 — access matrix(archive)는 "클라이언트가 정함", 2026-10-09 이후 서버 강제.
4. fnj-works-attendance-mode-dispatch — v1 파일·엔드포인트 기준이라 낡음. v2 정본은 `src/lib/auth.ts` 와 `/admin/hr/attendance`.
5. 야근·월 마감 — 화면은 숨겼고 백엔드·라우트는 남음. 회의 초안은 월 마감을 미결로 둔다.
6. 공휴일 표 — 사내지식에 표·API 서술이 없다(`hr.FNJ_HR_holiday` 는 코드·DB 에 있고 2026년 20행).

---

## 14. 부록 A — PG 표 정의 (운영 `erp_iam` 카탈로그)

표기: 필수 ● = NOT NULL. 키 = PK / FK → 대상. 건수는 2026-12-18 실측.

#### `hr.FNJ_HR_attendance` — 57,374건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `id` | bigint | ● | PK |
| `org` | varchar(16) | ● |  |
| `user_seq` | integer | ● |  |
| `user_name` | varchar(64) |  |  |
| `state` | varchar(8) | ● |  |
| `latitude` | double precision |  |  |
| `longitude` | double precision |  |  |
| `location` | varchar(255) |  |  |
| `ip` | varchar(64) |  |  |
| `platform` | varchar(32) |  |  |
| `device_name` | varchar(64) |  |  |
| `created_by` | varchar(32) |  |  |
| `logged_at` | timestamptz | ● |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |
| `source_table` | varchar(64) |  |  |
| `legacy_seq` | integer |  |  |
| `updated_by` | varchar(32) |  |  |

#### `hr.FNJ_HR_attendance_audit` — 18건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `audit_id` | bigint | ● | PK |
| `entity` | varchar(16) | ● |  |
| `entity_id` | bigint | ● |  |
| `action` | varchar(16) | ● |  |
| `org` | varchar(16) | ● |  |
| `target_seq` | integer | ● |  |
| `actor_seq` | integer | ● |  |
| `before` | jsonb |  |  |
| `after` | jsonb |  |  |
| `source` | varchar(24) | ● |  |
| `occurred_at` | timestamptz | ● |  |

#### `hr.FNJ_HR_vacation` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `id` | bigint | ● | PK |
| `org` | varchar(16) | ● |  |
| `user_seq` | integer | ● |  |
| `user_name` | varchar(64) |  |  |
| `user_department` | varchar(64) |  |  |
| `user_department_detail` | varchar(64) |  |  |
| `memo` | varchar(500) |  |  |
| `vacation_type` | varchar(32) |  |  |
| `vacation_type_name` | varchar(64) |  |  |
| `start_at` | varchar(32) |  |  |
| `start_date` | varchar(16) |  |  |
| `end_at` | varchar(32) |  |  |
| `end_date` | varchar(16) |  |  |
| `width` | numeric(5,2) |  |  |
| `half` | varchar(16) |  |  |
| `state` | varchar(16) | ● |  |
| `confirm` | varchar(16) |  |  |
| `confirm_name` | varchar(64) |  |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |
| `source_table` | varchar(64) |  |  |
| `legacy_seq` | integer |  |  |

#### `hr.FNJ_HR_vacation_type` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `id` | integer | ● | PK |
| `org` | varchar(16) | ● |  |
| `type_number` | integer | ● |  |
| `type` | varchar(32) | ● |  |
| `name` | varchar(64) | ● |  |
| `size` | double precision | ● |  |
| `descript` | varchar(255) |  |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |
| `legacy_seq` | integer |  |  |

#### `hr.FNJ_HR_overtime` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `overtime_id` | integer | ● | PK |
| `site_id` | integer | ● | FK → org.ORG_site |
| `subject_person_id` | integer | ● |  |
| `subject_employment_id` | integer | ● | FK → org.ORG_employment |
| `pre_doc_id` | integer |  | FK → wf.WF_doc, wf.WF_doc_revision |
| `pre_revision` | integer |  | FK → wf.WF_doc_revision |
| `report_doc_id` | integer |  | FK → wf.WF_doc, wf.WF_doc_revision |
| `report_revision` | integer |  | FK → wf.WF_doc_revision |
| `plan_start_at` | timestamptz |  |  |
| `plan_end_at` | timestamptz |  |  |
| `actual_start_at` | timestamptz |  |  |
| `actual_end_at` | timestamptz |  |  |
| `attributed_date` | date | ● |  |
| `iso_week` | varchar(8) | ● |  |
| `period_ym` | varchar(7) | ● |  |
| `day_kind` | varchar(16) | ● |  |
| `requested_at` | timestamptz | ● |  |
| `pre_deadline_at` | timestamptz |  |  |
| `request_timing` | varchar(16) | ● |  |
| `status` | varchar(16) | ● |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |

#### `hr.FNJ_HR_month_close` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `month_close_id` | integer | ● | PK |
| `site_id` | integer | ● | FK → org.ORG_site |
| `ym` | varchar(7) | ● |  |
| `round` | integer | ● |  |
| `state` | varchar(16) | ● |  |
| `export_id` | varchar(64) |  |  |
| `export_sha256` | varchar(64) |  |  |
| `confirmed_by_person_id` | integer |  |  |
| `confirmed_at` | timestamptz |  |  |
| `created_at` | timestamptz | ● |  |

#### `hr.FNJ_HR_month_close_item` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `month_close_item_id` | integer | ● | PK |
| `month_close_id` | integer | ● | FK → hr.HR_month_close |
| `overtime_id` | integer | ● | FK → hr.HR_overtime |
| `doc_id` | integer | ● | FK → wf.WF_doc_revision |
| `revision` | integer | ● | FK → wf.WF_doc_revision |
| `recognized_minutes` | integer | ● |  |
| `calc` | jsonb | ● |  |

#### `hr.FNJ_HR_adjustment` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `adjustment_id` | integer | ● | PK |
| `overtime_id` | integer | ● | FK → hr.HR_overtime |
| `origin_month_close_item_id` | integer | ● | FK → hr.HR_month_close_item |
| `applied_ym` | varchar(7) | ● |  |
| `previous_minutes` | integer | ● |  |
| `new_minutes` | integer | ● |  |
| `delta_minutes` | integer | ● |  |
| `reason` | varchar(500) | ● |  |
| `doc_id` | integer |  | FK → wf.WF_doc, wf.WF_doc_revision |
| `created_at` | timestamptz | ● |  |
| `calc` | jsonb |  |  |
| `month_close_id` | integer |  | FK → hr.HR_month_close |
| `previous_adjustment_id` | integer |  | FK → hr.HR_adjustment |
| `revision` | integer |  | FK → wf.WF_doc_revision |

#### `hr.FNJ_HR_holiday` — 20건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `holiday_id` | integer | ● | PK |
| `year` | integer | ● |  |
| `version` | integer | ● |  |
| `date` | date | ● |  |
| `name` | varchar(64) | ● |  |
| `kind` | varchar(16) | ● |  |
| `created_at` | timestamptz | ● |  |

#### `hr.FNJ_HR_emergency_contact` — 0건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `contact_id` | integer | ● | PK |
| `person_id` | integer | ● |  |
| `name` | varchar(50) | ● |  |
| `relation` | varchar(20) |  |  |
| `phone_normalized` | varchar(20) | ● |  |
| `updated_by_person_id` | integer |  |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |

#### `hr.FNJ_HR_sync_intent` — 17건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `sync_intent_id` | bigint | ● | PK |
| `kind` | varchar(32) | ● |  |
| `person_id` | integer | ● |  |
| `employment_change_id` | integer |  |  |
| `desired` | jsonb | ● |  |
| `not_before` | timestamptz | ● |  |
| `status` | varchar(32) | ● |  |
| `attempts` | integer | ● |  |
| `last_error` | varchar(500) |  |  |
| `next_at` | timestamptz | ● |  |
| `created_at` | timestamptz | ● |  |
| `done_at` | timestamptz |  |  |

#### `org.FNJ_ORG_site` — 4건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `site_id` | integer | ● | PK |
| `code` | varchar(32) | ● |  |
| `name` | varchar(100) | ● |  |
| `legal_entity_id` | integer | ● | FK → org.ORG_legal_entity |
| `kind` | varchar(16) | ● |  |
| `active` | boolean | ● |  |
| `created_at` | timestamptz | ● |  |

#### `org.FNJ_ORG_unit` — 33건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `org_unit_id` | integer | ● | PK |
| `code` | varchar(64) | ● |  |
| `site_id` | integer | ● | FK → org.ORG_site |
| `parent_id` | integer |  | FK → org.ORG_unit |
| `kind` | varchar(16) | ● |  |
| `name` | varchar(100) | ● |  |
| `sort_order` | integer | ● |  |
| `valid_from` | date | ● |  |
| `valid_to` | date |  |  |
| `active` | boolean | ● |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |

#### `org.FNJ_ORG_employment` — 109건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `employment_id` | integer | ● | PK |
| `person_id` | integer | ● |  |
| `legal_entity_id` | integer | ● | FK → org.ORG_legal_entity |
| `emp_no` | varchar(32) |  |  |
| `employment_type` | varchar(16) | ● |  |
| `grade_code` | varchar(32) |  |  |
| `hired_on` | date |  |  |
| `left_on` | date |  |  |
| `work_start` | varchar(5) | ● |  |
| `work_end` | varchar(5) | ● |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |

#### `org.FNJ_ORG_assignment` — 88건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `assignment_id` | integer | ● | PK |
| `employment_id` | integer | ● | FK → org.ORG_employment |
| `org_unit_id` | integer | ● | FK → org.ORG_unit |
| `is_primary` | boolean | ● |  |
| `is_head` | boolean | ● |  |
| `position_code` | varchar(32) |  |  |
| `display_title` | varchar(64) |  |  |
| `valid_from` | date | ● |  |
| `valid_to` | date |  |  |
| `reason` | varchar(200) |  |  |
| `created_at` | timestamptz | ● |  |
| `created_by_person_id` | integer |  |  |

#### `org.FNJ_ORG_external_key` — 138건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `external_key_id` | integer | ● | PK |
| `source_system` | varchar(32) | ● |  |
| `source_namespace` | varchar(64) | ● |  |
| `source_key` | varchar(64) | ● |  |
| `target_type` | varchar(32) | ● |  |
| `target_id` | integer |  |  |
| `confirmed` | boolean | ● |  |
| `note` | varchar(200) |  |  |
| `created_at` | timestamptz | ● |  |

#### `org.FNJ_ORG_unit_card_access` — 1건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `unit_card_access_id` | integer | ● | PK |
| `org_unit_id` | integer | ● | FK → org.ORG_unit |
| `card_id` | integer | ● |  |
| `include_children` | boolean | ● |  |
| `granted_by_person_id` | integer |  |  |
| `created_at` | timestamptz | ● |  |
| `revoked_at` | timestamptz |  |  |
| `revoked_by_person_id` | integer |  |  |

#### `iam.FNJ_IAM_role_grant` — 약 1,130건(추정)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `grant_id` | integer | ● | PK |
| `person_id` | integer | ● | FK → iam.IAM_person |
| `scope_type` | iam.scope_type | ● |  |
| `scope_id` | integer | ● |  |
| `role` | varchar(30) | ● |  |
| `granted_by_person_id` | integer |  |  |
| `created_at` | timestamptz | ● |  |
| `revoked_at` | timestamptz |  |  |
| `revoked_by_person_id` | integer |  |  |

#### `iam.FNJ_IAM_teacher_link` — 약 1,582건(추정)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `link_id` | integer | ● | PK |
| `person_id` | integer | ● | FK → iam.IAM_person |
| `teacher_seq` | integer | ● |  |
| `is_primary` | boolean | ● |  |
| `merge_source` | iam.merge_source | ● |  |
| `created_at` | timestamptz | ● |  |

#### `wf.FNJ_WF_doc` — 약 100건(추정)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `doc_id` | integer | ● | PK |
| `doc_type` | varchar(32) | ● |  |
| `doc_no` | varchar(40) |  |  |
| `site_id` | integer | ● | FK → org.ORG_site |
| `legal_entity_id` | integer | ● | FK → org.ORG_legal_entity |
| `author_person_id` | integer | ● |  |
| `subject_person_id` | integer | ● |  |
| `subject_employment_id` | integer | ● | FK → org.ORG_employment |
| `attribution_assignment_id` | integer | ● | FK → org.ORG_assignment |
| `org_unit_id` | integer | ● | FK → org.ORG_unit |
| `unit_path` | integer[] |  |  |
| `status` | varchar(16) | ● |  |
| `current_revision` | integer | ● |  |
| `approved_revision` | integer |  |  |
| `current_round` | integer | ● |  |
| `period_ym` | varchar(7) | ● |  |
| `retention_class` | varchar(16) | ● |  |
| `idempotency_key` | varchar(64) |  |  |
| `submitted_at` | timestamptz |  |  |
| `decided_at` | timestamptz |  |  |
| `created_at` | timestamptz | ● |  |
| `updated_at` | timestamptz | ● |  |
| `engagement_slug` | varchar(80) |  |  |

#### `wf.FNJ_WF_doc_revision` — 약 108건(추정)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `doc_revision_id` | integer | ● | PK |
| `doc_id` | integer | ● | FK → wf.WF_doc |
| `revision` | integer | ● |  |
| `payload` | jsonb | ● |  |
| `header_snapshot` | jsonb | ● |  |
| `calc` | jsonb |  |  |
| `created_by_person_id` | integer | ● |  |
| `created_at` | timestamptz | ● |  |

#### `wf.FNJ_WF_doc_step` — 약 266건(추정)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `doc_step_id` | integer | ● | PK |
| `doc_id` | integer | ● | FK → wf.WF_doc, wf.WF_doc_revision |
| `round` | integer | ● |  |
| `seq` | integer | ● |  |
| `step_role` | varchar(16) | ● |  |
| `assignee_person_id` | integer |  |  |
| `state` | varchar(16) | ● |  |
| `act` | varchar(16) |  |  |
| `acted_by_person_id` | integer |  |  |
| `acted_at` | timestamptz |  |  |
| `revision` | integer |  | FK → wf.WF_doc_revision |
| `comment` | varchar(500) |  |  |
| `created_at` | timestamptz | ● |  |
| `assignee_role` | varchar(30) |  |  |
| `signature_id` | integer |  |  |
| `assign_gen` | integer | ● |  |

#### `mst.FNJ_MST_group` — 23건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `group_id` | varchar(8) | ● | PK |
| `name` | varchar(80) | ● |  |
| `kind` | varchar(20) | ● |  |
| `owner` | varchar(20) |  |  |
| `stage` | smallint |  |  |
| `record` | text |  |  |
| `rule` | text |  |  |
| `policy` | text |  |  |
| `pending` | text[] |  |  |
| `first_release` | varchar(40) | ● | FK → mst.MST_release |
| `last_release` | varchar(40) |  | FK → mst.MST_release |

#### `mst.FNJ_MST_value` — 155건(실측)

| 칸 | 타입 | 필수 | 키 |
|---|---|---|---|
| `group_id` | varchar(8) | ● | PK · FK → mst.MST_field |
| `field_key` | varchar(40) | ● | PK · FK → mst.MST_field |
| `code` | varchar(40) | ● | PK |
| `label` | varchar(80) | ● |  |
| `sort_order` | integer | ● |  |
| `use_state` | varchar(16) | ● |  |
| `parent_code` | varchar(40) |  |  |
| `origin` | varchar(40) |  |  |
| `valid_from_release` | varchar(40) | ● | FK → mst.MST_release |
| `valid_to_release` | varchar(40) |  | FK → mst.MST_release |
| `replaced_by` | varchar(40) |  |  |

## 15. 부록 B — 레거시 MariaDB 표 (nest 엔티티 기준, 실측 아님)

| 표 | 근태에서의 역할 | 엔티티가 매핑한 칸 |
|---|---|---|
| `FNJ_teacher` | 직원·강사 마스터. JWT 사람 키 `seq`. 연차 부여 원천 `has_vacation`. 부서 `department`(문자열)·`department_detail`·`department_position`·관계형 부서 | `seq`🔑 · `name` · `role` · `has_vacation` · `department` · `department_detail` · `department_position` · `teacher_type` · `db_state`(재직) · `is_pm` · `start_date` · `end_date` · `retire_date` 외 |
| `FNJ_TEAM_Department` | 레거시 부서 트리(근태 범위·편집 판정의 기준) | `id`🔑 · `name` · `parent`(자기 참조) · `project`(TeamProject) |
| `FNJ_TEAM_TeamProject` | 근태 카드 4개(`url` = `fnj-works`·`fnj-works-aviation`·`fnj-works-science`·`fnj-works-currency`, `root_department_id` = 운영사 3곳 18·20·31, 본사 null) | `id`🔑 · `name` · `url` · `root_department_id` · 아이콘 칸 |
| `FNJ_PM_Assignment` | 근태 권한(레거시 원천). 부서 단위 열람/편집 | `id`🔑 · `user_seq` · `department_id` · `project` · `can_edit` |
| `FNJ_employee_attendance` | 근태 v1 출퇴근(2026-09-09 이관 완료, 지금은 읽기만) | `seq`🔑 · `user_seq` · `latitude` · `longitude` · `state` · `user_name` · `location` · (createdAt·updatedAt) |
| `SWA_employee_attendance` | SWA 조직 v1 출퇴근(폐기) | 이관 35행 |
| `FNJ_employee_vacation`·`_vacation_type` | 근태 v1 휴가(7행, 미이관) | — |
