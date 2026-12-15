-- 근태모듈 테이블 초안 (PostgreSQL 기준) — 화폐박물관 근태 시스템 개발 요구사항 명세서 v1.0 3장을 옮김
-- 초안입니다. 코드 칸(code)은 마스터코드 묶음(master_code 표)에서 값을 읽고, 금액·비율은 pay_rule에 둡니다.
-- 공통 컬럼 created_at, created_by, updated_at, updated_by는 모든 표에 붙입니다(아래에서는 줄임).
-- 미결정(D1~D9)·근태 규정 결정 14가지는 코드에 박지 말고 설정값으로 둡니다.

-- 마스터코드(묶음 · 값). ERP Map '마스터코드 설정'과 같은 내용
CREATE TABLE master_code (
  grp         text NOT NULL,              -- 묶음 이름(예: 근무 코드(사업장), 재직 상태)
  code        text NOT NULL,              -- 저장 값(예: ANNUAL)
  label       text NOT NULL,              -- 화면 표시(예: 연차)
  site_id     text,                       -- 사업장별 값이면 사업장, 공통이면 NULL
  sort        int  NOT NULL DEFAULT 0,
  active      boolean NOT NULL DEFAULT true,
  PRIMARY KEY (grp, code)
);

CREATE TABLE site (
  site_id     text PRIMARY KEY,           -- 사업장(SY-01-02)
  name        text NOT NULL,
  week_start  text NOT NULL DEFAULT 'SUN' CHECK (week_start IN ('SUN','MON')),  -- 주휴 판정 주 시작(D2)
  ot_week_start text NOT NULL DEFAULT 'MON',                                   -- 주 12시간 집계 주 시작(결정 010)
  min_staff   jsonb                       -- 직무별 최소 인원(V10)
);

CREATE TABLE employee (
  employee_id     text PRIMARY KEY,
  person_id       text NOT NULL,          -- 통합 인물 번호(M04 사람, SY-02-01)
  site_id         text NOT NULL REFERENCES site,  -- M02 사업장
  name            text NOT NULL,
  employment_type text NOT NULL,          -- REGULAR / SHORT — C10 소득 구분(근로→REGULAR, 사업→SHORT)에서 정함
  work_hours      text NOT NULL,          -- master_code: 근로시간(C10②) 통상 / 단시간
  weekly_hours    numeric(4,1),           -- 주 소정근로시간(단시간이면 필수)
  pay_grade       text NOT NULL,          -- M03 조직·직책(직책 표준)
  duty            text NOT NULL,          -- M03 조직·직책(직무 표준)
  hire_date       date NOT NULL,
  leave_date      date,
  contract_start  date NOT NULL,
  contract_end    date NOT NULL,
  status          text NOT NULL           -- master_code: 재직 상태(C11) → ACTIVE / LEFT
);

-- 민감정보: 별도 저장소(SY-04-01). 본사 급여 담당만, 컬럼 단위 암호화
CREATE TABLE employee_secure (
  employee_id     text PRIMARY KEY REFERENCES employee,
  resident_no_enc bytea NOT NULL,
  bank_name_enc   bytea NOT NULL,
  account_no_enc  bytea NOT NULL,
  effective_from  date  NOT NULL
);

CREATE TABLE pay_rule (
  pay_rule_id     bigserial PRIMARY KEY,
  scope_type      text NOT NULL CHECK (scope_type IN ('EMPLOYEE','GRADE','SITE')),
  scope_key       text NOT NULL,
  item            text NOT NULL,          -- master_code: 급여 기준 항목(BASE_PAY …)
  amount          numeric NOT NULL,
  effective_from  date NOT NULL,
  effective_to    date                    -- 같은 scope·item의 기간이 겹치면 저장 거부(제약 또는 트리거)
);

CREATE TABLE work_code (
  site_id         text NOT NULL REFERENCES site,
  code            text NOT NULL,          -- master_code: 근태 코드(C12) · 근무조(HR 파트 코드)
  label           text NOT NULL,
  work_day_value  numeric NOT NULL,       -- 1 / 0.5 / 0
  paid            text NOT NULL,          -- PAID / UNPAID / NONE (미정 코드는 active=false)
  leave_deduct    numeric NOT NULL DEFAULT 0,
  comp_deduct     numeric NOT NULL DEFAULT 0,
  active          boolean NOT NULL DEFAULT true,
  PRIMARY KEY (site_id, code)
);

CREATE TABLE site_calendar (
  site_id       text NOT NULL REFERENCES site,
  date          date NOT NULL,
  day_type      text NOT NULL,            -- master_code: 사업장 날 구분 OPEN / CLOSED / HOLIDAY_OPEN / HOLIDAY_CLOSED
  holiday_name  text,
  PRIMARY KEY (site_id, date)
);

CREATE TABLE attendance_day (
  employee_id           text NOT NULL REFERENCES employee,
  work_date             date NOT NULL,
  planned_code          text,             -- work_code
  actual_code           text,             -- work_code, 확정 시 필수(V01)
  clock_in              time,             -- 단기 필수(V05)
  clock_out             time,
  break_min             int  NOT NULL DEFAULT 60,
  worked_min            int,              -- 자동: clock_out − clock_in − break_min
  late_min              int,
  early_leave_min       int,
  work_reason           text,             -- master_code: 근무 사유, 단기 필수
  cover_for_employee_id text REFERENCES employee,  -- LEAVE_COVER면 필수(V03)
  confirmed_by          text REFERENCES employee,
  confirmed_at          timestamptz,
  entered_by_proxy      boolean NOT NULL DEFAULT false,
  PRIMARY KEY (employee_id, work_date)
);

CREATE TABLE leave_grant (
  leave_grant_id      bigserial PRIMARY KEY,
  employee_id         text NOT NULL REFERENCES employee,
  leave_type          text NOT NULL,      -- master_code: 근태 코드(C12) 휴가 값 ANNUAL / COMP / OFFICIAL
  grant_period_start  date NOT NULL,
  grant_period_end    date NOT NULL,
  grant_month         date NOT NULL,
  days                numeric NOT NULL
);

CREATE TABLE leave_use (
  leave_use_id  bigserial PRIMARY KEY,
  employee_id   text NOT NULL,
  work_date     date NOT NULL,
  leave_type    text NOT NULL,
  days          numeric NOT NULL,         -- 1 / 0.5
  requested_at  timestamptz,
  approved_by   text REFERENCES employee,
  approved_at   timestamptz,
  FOREIGN KEY (employee_id, work_date) REFERENCES attendance_day
);
-- 잔여는 저장하지 않음: Σ leave_grant.days − Σ leave_use.days (음수면 V04)

CREATE TABLE overtime_request (
  overtime_id       bigserial PRIMARY KEY,
  employee_id       text NOT NULL REFERENCES employee,
  work_date         date NOT NULL,
  ot_type           text NOT NULL,        -- master_code: 연장·휴일근로 구분
  planned_min       int  NOT NULL,
  requested_at      timestamptz NOT NULL,
  pre_approved_by   text REFERENCES employee,
  pre_approved_at   timestamptz,
  actual_start      timestamptz,
  actual_end        timestamptz,
  actual_min        int,
  post_confirmed_by text REFERENCES employee,
  post_confirmed_at timestamptz,
  compensation      text NOT NULL,        -- master_code: 보상 방식 PAY / COMP_LEAVE
  status            text NOT NULL         -- REQUESTED → APPROVED → DONE → CONFIRMED / REJECTED
);

CREATE TABLE personnel_change (
  change_id      bigserial PRIMARY KEY,
  employee_id    text REFERENCES employee, -- 입사 외 필수
  change_type    text NOT NULL,            -- master_code: 인사 변동 종류
  effective_date date NOT NULL,
  last_work_date date,                     -- LEAVE면 필수
  reason         text,                     -- master_code: 퇴사 사유, LEAVE면 필수
  reason_text    text,
  before_value   jsonb,
  after_value    jsonb,
  attachment_id  text,                     -- HIRE면 필수(근로계약서)
  status         text NOT NULL             -- SUBMITTED / APPROVED / REJECTED
);

CREATE TABLE month_close (
  site_id           text NOT NULL REFERENCES site,
  close_month       date NOT NULL,         -- 귀속월(그 달 1일)
  status            text NOT NULL,         -- master_code: 월 마감 상태
  site_confirmed_by text, site_confirmed_at timestamptz,
  hq_reviewed_by    text, hq_reviewed_at    timestamptz,
  locked_at         timestamptz,
  reopened_reason   text,
  version           int NOT NULL DEFAULT 1, -- 다시 열면 이전 스냅샷을 버전으로 남김
  PRIMARY KEY (site_id, close_month)
);

CREATE TABLE month_close_item (
  site_id       text NOT NULL,
  close_month   date NOT NULL,
  version       int  NOT NULL,
  employee_id   text NOT NULL REFERENCES employee,
  totals        jsonb NOT NULL,            -- 집계 컬럼(급여산정 일수, 근무·연차 일수, 연장·휴일, 무급, 퇴사·잔여, 단기 근무일·주별 시간 …)
  calc_detail   jsonb NOT NULL,            -- 날짜·주별 시간·적용 단가(집계 근거)
  PRIMARY KEY (site_id, close_month, version, employee_id)
);

CREATE TABLE validation_issue (
  issue_id        bigserial PRIMARY KEY,
  site_id         text NOT NULL,
  close_month     date NOT NULL,
  rule_id         text NOT NULL,           -- V01 … V13
  employee_id     text,
  work_date       date,
  severity        text NOT NULL CHECK (severity IN ('ERROR','WARN')),
  message         text NOT NULL,
  resolved_by     text, resolved_at timestamptz, resolution_note text
);

-- 감사 기록: 쓰기·수정·승인·잠금·내보내기·민감정보 열람. UPDATE·DELETE 권한을 주지 않음
CREATE TABLE audit_log (
  log_id      bigserial PRIMARY KEY,
  table_name  text NOT NULL,
  record_key  text NOT NULL,
  action      text NOT NULL,
  before      jsonb,
  after       jsonb,
  actor       text NOT NULL,
  at          timestamptz NOT NULL DEFAULT now(),
  reason      text
);
