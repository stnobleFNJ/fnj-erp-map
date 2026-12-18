# ERP PostgreSQL 스키마 정리 (erp-pg CT134 `erp_iam` 운영)

- 실측: 운영 `erp_iam` 카탈로그 2026-12-18T01:49:12Z, 스테이징 `erp_iam_dev` 2026-12-18T01:49:18Z. 읽기 전용(`BEGIN READ ONLY`, 롤 erp_ops_be → erp_app/erp_dev_app, application_name `ops:…:stnoble-schema-inventory`).
- 행 수는 `pg_class.reltuples` **추정치**다(통계 기반, 실제 COUNT 아님). 행 내용은 읽지 않았다.
- 스키마 설명(묶음·상태·책임)은 nest 레포 `prisma/DOMAINS.md`(main c28b8a1, 2026-12-17)에서 가져왔다.

## 1. 스키마 한눈에

| 스키마 | 묶음 | 표/뷰 (운영) | 추정 행 합 | 스테이징 표 | Prisma 클라이언트 | 책임 |
|---|---|---|---|---|---|---|
| `act` | 공통 기반 | 6 | 2,184 | 6 | 메인 | 사용자 행위 기록 공통 계약(명령, 사건, 관계, 기준선, 관측). 추가 전용 |
| `agent_auth` | 사람·권한 | 7 | 347 | 7 | 메인 | 에이전트(ERP MCP) 연결 승인: 승인 결정, 연결 승인(grant), MCP 로 보낼 이벤트·정책 변경/폐기 보고의 최초 ACK 영수증, 서버 간 서명 1회… |
| `classroom` | 교육 운영 | 15 | 18,010 | 15 | 메인 | 수업 실행 원장: 교안 부여, 교실(강사 × 학교·반 × 하루, 입장 번호·교실 학생), 수업 한 번, 참가자, 회차, 제출, 산출물, 웹 생성 기록(make-w… |
| `consult` | 독립 서비스 | 6 | 170 | 6 | `@fnj/consult-client` | 채널톡 상담 브리지: 상담 유형, 세션, 고객 연결, 요약 작업, 명령 로그 |
| `dxcheck` | 교육 운영 | 5 | 0 | 5 | 메인 | 외부 이벤트 명단 스냅샷, 예약·즉시 실행 의도, 실행권, 시도 및 대상별 결과 |
| `edu` | 독립 서비스 | 4 | 1,003 | 4 | `@fnj/edu-client` | 교육용 계정 지급(수강생 본인 확인 뒤 계정·인증서 열람) |
| `eduops` | 교육 운영 | 21 | 5,700 | 21 | 메인 | 교육 운영: 사업·과정·수업·일차(일차의 메모·차량과 변경 이력 포함)·차시(차시의 교안·비목 포함), 직배정, 파견·물류, 정산 추가분·잠금, 일정, 교안 부여… |
| `fin` | 조직·결재·재무 | 19 | 1,263 | 19 | ERP | 지출 수단(법인카드), 카드 내역, 지출 항목과 묶음, 계정·용도, 출장, 환급 계좌 변경, MM 영수증 수집 |
| `hr` | 조직·결재·재무 | 12 | 54,261 | 12 | ERP | 근태, 휴가, 야근, 월 마감, 조정, 공휴일, 비상연락처, 근태·휴가 수정 이력(attendance_audit, append-only, 근태 쓰기와 같은 hr … |
| `iam` | 사람·권한 | 14 | 7,094 | 14 | 메인 | 사람, 로그인 계정, 전사 역할 부여, 레거시 seq 다리, 외부 서비스 연결, ERP 로그인 세션(2026-11-21 #63, 현재 상태·최종 폐기 증거), 프… |
| `ins` | 강사 | 17 | 4,495 | 17 | 메인 | 강사 여부와 속성, 사업 참여, 온보딩 서류(사람 단위), 받기 건 제출서류(수업 단위, 2026-11-19 sub 에서 옮김), 정산 계좌, 학교·기관·은행 마… |
| `kioskpass` | 독립 서비스 | 7 | 10,015 | 7 | `@fnj/kioskpass-client` | 과학관 현장등록 키오스크: 기관, 운영 설정, 회차, 표 |
| `mcp` | 사람·권한 | 14 | 205 | 14 | 분리 | MCP 클라이언트 핀·OAuth 자격·연결 수명, 쓰기 계획과 일회용 본문 주소 메타(#140) |
| `msg` | 독립 서비스 | — (운영에 없음) | 0 | 8 | `@fnj/messenger-client` | 사내 메신저 PoC(2026-12-10 결정, nest #308~#310): 방(채널·1:1·소그룹), 멤버와 읽음 위치·가시 경계, 글과 방별 순번, 멘션, 스… |
| `mst` | 조직·결재·재무 | 6 | 155 | 6 | ERP | 마스터 코드 거울(nest 마일스톤 64, #340, 2026-12-17 결정권자 새 스키마 승인): 맵 정본(developer/erp/fnj-erp-map, 이… |
| `ntf` | 공통 기반 | 7 | 959 | 7 | ERP | ERP 공용 알림: 알림함 한 줄, MM 글과 앱 푸시 발송(채널 mm·push), 수신 설정(사람별 채널·조용한 시간, 사업장 기본 조용한 시간), 앱 기기 토… |
| `org` | 조직·결재·재무 | 13 | 334 | 13 | ERP | 법인, 사업장, 조직 단위, 고용, 소속(기간), ERP 역할 부여, 외부 키 다리 |
| `public` | - | 1 | 62 | 1 | - | - |
| `registry` | 공통 기반 | 13 | 389 | 13 | `@fnj/registry-client` | 사업 원장(등록부형 MDM): 사업·회차·발주처와 개발 사전(제품, kind product, 2026-12-05)의 영구 id, 이름 사전, 관계, 시스템 연결표… |
| `staffing` | 교육 운영 | 13 | 100,077 | 13 | 메인 | 수업 배정·신청의 정본(v1, 2026-11-22). 자리·배정·차시 예외·모집(회차, 신청)·역할 어휘 + 레거시 이관·리컨실(S3) + 스위치 세대(S3) |
| `survey` | 공통 기반 | 7 | 551 | 7 | 메인 | 범용 설문(공동 도메인): 양식(form_key 슬러그, 사용 중지), 발행판 불변의 판, 실시(자리 source 세 칸 전체 이력 유일, 평가 대상, 응답자 종… |
| `weekly` | 조직·결재·재무 | 5 | 3,842 | 5 | ERP | 주간업무보고 작업본과 AI 초안(상신본은 wf 판) |
| `wf` | 조직·결재·재무 | 9 | 2,490 | 9 | ERP | 결재 문서, 판(revision), 결재 단계, 첨부, 감사 사건, 열람 기록 |

합계: 운영 표·뷰 221개 / 칸 2523개 / 제약(PK·FK·UNIQUE) 472개 / enum 38개. 스테이징 표·뷰 229개.

## 2. 운영과 스테이징 차이 (표 단위)

스테이징에만 있음 (운영 전): `msg.FNJ_MSG_message`, `msg.FNJ_MSG_message_mention`, `msg.FNJ_MSG_push_outbox`, `msg.FNJ_MSG_room`, `msg.FNJ_MSG_room_member`, `msg.FNJ_MSG_thread`, `msg.FNJ_MSG_thread_follow`, `msg._prisma_migrations`

운영에만 있음: 없음

## 3. 스키마 간 FK (운영)

| 출발 스키마 | → 대상 스키마 | FK 수 |
|---|---|---|
| `classroom` | `iam` | 7 |
| `dxcheck` | `iam` | 3 |
| `eduops` | `iam` | 7 |
| `eduops` | `ins` | 1 |
| `fin` | `org` | 1 |
| `fin` | `wf` | 4 |
| `hr` | `org` | 3 |
| `hr` | `wf` | 7 |
| `ins` | `iam` | 7 |
| `ntf` | `org` | 1 |
| `staffing` | `iam` | 4 |
| `survey` | `iam` | 5 |
| `weekly` | `wf` | 1 |
| `wf` | `org` | 5 |

FK 가 없는 연결(값 참조: `person_id`, `engagement_slug`, `entity_type`+`entity_id` 등)은 `prisma/DOMAINS.md` 의 연결 칸이 정본이다.

## 4. 스키마별 표 상세 (운영)

칸 표기: `이름 타입` · `!` = NOT NULL · `*` = 기본값 있음 · 🔑 = PK. FK 는 표 아래 줄에 적는다.

### `act` — 공통 기반

사용자 행위 기록 공통 계약(명령, 사건, 관계, 기준선, 관측). 추가 전용

**FNJ_ACT_command** (표, 추정 512행)
- 칸: `command_id uuid`🔑! · `idem_scope character varying(40)` · `idem_key uuid` · `actor_person_id integer` · `actor_kind character varying(12)`! · `action character varying(40)`! · `target_type character varying(32)` · `target_id character varying(64)` · `body_hash bytea` · `result jsonb` · `http_status smallint` · `created_at timestamp(6) with time zone`!* · `finished_at timestamp(6) with time zone` · `agent_grant_id uuid` · `agent_grant_epoch integer` · `agent_service character varying(16)` · `agent_audience character varying(30)` · `agent_client_kind character varying(24)` · `agent_plan_id uuid`

**FNJ_ACT_entity_rev** (표, 추정 346행)
- 칸: `entity_type character varying(32)`🔑! · `entity_id character varying(64)`🔑! · `rev integer`!

**FNJ_ACT_event** (표, 추정 442행)
- 칸: `event_id bigint`🔑!* · `command_id uuid`! · `seq_in_command smallint`! · `entity_type character varying(32)`! · `entity_id character varying(64)`! · `entity_rev integer`! · `action character varying(40)`! · `occurred_at timestamp(6) with time zone`!* · `actor_person_id integer` · `actor_kind character varying(12)`! · `program_id integer` · `scope jsonb` · `changes jsonb` · `source character varying(10)`!* · `manifest_ver smallint`!

**FNJ_ACT_event_subject** (표, 추정 426행)
- 칸: `event_id bigint`🔑! · `person_id integer`🔑! · `role character varying(24)`🔑! · `basis character varying(24)`! · `basis_ref jsonb` · `session_ids integer[]`

**FNJ_ACT_observation** (표, 추정 458행)
- 칸: `observation_id bigint`🔑!* · `run_id uuid`! · `kind character varying(12)`! · `entity_type character varying(32)`! · `entity_id character varying(64)`! · `mirror_rev integer`! · `before jsonb` · `after jsonb` · `src_updated_at timestamp(6) without time zone` · `prev_observed_at timestamp(6) with time zone` · `observed_at timestamp(6) with time zone`!*

**FNJ_ACT_pending** (표, 추정 0행)
- 칸: `item_type character varying(12)`🔑! · `item_id bigint`🔑! · `consumer character varying(24)`🔑! · `state character varying(10)`!* · `lease_token uuid` · `lease_until timestamp(6) with time zone` · `attempts integer`!* · `next_at timestamp(6) with time zone`!* · `last_error text` · `done_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!*

### `agent_auth` — 사람·권한

에이전트(ERP MCP) 연결 승인: 승인 결정, 연결 승인(grant), MCP 로 보낼 이벤트·정책 변경/폐기 보고의 최초 ACK 영수증, 서버 간 서명 1회용 기록, 비밀번호 재확인 증거, 에이전트 요청의 보안 열람(가림 해제) 기록(#274, 추가 전용, 검색어 없음, request_id 로 상대 서비스 이력과 잇는다), MCP 호출 기록(#275, 한 호출 한 줄, 내용 없음, 보관 기본 365일. 추가 전용으로 지우지 않는 unmask_use 와 달리 call_log 는 보관 기간이 지난 줄을 nest 가 매일 지운다)

**agent_grant** (표, 추정 9행)
- 칸: `grant_id uuid`🔑! · `slot character varying(8)`! · `service character varying(16)`! · `decision_id uuid`! · `person_id integer`! · `legacy_seq integer` · `client_id character varying(512)`! · `client_kind character varying(24)`! · `resource character varying(512)`! · `scopes character varying(16)[]` · `epoch integer`!* · `state character varying(8)`!* · `created_at timestamp(6) with time zone`!* · `expires_at timestamp(6) with time zone`! · `revoked_at timestamp(6) with time zone` · `revoked_reason character varying(16)` · `last_exchange_at timestamp(6) with time zone`
- FK: (decision_id) → `agent_auth.decision`(decision_id)

**call_log** (표, 추정 338행)
- 칸: `id bigint`🔑!* · `source character varying(8)`! · `source_seq bigint` · `slot character varying(8)`! · `service character varying(16)`! · `peer character varying(16)` · `at timestamp(6) with time zone`! · `person_id integer` · `principal_kind character varying(8)`!* · `diagnostic boolean`!* · `conn_ref character varying(64)` · `client_kind character varying(24)` · `tool character varying(40)` · `action character varying(16)` · `contract character varying(200)` · `target_ref character varying(64)` · `status smallint` · `code character varying(48)`! · `ms integer`! · `request_id character varying(100)`! · `self_session character varying(64)` · `self_model character varying(64)` · `recorded_at timestamp(6) with time zone`!*

**decision** (표, 추정 0행)
- 칸: `decision_id uuid`🔑! · `slot character varying(8)`! · `service character varying(16)`! · `pending_id character varying(128)`! · `request_hash character(64)`! · `decision character varying(8)`! · `person_id integer`! · `legacy_seq integer` · `client_id character varying(512)`! · `client_kind character varying(24)`! · `resource character varying(512)`! · `requested_scopes character varying(16)[]` · `granted_scopes character varying(16)[]` · `password_recheck_id uuid` · `decided_at timestamp(6) with time zone`!*

**jti** (표, 추정 0행)
- 칸: `slot character varying(8)`🔑! · `issuer character varying(200)`🔑! · `jti character varying(200)`🔑! · `expires_at timestamp(6) with time zone`!

**outbox** (표, 추정 0행)
- 칸: `event_id uuid`🔑! · `slot character varying(8)`! · `service character varying(16)`! · `kind character varying(16)`! · `grant_id uuid` · `epoch integer` · `decision_id uuid` · `decision_value character varying(8)` · `body jsonb`! · `body_hash character(64)`! · `created_at timestamp(6) with time zone`!* · `attempts integer`!* · `next_at timestamp(6) with time zone`!* · `delivered_at timestamp(6) with time zone` · `last_error character varying(200)`
- FK: (decision_id) → `agent_auth.decision`(decision_id); (grant_id) → `agent_auth.agent_grant`(grant_id)

**password_recheck** (표, 추정 0행)
- 칸: `recheck_id uuid`🔑! · `slot character varying(8)`! · `person_id integer`! · `service character varying(16)`! · `pending_id character varying(128)`! · `scope character varying(16)`! · `created_at timestamp(6) with time zone`!* · `expires_at timestamp(6) with time zone`! · `consumed_at timestamp(6) with time zone`

**unmask_use** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `slot character varying(8)`! · `service character varying(16)`! · `contract character varying(40)`! · `request_id character varying(100)`! · `person_id integer`! · `grant_id uuid`! · `grant_epoch integer`! · `client_kind character varying(24)`! · `locked_rows integer`! · `used_at timestamp(6) with time zone`!*

### `classroom` — 교육 운영

수업 실행 원장: 교안 부여, 교실(강사 × 학교·반 × 하루, 입장 번호·교실 학생), 수업 한 번, 참가자, 회차, 제출, 산출물, 웹 생성 기록(make-web), 사건, 금칙어 거절 원문(1년 뒤 원문만 지움, 열람 개발·운영만), 입장 실패 IP 창 건수(해시, 90일), 소켓 연결 기록(기기·화면 뒤로 포함, 90일)

**artifact** (표, 추정 475행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `round_id bigint` · `participant_id bigint`! · `page_id character varying(64)`! · `interaction_id character varying(64)`! · `kind character varying(8)`! · `storage_key character varying(200)`! · `mime character varying(64)` · `bytes integer` · `sha256 character(64)` · `status character varying(10)`!* · `visibility character varying(8)`!* · `created_at timestamp(6) with time zone`!* · `deleted_at timestamp(6) with time zone`
- FK: (run_id) → `classroom.class_run`(id); (run_id, participant_id) → `classroom.participant`(run_id, id); (run_id, round_id) → `classroom.round`(run_id, id)

**class_grant** (표, 추정 77행)
- 칸: `id bigint`🔑!* · `grantee_person_id integer`! · `lesson_id character varying(64)`! · `pinned_version_id bigint` · `valid_from timestamp(6) with time zone`! · `valid_to timestamp(6) with time zone` · `source_domain character varying(32)`! · `source_ref character varying(128)` · `source_slot character varying(32)` · `source_revision bigint` · `source_snapshot jsonb` · `replaces_grant_id bigint` · `request_id uuid` · `granted_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone` · `revoked_by_person_id integer` · `revoke_reason character varying(200)`
- FK: (granted_by_person_id) → `iam.FNJ_IAM_person`(person_id); (grantee_person_id) → `iam.FNJ_IAM_person`(person_id); (replaces_grant_id) → `classroom.class_grant`(id); (revoked_by_person_id) → `iam.FNJ_IAM_person`(person_id)

**class_room** (표, 추정 32행)
- 칸: `id bigint`🔑!* · `host_person_id integer`! · `service_date date`! · `label character varying(60)`! · `source_domain character varying(32)` · `source_ref character varying(128)` · `source_snapshot jsonb` · `state character varying(8)`!* · `state_rev integer`!* · `current_run_id bigint` · `join_code character varying(8)` · `join_code_expires_at timestamp(6) with time zone` · `max_members smallint`!* · `consent_notice_ver character varying(32)`! · `opened_at timestamp(6) with time zone`!* · `closed_at timestamp(6) with time zone` · `closed_by character varying(8)`
- FK: (current_run_id) → `classroom.class_run`(id); (host_person_id) → `iam.FNJ_IAM_person`(person_id)

**class_run** (표, 추정 64행)
- 칸: `id bigint`🔑!* · `grant_id bigint` · `host_person_id integer`! · `lesson_id character varying(64)`! · `lesson_version_id bigint`! · `lesson_version_no integer`! · `publication jsonb`! · `publication_sha256 character(64)`! · `schema_ver smallint`! · `renderer_contract smallint`! · `interaction_contract smallint`! · `state character varying(8)`!* · `state_rev integer`!* · `controller_epoch integer`!* · `label character varying(100)`! · `source_snapshot jsonb` · `join_code character varying(8)` · `join_code_expires_at timestamp(6) with time zone` · `max_participants smallint`!* · `page_id character varying(64)` · `share boolean`!* · `lock boolean`!* · `timer_ends_at timestamp(6) with time zone` · `consent_notice_ver character varying(32)`! · `retain_until timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `started_at timestamp(6) with time zone` · `ended_at timestamp(6) with time zone` · `summary jsonb` · `purged_at timestamp(6) with time zone` · `stage jsonb`!* · `room_id bigint`
- FK: (grant_id) → `classroom.class_grant`(id); (host_person_id) → `iam.FNJ_IAM_person`(person_id); (room_id) → `classroom.class_room`(id)

**conn_log** (표, 추정 713행)
- 칸: `id bigint`🔑!* · `scope character varying(4)`! · `run_id bigint` · `room_id bigint` · `kind character varying(6)`! · `actor character varying(8)`! · `participant_id bigint` · `member_id bigint` · `person_id integer` · `sock_id character varying(32)` · `at timestamp(6) with time zone`!* · `reason character varying(24)` · `code character varying(48)` · `up_s integer` · `rate_hits integer` · `bg_n integer` · `bg_at jsonb` · `app character varying(12)` · `app_ver character varying(24)` · `model character varying(48)` · `screen character varying(16)` · `retain_until timestamp(6) with time zone`!
- FK: (room_id) → `classroom.class_room`(id); (run_id) → `classroom.class_run`(id)

**event** (표, 추정 6,545행)
- 칸: `id bigint`🔑!* · `event_schema smallint`!* · `run_id bigint`! · `at timestamp(6) with time zone`!* · `actor character varying(8)`! · `actor_person_id integer` · `participant_id bigint` · `type character varying(32)`! · `lesson_version_id bigint`! · `page_id character varying(64)` · `interaction_id character varying(64)` · `round_id bigint` · `request_id uuid` · `state_rev integer` · `data jsonb`!* · `act_event_id bigint`
- FK: (actor_person_id) → `iam.FNJ_IAM_person`(person_id); (run_id) → `classroom.class_run`(id); (run_id, participant_id) → `classroom.participant`(run_id, id); (run_id, round_id) → `classroom.round`(run_id, id)

**filter_hit** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `participant_id bigint`! · `round_id bigint` · `at timestamp(6) with time zone`!* · `place character varying(16)`! · `rule character varying(32)`! · `text character varying(500)` · `text_len smallint`! · `retain_until timestamp(6) with time zone`! · `text_purged_at timestamp(6) with time zone` · `request_id uuid` · `event_id bigint`
- FK: (run_id) → `classroom.class_run`(id); (run_id, participant_id) → `classroom.participant`(run_id, id)

**gen** (표, 추정 260행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `participant_id bigint` · `host_person_id integer` · `round_id bigint` · `page_id character varying(64)` · `interaction_id character varying(64)` · `prompt text`! · `html text` · `description text` · `status character varying(10)`!* · `job_id character varying(64)`! · `model character varying(64)`! · `in_tokens integer` · `out_tokens integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (run_id, participant_id) → `classroom.participant`(run_id, id); (run_id, round_id) → `classroom.round`(run_id, id); (run_id) → `classroom.class_run`(id)

**join_window** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `window_start timestamp(6) with time zone`! · `ip_hash character varying(16)`! · `fails integer`!* · `rate_limited integer`!* · `updated_at timestamp(6) with time zone`!*

**participant** (표, 추정 443행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `kind character varying(8)`!* · `display_name character varying(40)` · `display_suffix smallint`!* · `roster_ref character varying(64)` · `token_hash character(64)` · `token_generation integer`!* · `token_expires_at timestamp(6) with time zone`! · `token_revoked_at timestamp(6) with time zone` · `consent_notice_ver character varying(32)`! · `consent_at timestamp(6) with time zone`! · `status character varying(8)`!* · `joined_at timestamp(6) with time zone`!* · `last_seen_at timestamp(6) with time zone` · `purged_at timestamp(6) with time zone` · `day_key character(64)` · `left_by character varying(8)` · `member_id bigint`
- FK: (member_id) → `classroom.room_member`(id); (run_id) → `classroom.class_run`(id)

**request** (표, 추정 6,054행)
- 칸: `id bigint`🔑!* · `scope character varying(64)`! · `actor_key character varying(80)`! · `request_id uuid`! · `action character varying(32)`! · `body_hash character(64)`! · `http_status smallint`! · `result jsonb`! · `run_id bigint` · `created_at timestamp(6) with time zone`!*

**room_event** (표, 추정 582행)
- 칸: `id bigint`🔑!* · `event_schema smallint`!* · `room_id bigint`! · `at timestamp(6) with time zone`!* · `actor character varying(8)`! · `actor_person_id integer` · `member_id bigint` · `type character varying(32)`! · `run_id bigint` · `request_id uuid` · `state_rev integer` · `data jsonb`!*
- FK: (room_id, member_id) → `classroom.room_member`(room_id, id); (actor_person_id) → `iam.FNJ_IAM_person`(person_id); (room_id) → `classroom.class_room`(id)

**room_member** (표, 추정 250행)
- 칸: `id bigint`🔑!* · `room_id bigint`! · `display_name character varying(40)` · `display_suffix smallint`!* · `day_key character(64)` · `token_hash character(64)` · `token_generation integer`!* · `token_expires_at timestamp(6) with time zone`! · `token_revoked_at timestamp(6) with time zone` · `consent_notice_ver character varying(32)`! · `consent_at timestamp(6) with time zone`! · `status character varying(8)`!* · `left_by character varying(8)` · `joined_via character varying(4)`! · `joined_at timestamp(6) with time zone`!* · `last_seen_at timestamp(6) with time zone` · `purged_at timestamp(6) with time zone`
- FK: (room_id) → `classroom.class_room`(id)

**round** (표, 추정 190행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `page_id character varying(64)`! · `interaction_id character varying(64)`! · `interaction_type character varying(16)`! · `round_no integer`! · `policy jsonb`! · `opened_at timestamp(6) with time zone`!* · `closed_at timestamp(6) with time zone` · `feedback_released_at timestamp(6) with time zone`
- FK: (run_id) → `classroom.class_run`(id)

**submission** (표, 추정 2,325행)
- 칸: `id bigint`🔑!* · `run_id bigint`! · `round_id bigint`! · `participant_id bigint`! · `entry_no integer`! · `mode character varying(8)`! · `page_id character varying(64)`! · `interaction_id character varying(64)`! · `payload jsonb` · `graded jsonb` · `state character varying(10)`!* · `request_id uuid`! · `created_at timestamp(6) with time zone`!* · `withdrawn_at timestamp(6) with time zone` · `purged_at timestamp(6) with time zone`
- FK: (run_id, participant_id) → `classroom.participant`(run_id, id); (run_id, round_id) → `classroom.round`(run_id, id); (run_id) → `classroom.class_run`(id)

### `consult` — 독립 서비스

채널톡 상담 브리지: 상담 유형, 세션, 고객 연결, 요약 작업, 명령 로그

**FNJ_CST_command_log** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `session_id bigint` · `mm_post_id character varying(26)`! · `actor character varying(64)`! · `command character varying(32)`! · `args text` · `result character varying(16)`! · `detail text` · `created_at timestamp(3) without time zone`!*
- FK: (session_id) → `consult.FNJ_CST_session`(id)

**FNJ_CST_customer_link** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `ct_user_id character varying(40)`! · `erp_type character varying(16)`! · `erp_key_type character varying(32)`! · `erp_key_value character varying(64)`! · `phone_norm character varying(20)` · `matched_by character varying(16)`! · `confidence smallint`!* · `verified_at timestamp(3) without time zone`

**FNJ_CST_program** (표, 추정 0행)
- 칸: `code character varying(32)`🔑! · `label character varying(64)`! · `mm_channel_id character varying(26)`! · `is_default boolean`!* · `active boolean`!* · `sort_order integer`!* · `greeting text`

**FNJ_CST_session** (표, 추정 86행)
- 칸: `id bigint`🔑!* · `user_chat_id character varying(40)`! · `ct_user_id character varying(40)`! · `program_code character varying(32)` · `status character varying(16)`! · `mm_channel_id character varying(26)` · `mm_root_id character varying(26)` · `source character varying(16)`!* · `opened_at timestamp(3) without time zone`! · `classified_at timestamp(3) without time zone` · `closed_at timestamp(3) without time zone` · `closed_by character varying(16)` · `last_msg_at timestamp(3) without time zone` · `escalated_at timestamp(3) without time zone` · `first_agent_at timestamp(3) without time zone` · `last_agent_at timestamp(3) without time zone` · `extracted jsonb` · `summary text` · `last_agent_name character varying(64)` · `slot character varying(8)`
- FK: (program_code) → `consult.FNJ_CST_program`(code)

**FNJ_CST_summary_job** (표, 추정 84행)
- 칸: `id bigint`🔑!* · `session_id bigint`! · `status character varying(16)`!* · `retry_count integer`!* · `started_at timestamp(3) without time zone` · `finished_at timestamp(3) without time zone` · `detail text` · `created_at timestamp(3) without time zone`!* · `progress_post_id character varying(26)`
- FK: (session_id) → `consult.FNJ_CST_session`(id)

**_prisma_migrations** (표, 추정 0행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

### `dxcheck` — 교육 운영

외부 이벤트 명단 스냅샷, 예약·즉시 실행 의도, 실행권, 시도 및 대상별 결과

**FNJ_DXCHECK_event_claim** (표, 추정 0행)
- 칸: `slot text`🔑! · `event_uuid uuid`🔑! · `owner text`! · `generation bigint`! · `lease_until timestamp(6) with time zone`! · `holder_kind text`! · `acquired_at timestamp(6) with time zone`!

**FNJ_DXCHECK_roster** (표, 추정 0행)
- 칸: `id uuid`🔑! · `event_uuid uuid`! · `event_id integer`! · `event_name text` · `source jsonb` · `targets jsonb` · `purged_at timestamp(6) with time zone` · `created_by_person_id integer`! · `created_at timestamp(6) with time zone`!*
- FK: (created_by_person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_DXCHECK_run** (표, 추정 0행)
- 칸: `id uuid`🔑! · `schedule_id uuid`! · `claim_generation bigint`! · `started_at timestamp(6) with time zone`!* · `finished_at timestamp(6) with time zone` · `outcome text` · `summary jsonb` · `notified_at timestamp(6) with time zone`
- FK: (schedule_id) → `dxcheck.FNJ_DXCHECK_schedule`(id)

**FNJ_DXCHECK_schedule** (표, 추정 0행)
- 칸: `id uuid`🔑! · `roster_id uuid`! · `slot text`! · `kind text`! · `mode text`! · `run_at timestamp(6) with time zone`! · `status text`!* · `version integer`!* · `idempotency_key uuid`! · `created_by_person_id integer`! · `cancelled_by_person_id integer` · `cancelled_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!
- FK: (cancelled_by_person_id) → `iam.FNJ_IAM_person`(person_id); (created_by_person_id) → `iam.FNJ_IAM_person`(person_id); (roster_id) → `dxcheck.FNJ_DXCHECK_roster`(id)

**FNJ_DXCHECK_target_attempt** (표, 추정 0행)
- 칸: `id uuid`🔑! · `schedule_id uuid`! · `target_id uuid`! · `display jsonb` · `state text`!* · `claim_generation bigint`! · `excluded_reason text` · `sent_at timestamp(6) with time zone` · `resolved_at timestamp(6) with time zone` · `resolution text`!*
- FK: (schedule_id) → `dxcheck.FNJ_DXCHECK_schedule`(id)

### `edu` — 독립 서비스

교육용 계정 지급(수강생 본인 확인 뒤 계정·인증서 열람)

enum: `account_kind`(student, tp, instructor, spare); `account_status`(active, pending); `verify_mode`(name_phone4, school_name)

**FNJ_EDU_access_log** (표, 추정 915행)
- 칸: `id bigint`🔑!* · `account_id integer`! · `action character varying(16)`! · `ip character varying(64)` · `at timestamp(6) with time zone`!*
- FK: (account_id) → `edu.FNJ_EDU_account`(id)

**FNJ_EDU_account** (표, 추정 88행)
- 칸: `id integer`🔑!* · `cohort_id integer`! · `kind edu.account_kind`! · `name character varying(60)`! · `name_key character varying(60)`! · `phone_last4 character(4)` · `phone_hash character varying(64)` · `login_email character varying(200)` · `password_sealed text` · `webmail_url character varying(300)` · `webmail_email character varying(200)` · `webmail_password_sealed text` · `period_from date` · `period_to date` · `license_label character varying(60)` · `pdf_filename character varying(200)` · `pdf_nas_path character varying(400)` · `pdf_sha256 character(64)` · `status edu.account_status`! · `reveal_count integer`!* · `pdf_count integer`!* · `first_viewed_at timestamp(6) with time zone` · `last_viewed_at timestamp(6) with time zone` · `fail_count integer`!* · `locked_until timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`! · `api_key_sealed text` · `api_key_updated_at timestamp(6) with time zone` · `school_code character varying(10)` · `school_name character varying(200)`
- FK: (cohort_id) → `edu.FNJ_EDU_cohort`(id)

**FNJ_EDU_cohort** (표, 추정 0행)
- 칸: `id integer`🔑!* · `code character varying(16)`! · `program_name character varying(200)`! · `course_name character varying(200)`! · `qr_token character varying(64)`! · `accent character varying(16)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`! · `verify_mode edu.verify_mode`!* · `service character varying(16)`!*

**_prisma_migrations** (표, 추정 0행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

### `eduops` — 교육 운영

교육 운영: 사업·과정·수업·일차(일차의 메모·차량과 변경 이력 포함)·차시(차시의 교안·비목 포함), 직배정, 파견·물류, 정산 추가분·잠금, 일정, 교안 부여 맞출 일

**FNJ_EDU_calendar_entry** (표, 추정 705행)
- 칸: `id integer`🔑!* · `project_id integer` · `kind character varying(20)`! · `title character varying(100)`! · `entry_date date`! · `start_time time(0) without time zone` · `end_time time(0) without time zone` · `place character varying(200)` · `memo text` · `staff_person_ids integer[]`* · `calendar_event_id character varying(128)` · `db_state character varying(1)`!* · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `updated_by_person_id integer` · `calendar_prefix character varying(20)` · `no_staff boolean`!* · `vehicle character varying(50)` · `group_id integer` · `group_seq integer`
- FK: (group_id) → `eduops.FNJ_EDU_calendar_group`(id); (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_calendar_entry_history** (표, 추정 687행)
- 칸: `id integer`🔑!* · `entry_id integer`! · `action character varying(10)`! · `changes jsonb` · `actor_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (entry_id) → `eduops.FNJ_EDU_calendar_entry`(id)

**FNJ_EDU_calendar_group** (표, 추정 0행)
- 칸: `id integer`🔑!* · `project_id integer`! · `kind character varying(20)`! · `title character varying(100)`! · `place character varying(200)` · `memo text` · `db_state character varying(1)`!* · `created_by_person_id integer` · `updated_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`
- FK: (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_calendar_group_history** (표, 추정 0행)
- 칸: `id integer`🔑!* · `group_id integer`! · `action character varying(12)`! · `entry_id integer` · `changes jsonb` · `actor_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (group_id) → `eduops.FNJ_EDU_calendar_group`(id)

**FNJ_EDU_class** (표, 추정 379행)
- 칸: `id integer`🔑!* · `project_id integer`! · `course_id integer` · `status character varying(12)`!* · `intake_source character varying(10)` · `intake_row_key character varying(128)` · `intake_payload json` · `wish_dates character varying(255)` · `received_at timestamp(6) with time zone` · `pre_form_state character varying(20)` · `decided_at timestamp(6) with time zone` · `decide_memo character varying(255)` · `module_type character varying(20)` · `total_sessions_override integer` · `main_delivery_mode character varying(20)` · `assist_delivery_mode character varying(20)` · `term_label character varying(50)` · `institution_id integer` · `contact_id integer` · `school_name character varying(100)`! · `school_level character varying(20)` · `address character varying(255)` · `address_detail character varying(255)` · `region character varying(30)` · `is_low_participation boolean`!* · `manager_name character varying(50)` · `manager_phone character varying(30)` · `manager_email character varying(100)` · `edu_type character varying(50)` · `category1 character varying(50)` · `category2 character varying(50)` · `grade character varying(30)` · `class_count integer` · `student_count integer` · `place character varying(100)` · `parking_available boolean` · `parking_note character varying(255)` · `rate_main integer` · `rate_assist integer` · `split_days integer`!* · `memo text` · `is_remote boolean`!* · `needs_snack boolean`!* · `snack_send_date date` · `needs_official_doc boolean`!* · `official_doc_method character varying(50)` · `official_doc_show_rate boolean` · `mm_root_post_id character varying(64)` · `mm_summary_post_id character varying(64)` · `mm_permalink character varying(255)` · `lms_url character varying(500)` · `mm_checklist_posts json` · `mm_intake_post_id character varying(64)` · `mm_intake_summary_post_id character varying(64)` · `mm_intake_permalink character varying(255)` · `sync_calendar character varying(10)` · `sync_mattermost character varying(10)` · `sync_sheet character varying(10)` · `sync_snack_sheet character varying(10)` · `sync_calendar_error character varying(255)` · `sync_mattermost_error character varying(255)` · `sync_sheet_error character varying(255)` · `sheet_check_needed boolean`!* · `canceled_at timestamp(6) with time zone` · `cancel_reason character varying(255)` · `db_state character varying(1)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `created_by_person_id integer` · `schedule_confirmed character varying(20)` · `class_mode character varying(20)` · `safety_manager character varying(50)` · `updated_by_person_id integer` · `post_form_state character varying(20)` · `class_label character varying(20)` · `dims json` · `register_key uuid` · `show_in_schedule boolean`
- FK: (course_id) → `eduops.FNJ_EDU_course`(id); (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_class_day** (표, 추정 762행)
- 칸: `id integer`🔑!* · `class_id integer`! · `day_no integer`! · `class_date date`! · `start_time time(0) without time zone` · `end_time time(0) without time zone` · `calendar_event_id character varying(128)` · `db_state character varying(1)`!* · `calendar_prefix character varying(20)` · `memo text` · `vehicle character varying(50)` · `no_staff boolean`!*
- FK: (class_id) → `eduops.FNJ_EDU_class`(id)

**FNJ_EDU_class_day_history** (표, 추정 0행)
- 칸: `id integer`🔑!* · `class_day_id integer`! · `changes jsonb`! · `actor_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (class_day_id) → `eduops.FNJ_EDU_class_day`(id)

**FNJ_EDU_class_dispatch** (표, 추정 0행)
- 칸: `id integer`🔑!* · `class_day_id integer`! · `staff_person_id integer`! · `staff_name character varying(50)` · `calendar_event_id character varying(128)` · `db_state character varying(1)`!*
- FK: (class_day_id) → `eduops.FNJ_EDU_class_day`(id); (staff_person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_EDU_class_lesson_sync** (표, 추정 5행)
- 칸: `class_id integer`🔑! · `rev bigint`!* · `synced_rev bigint`!* · `attempts integer`!* · `next_at timestamp(6) with time zone`!* · `last_error character varying(200)` · `updated_at timestamp(6) with time zone`!*
- FK: (class_id) → `eduops.FNJ_EDU_class`(id)

**FNJ_EDU_class_logistics** (표, 추정 0행)
- 칸: `id integer`🔑!* · `class_id integer`! · `kind character varying(10)`! · `method character varying(10)`! · `planned_date date` · `date_manual boolean`!* · `staff_person_id integer` · `staff_name character varying(50)` · `tracking_no character varying(40)` · `notified_at timestamp(6) with time zone` · `calendar_event_id character varying(128)` · `db_state character varying(1)`!* · `calendar_prefix character varying(20)`
- FK: (class_id) → `eduops.FNJ_EDU_class`(id); (staff_person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_EDU_class_session** (표, 추정 2,563행)
- 칸: `id integer`🔑!* · `class_day_id integer`! · `session_no integer`! · `main_person_id integer` · `main_teacher_name character varying(50)` · `assist_person_id integer` · `assist_teacher_name character varying(50)` · `main_rate integer` · `assist_rate integer` · `rate_note character varying(255)` · `db_state character varying(1)`!* · `title character varying(50)` · `start_time time(0) without time zone` · `end_time time(0) without time zone` · `assist_required boolean`!* · `course_id integer` · `group_label character varying(20)` · `lesson_public_id character varying(64)` · `pay_category character varying(20)`!*
- FK: (assist_person_id) → `iam.FNJ_IAM_person`(person_id); (class_day_id) → `eduops.FNJ_EDU_class_day`(id); (main_person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_EDU_course** (표, 추정 0행)
- 칸: `id integer`🔑!* · `project_id integer`! · `name character varying(100)`! · `total_sessions integer`!* · `target_type character varying(50)` · `required_equipment character varying(255)` · `db_state character varying(1)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `preset_sessions json` · `dims json`
- FK: (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_form_response** (표, 추정 203행)
- 칸: `id integer`🔑!* · `project_id integer`! · `form_kind character varying(10)`! · `response_key character varying(128)`! · `raw_class_seq character varying(64)` · `class_id integer` · `match_state character varying(12)`!* · `payload json` · `received_at timestamp(6) with time zone`!* · `matched_at timestamp(6) with time zone` · `matched_by_person_id integer`
- FK: (class_id) → `eduops.FNJ_EDU_class`(id); (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_holiday** (표, 추정 0행)
- 칸: `id integer`🔑!* · `holiday_date date`! · `name character varying(50)` · `year integer`!

**FNJ_EDU_institution_contact** (표, 추정 135행)
- 칸: `id integer`🔑!* · `institution_id integer`! · `name character varying(50)`! · `phone character varying(40)` · `email character varying(100)` · `memo character varying(255)` · `db_state character varying(1)`!* · `created_at timestamp(6) with time zone`! · `updated_at timestamp(6) with time zone`

**FNJ_EDU_project** (표, 추정 11행)
- 칸: `id integer`🔑!* · `program_id integer` · `code character varying(50)`! · `name character varying(100)`! · `icon_name character varying(50)` · `color character varying(20)` · `rate_main integer`!* · `rate_assist integer`!* · `withholding_rate numeric(4,2)`!* · `delivery_car_days integer`!* · `delivery_parcel_days integer`!* · `delivery_parcel_remote_days integer`!* · `pickup_days integer`!* · `mm_channel_id character varying(64)` · `mm_intake_channel_id character varying(64)` · `mm_checklist json` · `calendar_id character varying(128)` · `sheet_id character varying(128)` · `sheet_column_map json` · `intake_sheet_id character varying(128)` · `intake_column_map json` · `form_config json` · `ops_config json` · `snack_sheet_id character varying(128)` · `regions json` · `kpi_preset json` · `term_rules json` · `db_state character varying(1)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `created_by_person_id integer` · `enforce_total_sessions boolean`!* · `assist_default boolean`!* · `short_name character varying(20)` · `registry_entity_id character varying(80)`
- FK: (program_id) → `ins.FNJ_INS_program`(program_id)

**FNJ_EDU_settlement_extra** (표, 추정 0행)
- 칸: `id integer`🔑!* · `project_id integer`! · `ym character(7)`! · `person_id integer`! · `travel_fee integer`!* · `note character varying(255)` · `updated_by_person_id integer` · `updated_at timestamp(6) with time zone`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id); (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_settlement_lock** (표, 추정 0행)
- 칸: `id integer`🔑!* · `project_id integer`! · `ym character(7)`! · `total_amount integer`!* · `memo character varying(255)` · `locked_by_person_id integer` · `locked_at timestamp(6) with time zone`!
- FK: (project_id) → `eduops.FNJ_EDU_project`(id)

**FNJ_EDU_slide_feedback** (표, 추정 0행)
- 칸: `id integer`🔑!* · `program_type smallint`! · `course_id integer` · `slide_no integer`! · `slide_kind character varying(5)`!* · `class_id integer` · `person_id integer` · `teacher_seq integer` · `teacher_login_id character varying(64)`! · `teacher_name character varying(50)`! · `role character varying(10)` · `category character varying(1)` · `content text`! · `source character varying(16)`!* · `status character varying(10)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`
- FK: (class_id) → `eduops.FNJ_EDU_class`(id); (course_id) → `eduops.FNJ_EDU_course`(id)

**FNJ_EDU_staff** (표, 추정 0행)
- 칸: `person_id integer`🔑! · `name character varying(50)`! · `google_email character varying(100)` · `is_active boolean`!* · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_EDU_teacher_directory** (표, 추정 250행)
- 칸: `person_id integer`🔑! · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

### `fin` — 조직·결재·재무

지출 수단(법인카드), 카드 내역, 지출 항목과 묶음, 계정·용도, 출장, 환급 계좌 변경, MM 영수증 수집

**FNJ_FIN_account** (표, 추정 0행)
- 칸: `account_code character varying(32)`🔑! · `name character varying(40)`! · `needs_counterpart boolean`!* · `accounting_code character varying(20)` · `sort integer`!* · `active boolean`!*

**FNJ_FIN_bank_change** (표, 추정 0행)
- 칸: `bank_change_id integer`🔑!* · `doc_id integer`! · `person_id integer`! · `requested_by_person_id integer`! · `bank_code character(3)`! · `last4 character(4)`! · `account_no_enc text` · `holder_name_enc text` · `holder_match boolean` · `from_bank_account_id integer` · `reason character varying(500)`! · `state character varying(12)`!* · `applied_bank_account_id integer` · `applied_at timestamp(6) with time zone` · `discarded_at timestamp(6) with time zone` · `attempts integer`!* · `last_error character varying(255)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_FIN_card_issuer** (표, 추정 0행)
- 칸: `issuer_code character varying(16)`🔑! · `name character varying(32)`! · `theme character varying(16)`! · `sort integer`!* · `active boolean`!*

**FNJ_FIN_card_txn** (표, 추정 517행)
- 칸: `txn_id integer`🔑!* · `batch_id integer`! · `method_id integer` · `issuer_code character varying(16)`! · `card_last4 character(4)`! · `used_on date`! · `merchant character varying(120)`! · `usage_kind character varying(16)`! · `installment_months integer`!* · `amount_orig integer`! · `discount integer`!* · `amount_billed integer`! · `fee integer`!* · `fx_fee integer`!* · `billing_round integer` · `cancelled boolean`!* · `source_note character varying(200)` · `dedupe_key character(64)`! · `state character varying(16)`!* · `created_at timestamp(6) with time zone`!* · `cancel_of_txn_id integer` · `cancelled_amount integer`!* · `group_no character varying(16)` · `use_kind character varying(16)` · `occurrence_no integer`!* · `last_seen_batch_id integer` · `changed_at timestamp(6) with time zone` · `change_note jsonb` · `approval_no character varying(16)` · `amount_tentative boolean`!*
- FK: (batch_id) → `fin.FNJ_FIN_import_batch`(batch_id); (cancel_of_txn_id) → `fin.FNJ_FIN_card_txn`(txn_id); (method_id) → `fin.FNJ_FIN_payment_method`(method_id)

**FNJ_FIN_expense_bundle** (표, 추정 0행)
- 칸: `bundle_id integer`🔑!* · `method_id integer`! · `period_ym character(7)`! · `title character varying(100)`! · `purpose_code character varying(32)` · `account_code character varying(32)` · `evidence_type character varying(16)` · `note character varying(500)` · `counterpart character varying(200)` · `engagement_slug character varying(80)` · `budget_item character varying(60)` · `used_by_person_id integer` · `created_by_person_id integer`! · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (account_code) → `fin.FNJ_FIN_account`(account_code); (method_id) → `fin.FNJ_FIN_payment_method`(method_id); (purpose_code) → `fin.FNJ_FIN_purpose`(purpose_code)

**FNJ_FIN_expense_item** (표, 추정 266행)
- 칸: `item_id integer`🔑!* · `method_id integer`! · `period_ym character(7)`! · `txn_id integer` · `spent_on date`! · `merchant character varying(120)`! · `biz_no character varying(12)` · `amount_total integer`! · `amount_supply integer` · `amount_vat integer` · `amount_excluded integer`!* · `excluded_reason character varying(200)` · `purpose_code character varying(32)` · `account_code character varying(32)` · `evidence_type character varying(16)` · `engagement_slug character varying(80)` · `budget_item character varying(60)` · `counterpart character varying(200)` · `note character varying(500)` · `receipt_count integer`!* · `status character varying(16)`!* · `doc_id integer` · `carried_from_ym character(7)` · `source character varying(16)`! · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `used_by_person_id integer` · `user_entered jsonb` · `txn_missing_at timestamp(6) with time zone` · `matched_at timestamp(6) with time zone` · `deferred_to_ym character(7)` · `bundle_id integer`
- FK: (account_code) → `fin.FNJ_FIN_account`(account_code); (doc_id) → `wf.FNJ_WF_doc`(doc_id); (method_id) → `fin.FNJ_FIN_payment_method`(method_id); (purpose_code) → `fin.FNJ_FIN_purpose`(purpose_code); (txn_id) → `fin.FNJ_FIN_card_txn`(txn_id); (bundle_id, method_id, period_ym) → `fin.FNJ_FIN_expense_bundle`(bundle_id, method_id, period_ym)

**FNJ_FIN_import_batch** (표, 추정 0행)
- 칸: `batch_id integer`🔑!* · `source character varying(24)`! · `file_name character varying(200)`! · `file_sha256 character(64)`! · `sheet character varying(60)` · `uploaded_by_person_id integer`! · `rows_total integer`!* · `rows_new integer`!* · `rows_dup integer`!* · `rows_cancel integer`!* · `rows_unmatched_card integer`!* · `status character varying(16)`!* · `committed_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `target_ym character(7)` · `issuer_code character varying(16)` · `completes boolean`!* · `group_no character varying(16)` · `use_kind character varying(16)` · `rows_changed integer`!* · `rows_cancel_appeared integer`!* · `rows_same integer`!* · `rows_absent integer`!*

**FNJ_FIN_job_run** (표, 추정 26행)
- 칸: `job_run_id integer`🔑!* · `job character varying(32)`! · `period character varying(16)`! · `status character varying(16)`!* · `detail jsonb` · `started_at timestamp(6) with time zone`!* · `finished_at timestamp(6) with time zone`

**FNJ_FIN_mm_post** (표, 추정 142행)
- 칸: `mm_post_id integer`🔑!* · `post_id character varying(32)`! · `mm_thread_id integer`! · `state character varying(16)`! · `reason character varying(40)` · `author_mm_uid character varying(32)` · `author_person_id integer` · `input jsonb` · `target_item_id integer` · `claimed_by_run character varying(80)` · `claim_expires_at timestamp(6) with time zone` · `attempts smallint`!* · `post_create_at bigint` · `migrated_partial boolean`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- UNIQUE: (post_id)
- FK: (mm_thread_id) → `fin.FNJ_FIN_mm_thread`(mm_thread_id); (target_item_id) → `fin.FNJ_FIN_expense_item`(item_id)

**FNJ_FIN_mm_post_file** (표, 추정 108행)
- 칸: `mm_post_id integer`🔑! · `file_id character varying(32)`🔑! · `state character varying(16)`! · `attachment_id integer` · `bytes integer` · `attempts smallint`!*
- FK: (attachment_id) → `wf.FNJ_WF_attachment`(attachment_id); (mm_post_id) → `fin.FNJ_FIN_mm_post`(mm_post_id)

**FNJ_FIN_mm_thread** (표, 추정 19행)
- 칸: `mm_thread_id integer`🔑!* · `method_id integer`! · `channel_id character varying(32)`! · `root_post_id character varying(32)` · `state character varying(16)`!* · `claim_token character varying(80)` · `cursor_ms bigint`!* · `valid_from timestamp(6) with time zone`!* · `valid_to timestamp(6) with time zone` · `closed_reason character varying(32)` · `previous_thread_id integer` · `created_by integer` · `created_at timestamp(6) with time zone`!*
- UNIQUE: (root_post_id); (mm_thread_id, method_id)
- FK: (method_id) → `fin.FNJ_FIN_payment_method`(method_id); (previous_thread_id, method_id) → `fin.FNJ_FIN_mm_thread`(mm_thread_id, method_id)

**FNJ_FIN_no_use** (표, 추정 0행)
- 칸: `no_use_id integer`🔑!* · `method_id integer`! · `period_ym character(7)`! · `confirmed_by_person_id integer`! · `confirmed_at timestamp(6) with time zone`!* · `cleared_at timestamp(6) with time zone` · `cleared_reason character varying(16)` · `cleared_by_person_id integer`
- FK: (method_id) → `fin.FNJ_FIN_payment_method`(method_id)

**FNJ_FIN_payment_method** (표, 추정 35행)
- 칸: `method_id integer`🔑!* · `kind character varying(16)`! · `legal_entity_id integer`! · `issuer_code character varying(16)` · `last4 character(4)` · `alias character varying(60)`! · `theme character varying(16)` · `ownership character varying(16)`! · `engagement_slug character varying(80)` · `status character varying(16)`!* · `expires_ym character(7)` · `owner_person_id integer` · `bank_account_id integer` · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `card_kind character varying(16)` · `card_no_enc text` · `card_no_fp character(64)` · `recon_exempt boolean`!* · `recon_exempt_reason character varying(200)` · `prev_last4s character varying(4)[]`!*
- UNIQUE: (card_no_fp)
- FK: (issuer_code) → `fin.FNJ_FIN_card_issuer`(issuer_code); (legal_entity_id) → `org.FNJ_ORG_legal_entity`(legal_entity_id)

**FNJ_FIN_payment_method_member** (표, 추정 70행)
- 칸: `member_id integer`🔑!* · `method_id integer`! · `person_id integer`! · `role character varying(16)`! · `valid_from date`! · `valid_to date` · `created_at timestamp(6) with time zone`!*
- FK: (method_id) → `fin.FNJ_FIN_payment_method`(method_id)

**FNJ_FIN_payout_exclusion** (표, 추정 0행)
- 칸: `exclusion_id integer`🔑!* · `person_id integer`! · `reason character varying(100)`! · `created_at timestamp(6) with time zone`!* · `created_by_person_id integer`! · `released_at timestamp(6) with time zone` · `released_by_person_id integer`

**FNJ_FIN_person_no_use** (표, 추정 0행)
- 칸: `no_use_id integer`🔑!* · `person_id integer`! · `period_ym character(7)`! · `kind character varying(8)`! · `reported_at timestamp(6) with time zone`!* · `reported_by_person_id integer`! · `cancelled_at timestamp(6) with time zone` · `cancelled_by_person_id integer`

**FNJ_FIN_purpose** (표, 추정 0행)
- 칸: `purpose_code character varying(32)`🔑! · `name character varying(40)`! · `account_code character varying(32)`! · `keywords text[]`* · `sort integer`!* · `active boolean`!*
- FK: (account_code) → `fin.FNJ_FIN_account`(account_code)

**FNJ_FIN_setting** (표, 추정 18행)
- 칸: `key character varying(64)`🔑! · `value jsonb`! · `updated_by_person_id integer` · `updated_at timestamp(6) with time zone`!*

**FNJ_FIN_trip_item** (표, 추정 62행)
- 칸: `trip_item_id integer`🔑!* · `person_id integer`! · `period_ym character(7)`! · `started_on date`! · `ended_on date`! · `engagement_slug character varying(80)` · `input jsonb`! · `calc jsonb`! · `total_paid integer`! · `doc_id integer` · `version integer`!* · `created_by integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

### `hr` — 조직·결재·재무

근태, 휴가, 야근, 월 마감, 조정, 공휴일, 비상연락처, 근태·휴가 수정 이력(attendance_audit, append-only, 근태 쓰기와 같은 hr 트랜잭션)

**FNJ_HR_adjustment** (표, 추정 0행)
- 칸: `adjustment_id integer`🔑!* · `overtime_id integer`! · `origin_month_close_item_id integer`! · `applied_ym character varying(7)`! · `previous_minutes integer`! · `new_minutes integer`! · `delta_minutes integer`! · `reason character varying(500)`! · `doc_id integer` · `created_at timestamp(6) with time zone`!* · `calc jsonb` · `month_close_id integer` · `previous_adjustment_id integer` · `revision integer`
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id); (month_close_id) → `hr.FNJ_HR_month_close`(month_close_id); (origin_month_close_item_id) → `hr.FNJ_HR_month_close_item`(month_close_item_id); (overtime_id) → `hr.FNJ_HR_overtime`(overtime_id); (previous_adjustment_id) → `hr.FNJ_HR_adjustment`(adjustment_id); (doc_id, revision) → `wf.FNJ_WF_doc_revision`(doc_id, revision)

**FNJ_HR_attendance** (표, 추정 54,196행)
- 칸: `id bigint`🔑!* · `org character varying(16)`! · `user_seq integer`! · `user_name character varying(64)` · `state character varying(8)`! · `latitude double precision` · `longitude double precision` · `location character varying(255)` · `ip character varying(64)` · `platform character varying(32)` · `device_name character varying(64)` · `created_by character varying(32)` · `logged_at timestamp(6) with time zone`! · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`! · `source_table character varying(64)` · `legacy_seq integer` · `updated_by character varying(32)`

**FNJ_HR_attendance_audit** (표, 추정 0행)
- 칸: `audit_id bigint`🔑!* · `entity character varying(16)`! · `entity_id bigint`! · `action character varying(16)`! · `org character varying(16)`! · `target_seq integer`! · `actor_seq integer`! · `before jsonb` · `after jsonb` · `source character varying(24)`!* · `occurred_at timestamp(6) with time zone`!*

**FNJ_HR_emergency_contact** (표, 추정 0행)
- 칸: `contact_id integer`🔑!* · `person_id integer`! · `name character varying(50)`! · `relation character varying(20)` · `phone_normalized character varying(20)`! · `updated_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*

**FNJ_HR_holiday** (표, 추정 0행)
- 칸: `holiday_id integer`🔑!* · `year integer`! · `version integer`!* · `date date`! · `name character varying(64)`! · `kind character varying(16)`!* · `created_at timestamp(6) with time zone`!*

**FNJ_HR_month_close** (표, 추정 0행)
- 칸: `month_close_id integer`🔑!* · `site_id integer`! · `ym character varying(7)`! · `round integer`!* · `state character varying(16)`!* · `export_id character varying(64)` · `export_sha256 character varying(64)` · `confirmed_by_person_id integer` · `confirmed_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!*
- FK: (site_id) → `org.FNJ_ORG_site`(site_id)

**FNJ_HR_month_close_item** (표, 추정 0행)
- 칸: `month_close_item_id integer`🔑!* · `month_close_id integer`! · `overtime_id integer`! · `doc_id integer`! · `revision integer`! · `recognized_minutes integer`! · `calc jsonb`!
- FK: (month_close_id) → `hr.FNJ_HR_month_close`(month_close_id); (overtime_id) → `hr.FNJ_HR_overtime`(overtime_id); (doc_id, revision) → `wf.FNJ_WF_doc_revision`(doc_id, revision)

**FNJ_HR_overtime** (표, 추정 0행)
- 칸: `overtime_id integer`🔑!* · `site_id integer`! · `subject_person_id integer`! · `subject_employment_id integer`! · `pre_doc_id integer` · `pre_revision integer` · `report_doc_id integer` · `report_revision integer` · `plan_start_at timestamp(6) with time zone` · `plan_end_at timestamp(6) with time zone` · `actual_start_at timestamp(6) with time zone` · `actual_end_at timestamp(6) with time zone` · `attributed_date date`! · `iso_week character varying(8)`! · `period_ym character varying(7)`! · `day_kind character varying(16)`! · `requested_at timestamp(6) with time zone`! · `pre_deadline_at timestamp(6) with time zone` · `request_timing character varying(16)`! · `status character varying(16)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (pre_doc_id) → `wf.FNJ_WF_doc`(doc_id); (report_doc_id) → `wf.FNJ_WF_doc`(doc_id); (site_id) → `org.FNJ_ORG_site`(site_id); (subject_employment_id) → `org.FNJ_ORG_employment`(employment_id); (pre_doc_id, pre_revision) → `wf.FNJ_WF_doc_revision`(doc_id, revision); (report_doc_id, report_revision) → `wf.FNJ_WF_doc_revision`(doc_id, revision)

**FNJ_HR_sync_intent** (표, 추정 17행)
- 칸: `sync_intent_id bigint`🔑!* · `kind character varying(32)`! · `person_id integer`! · `employment_change_id integer` · `desired jsonb`! · `not_before timestamp(6) with time zone`!* · `status character varying(32)`!* · `attempts integer`!* · `last_error character varying(500)` · `next_at timestamp(6) with time zone`!* · `created_at timestamp(6) with time zone`!* · `done_at timestamp(6) with time zone`

**FNJ_HR_vacation** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `org character varying(16)`! · `user_seq integer`! · `user_name character varying(64)` · `user_department character varying(64)` · `user_department_detail character varying(64)` · `memo character varying(500)` · `vacation_type character varying(32)` · `vacation_type_name character varying(64)` · `start_at character varying(32)` · `start_date character varying(16)` · `end_at character varying(32)` · `end_date character varying(16)` · `width numeric(5,2)` · `half character varying(16)` · `state character varying(16)`!* · `confirm character varying(16)` · `confirm_name character varying(64)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`! · `source_table character varying(64)` · `legacy_seq integer`

**FNJ_HR_vacation_type** (표, 추정 0행)
- 칸: `id integer`🔑!* · `org character varying(16)`! · `type_number integer`!* · `type character varying(32)`! · `name character varying(64)`! · `size double precision`!* · `descript character varying(255)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`! · `legacy_seq integer`

**_prisma_migrations** (표, 추정 48행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

### `iam` — 사람·권한

사람, 로그인 계정, 전사 역할 부여, 레거시 seq 다리, 외부 서비스 연결, ERP 로그인 세션(2026-11-21 #63, 현재 상태·최종 폐기 증거), 프로필 사진(2026-12-11 아바타 1차, 지금 사진 하나, 본체는 R2 비공개 버킷)

enum: `account_provider`(local, kakao, mattermost); `account_status`(active, locked); `connector_provider`(google, gitlab); `connector_status`(pending, active, error, revoked); `merge_source`(auto-phone, manual-review, signup); `person_status`(active, inactive); `scope_type`(global, team, program, site, org_unit)

**FNJ_IAM_account** (표, 추정 1,575행)
- 칸: `account_id integer`🔑!* · `person_id integer`! · `provider iam.account_provider`! · `provider_uid character varying(190)`! · `password_hash character varying(255)` · `status iam.account_status`!* · `last_login_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_compliance_item** (표, 추정 0행)
- 칸: `item_code character varying(32)`🔑! · `label character varying(80)`! · `applies_to character varying(32)`! · `active boolean`!* · `created_at timestamp(6) with time zone`!*

**FNJ_IAM_compliance_record** (표, 추정 0행)
- 칸: `compliance_record_id bigint`🔑!* · `person_id integer`! · `item_code character varying(32)`! · `status character varying(16)`! · `evidence_ref character varying(64)` · `decided_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (item_code) → `iam.FNJ_IAM_compliance_item`(item_code)

**FNJ_IAM_connector** (표, 추정 11행)
- 칸: `connector_id integer`🔑!* · `person_id integer`! · `provider iam.connector_provider`! · `external_account character varying(190)`! · `scopes character varying(500)`! · `access_token_enc text`! · `refresh_token_enc text` · `access_expires_at timestamp(6) with time zone` · `status iam.connector_status`!* · `last_error character varying(200)` · `last_used_at timestamp(6) with time zone` · `linked_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone` · `confirm_hash character(64)` · `confirm_expires_at timestamp(6) with time zone` · `updated_at timestamp(6) with time zone` · `generation integer`!* · `account_key character varying(190)` · `pending_account character varying(190)` · `pending_account_key character varying(190)` · `pending_scopes character varying(500)` · `pending_access_enc text` · `pending_refresh_enc text` · `pending_expires_at timestamp(6) with time zone` · `refresh_lock_until timestamp(6) with time zone` · `revoking_until timestamp(6) with time zone` · `refresh_lock_token character varying(40)`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_grant_event** (표, 추정 1,087행)
- 칸: `grant_event_id bigint`🔑!* · `grant_id integer`! · `person_id integer`! · `role character varying(40)`! · `scope_type character varying(16)`! · `scope_id integer`! · `action character varying(16)`! · `actor_person_id integer` · `reason character varying(200)` · `request_id character varying(64)` · `created_at timestamp(6) with time zone`!*
- FK: (grant_id) → `iam.FNJ_IAM_role_grant`(grant_id)

**FNJ_IAM_link_request** (표, 추정 0행)
- 칸: `request_id integer`🔑!* · `person_id integer`! · `provider iam.account_provider`! · `provider_uid character varying(190)`! · `token_hash character(64)`! · `expires_at timestamp(6) with time zone`! · `consumed_at timestamp(6) with time zone` · `cancelled_at timestamp(6) with time zone` · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_person** (표, 추정 1,554행)
- 칸: `person_id integer`🔑!* · `phone_normalized character varying(20)` · `name character varying(100)`! · `email character varying(190)` · `birth_date character varying(20)` · `type_code character varying(30)`! · `status iam.person_status`!* · `phone_verified_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`
- FK: (type_code) → `iam.FNJ_IAM_person_type`(code)

**FNJ_IAM_person_avatar** (표, 추정 0행)
- 칸: `person_id integer`🔑! · `content_hash character varying(64)`! · `width integer`! · `updated_at timestamp(6) with time zone`!* · `hidden_since timestamp(6) with time zone`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_person_type** (표, 추정 3행)
- 칸: `code character varying(30)`🔑! · `label character varying(50)`! · `is_active boolean`!* · `created_at timestamp(6) with time zone`!*

**FNJ_IAM_phone_verification** (표, 추정 5행)
- 칸: `id integer`🔑!* · `phone_normalized character varying(20)`! · `purpose character varying(20)`!* · `code_hash character varying(255)`! · `expires_at timestamp(6) with time zone`! · `used boolean`!* · `attempt_count integer`!* · `created_at timestamp(6) with time zone`!*

**FNJ_IAM_role_grant** (표, 추정 1,130행)
- 칸: `grant_id integer`🔑!* · `person_id integer`! · `scope_type iam.scope_type`! · `scope_id integer`!* · `role character varying(30)`! · `granted_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone` · `revoked_by_person_id integer`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_session** (표, 추정 147행)
- 칸: `session_id uuid`🔑! · `person_id integer`! · `legacy_seq integer`! · `persistent boolean`! · `refresh_gen integer`!* · `refresh_hash bytea`! · `prev_refresh_hash bytea` · `rotated_at timestamp(6) with time zone` · `current_used_at timestamp(6) with time zone` · `cred_fp bytea`! · `created_at timestamp(6) with time zone`!* · `last_used_at timestamp(6) with time zone`! · `idle_expires_at timestamp(6) with time zone`! · `expires_at timestamp(6) with time zone`! · `revoked_at timestamp(6) with time zone` · `revoke_reason character varying(32)` · `revoked_by_person_id integer` · `auth_method character varying(16)`! · `ua character varying(256)` · `ip character varying(45)` · `geo_country character varying(2)` · `geo_region character varying(64)` · `geo_city character varying(64)` · `geo_asn_org character varying(128)`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id); (revoked_by_person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_signature** (표, 추정 0행)
- 칸: `signature_id integer`🔑!* · `person_id integer`! · `version integer`! · `sha256 character(64)`! · `nas_path character varying(512)`! · `mime character varying(32)`!* · `byte_size integer`! · `width integer`! · `height integer`! · `status character varying(16)`!* · `created_by_person_id integer`! · `created_at timestamp(6) with time zone`!* · `superseded_at timestamp(6) with time zone`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_IAM_teacher_link** (표, 추정 1,582행)
- 칸: `link_id integer`🔑!* · `person_id integer`! · `teacher_seq integer`! · `is_primary boolean`!* · `merge_source iam.merge_source`! · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

### `ins` — 강사

강사 여부와 속성, 사업 참여, 온보딩 서류(사람 단위), 받기 건 제출서류(수업 단위, 2026-11-19 sub 에서 옮김), 정산 계좌, 학교·기관·은행 마스터

enum: `affiliation_type`(fnj, agency, individual, school, unknown); `bank_account_status`(active, closed); `compliance_scope`(common, program); `compliance_status`(submitted, verified, rejected, superseded); `compliance_type`(field, file); `enrollment_state`(pending, active, archived, rejected); `instructor_kind`(professional, school_staff); `program_state`(active, closed, archived); `sensitivity`(pii_enc, plain, file)

**FNJ_INS_agency_master** (표, 추정 2행)
- 칸: `id integer`🔑!* · `name character varying(100)`! · `active boolean`!*

**FNJ_INS_bank_account** (표, 추정 249행)
- 칸: `id integer`🔑!* · `person_id integer`! · `bank_code character varying(3)`! · `account_no character varying(50)`! · `holder_name character varying(50)`! · `is_primary boolean`!* · `holder_match boolean` · `status ins.bank_account_status`!* · `superseded_by integer` · `source character varying(20)`!* · `legacy_ref jsonb` · `note character varying(255)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `updated_by_person_id integer`
- FK: (bank_code) → `ins.FNJ_INS_bank_master`(code); (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_INS_bank_master** (표, 추정 25행)
- 칸: `code character varying(3)`🔑! · `label character varying(30)`! · `active boolean`!*

**FNJ_INS_compliance_item** (표, 추정 12행)
- 칸: `code character varying(40)`🔑! · `label character varying(80)`! · `type ins.compliance_type`! · `scope ins.compliance_scope`! · `sensitivity ins.sensitivity`! · `required boolean`!* · `cardinality character varying(10)`!* · `legacy_item character varying(40)` · `sort integer`!* · `active boolean`!* · `unit character varying(10)`!*

**FNJ_INS_compliance_record** (표, 추정 338행)
- 칸: `id integer`🔑!* · `person_id integer`! · `item_code character varying(40)`! · `program_id integer` · `value_enc character varying(512)` · `value_fp character(64)` · `value_masked character varying(40)` · `value_plain character varying(255)` · `file_ref jsonb` · `status ins.compliance_status`!* · `submitted_at timestamp(6) with time zone`!* · `verified_at timestamp(6) with time zone` · `verified_by_person_id integer` · `reject_note character varying(255)` · `superseded_by integer` · `source character varying(20)`!* · `submitted_by_person_id integer`
- FK: (item_code) → `ins.FNJ_INS_compliance_item`(code); (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_INS_doc_campaign** (표, 추정 0행)
- 칸: `id integer`🔑!* · `code character varying(50)`! · `title character varying(150)`! · `description text` · `program_id integer` · `context_kind character varying(16)`!* · `target_rule jsonb` · `import_config jsonb` · `opens_at timestamp(6) with time zone` · `due_at timestamp(6) with time zone` · `status character varying(16)`!* · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*

**FNJ_INS_doc_campaign_item** (표, 추정 0행)
- 칸: `id integer`🔑!* · `campaign_id integer`! · `item_code character varying(40)`! · `required boolean`!* · `guide text` · `accept jsonb` · `max_files integer`!* · `template_ref jsonb` · `sort integer`!* · `allow_late boolean`!* · `due_at timestamp(6) with time zone`
- FK: (campaign_id) → `ins.FNJ_INS_doc_campaign`(id); (item_code) → `ins.FNJ_INS_compliance_item`(code)

**FNJ_INS_doc_import_row** (표, 추정 0행)
- 칸: `id integer`🔑!* · `campaign_id integer`! · `source character varying(16)`!* · `response_key character varying(128)`! · `responded_at timestamp(6) with time zone` · `name character varying(100)` · `phone character varying(20)` · `role character varying(16)` · `raw_class character varying(255)` · `payload jsonb`! · `match_state character varying(12)`!* · `match_reason character varying(24)` · `request_id integer` · `matched_by_person_id integer` · `matched_at timestamp(6) with time zone` · `received_at timestamp(6) with time zone`!*
- FK: (campaign_id) → `ins.FNJ_INS_doc_campaign`(id); (request_id) → `ins.FNJ_INS_doc_request`(id)

**FNJ_INS_doc_request** (표, 추정 128행)
- 칸: `id integer`🔑!* · `campaign_id integer`! · `person_id integer`! · `class_id integer` · `role character varying(16)` · `context jsonb` · `notify_phone character varying(20)` · `origin character varying(16)`!* · `status character varying(16)`!* · `status_note character varying(255)` · `last_notified_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (campaign_id) → `ins.FNJ_INS_doc_campaign`(id); (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_INS_doc_submission** (표, 추정 0행)
- 칸: `id integer`🔑!* · `request_id integer`! · `item_code character varying(40)`! · `files jsonb`!* · `field_value jsonb` · `status character varying(16)`!* · `reject_note character varying(500)` · `superseded_by integer` · `submitted_via character varying(16)`!* · `submitted_by_person_id integer` · `submitted_at timestamp(6) with time zone`!* · `reviewed_by_person_id integer` · `reviewed_at timestamp(6) with time zone`
- FK: (request_id) → `ins.FNJ_INS_doc_request`(id)

**FNJ_INS_enrollment** (표, 추정 2,197행)
- 칸: `enrollment_id integer`🔑!* · `person_id integer`! · `program_id integer`! · `role character varying(30)`!* · `state ins.enrollment_state`!* · `source_seq integer` · `approved_by_person_id integer` · `approved_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `note character varying(255)`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id); (program_id) → `ins.FNJ_INS_program`(program_id)

**FNJ_INS_instructor_profile** (표, 추정 969행)
- 칸: `person_id integer`🔑! · `kind ins.instructor_kind` · `affiliation_type ins.affiliation_type`!* · `affiliation character varying(100)` · `school_code character varying(20)` · `agency_id integer` · `source character varying(20)`!* · `review_flag character varying(40)` · `note character varying(255)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `updated_by_person_id integer`
- FK: (agency_id) → `ins.FNJ_INS_agency_master`(id); (person_id) → `iam.FNJ_IAM_person`(person_id); (school_code) → `ins.FNJ_INS_school_master`(code)

**FNJ_INS_person_requirement** (표, 추정 1행)
- 칸: `id integer`🔑!* · `person_id integer`! · `item_code character varying(40)`! · `reason character varying(255)`! · `origin character varying(20)`!* · `requested_by_person_id integer`! · `requested_at timestamp(6) with time zone`!* · `resolved_at timestamp(6) with time zone` · `resolved_by_person_id integer`
- FK: (item_code) → `ins.FNJ_INS_compliance_item`(code); (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_INS_program** (표, 추정 57행)
- 칸: `program_id integer`🔑!* · `legacy_project_seq integer` · `name character varying(190)`! · `code character varying(50)` · `starts_on date` · `ends_on date` · `state ins.program_state`!* · `config jsonb` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone` · `engagement_slug character varying(80)`

**FNJ_INS_program_requirement** (표, 추정 0행)
- 칸: `id integer`🔑!* · `program_id integer`! · `item_code character varying(40)`! · `required boolean`!* · `rule jsonb`
- FK: (item_code) → `ins.FNJ_INS_compliance_item`(code); (program_id) → `ins.FNJ_INS_program`(program_id)

**FNJ_INS_reveal_log** (표, 추정 516행)
- 칸: `id integer`🔑!* · `person_id integer`! · `item_code character varying(40)`! · `source character varying(20)`! · `by_seq integer` · `ip character varying(64)` · `user_agent character varying(255)` · `revealed_at timestamp(6) with time zone`!* · `by_person_id integer`
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id)

**FNJ_INS_school_master** (표, 추정 1행)
- 칸: `code character varying(20)`🔑! · `name character varying(100)`! · `office_code character varying(10)`! · `office_name character varying(50)`! · `level character varying(20)` · `address character varying(255)` · `status character varying(10)`!* · `synced_at timestamp(6) with time zone`!

### `kioskpass` — 독립 서비스

과학관 현장등록 키오스크: 기관, 운영 설정, 회차, 표

**FNJ_KP_institution** (표, 추정 0행)
- 칸: `institution_code character varying(20)`🔑! · `name character varying(100)`! · `name_en character varying(100)` · `device_key_hash character varying(64)` · `use_yn boolean`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*

**FNJ_KP_operation_config** (표, 추정 28행)
- 칸: `config_id integer`🔑!* · `visit_type character varying(10)`! · `slot_no integer`! · `start_time character varying(5)`! · `capacity integer`! · `use_yn boolean`!* · `effective_from date`! · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `institution_code character varying(20)`! · `end_time character varying(5)`
- FK: (institution_code) → `kioskpass.FNJ_KP_institution`(institution_code)

**FNJ_KP_operation_setting** (표, 추정 1행)
- 칸: `lead_time_minutes integer`!* · `max_party_size integer`!* · `idle_reset_seconds integer`!* · `admin_pin character varying(8)` · `updated_at timestamp(6) with time zone`!* · `institution_code character varying(20)`🔑! · `booking_open_hours integer`!* · `message_overrides jsonb` · `countries jsonb` · `entry_rules jsonb` · `maintenance jsonb` · `visit_type_open jsonb` · `register_rules jsonb`
- FK: (institution_code) → `kioskpass.FNJ_KP_institution`(institution_code)

**FNJ_KP_session** (표, 추정 527행)
- 칸: `session_id character varying(64)`🔑! · `operation_date date`! · `visit_type character varying(10)`! · `slot_no integer`! · `start_time character varying(5)`! · `capacity integer`! · `status character varying(10)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `institution_code character varying(20)`! · `end_time character varying(5)`
- FK: (institution_code) → `kioskpass.FNJ_KP_institution`(institution_code)

**FNJ_KP_ticket** (표, 추정 3,040행)
- 칸: `ticket_id uuid`🔑! · `session_id character varying(64)`! · `ticket_no character varying(20)`! · `total_count integer`! · `issued_at timestamp(6) with time zone`! · `status character varying(10)`!* · `canceled_at timestamp(6) with time zone` · `cancel_reason character varying(200)` · `institution_code character varying(20)`! · `is_foreigner boolean`!* · `country character varying(20)` · `device_id character varying(20)` · `entered_at timestamp(6) with time zone`
- FK: (institution_code) → `kioskpass.FNJ_KP_institution`(institution_code); (session_id) → `kioskpass.FNJ_KP_session`(session_id)

**FNJ_KP_ticket_detail** (표, 추정 6,419행)
- 칸: `ticket_detail_id integer`🔑!* · `ticket_id uuid`! · `age_group character varying(10)`! · `gender character varying(10)`! · `count integer`!
- FK: (ticket_id) → `kioskpass.FNJ_KP_ticket`(ticket_id)

**_prisma_migrations** (표, 추정 0행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

### `mcp` — 사람·권한

MCP 클라이언트 핀·OAuth 자격·연결 수명, 쓰기 계획과 일회용 본문 주소 메타(#140)

**_prisma_migrations** (표, 추정 0행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

**browser** (표, 추정 0행)
- 칸: `slot text`🔑! · `browser_hash text`🔑! · `expires_at timestamp(6) with time zone`!

**client** (표, 추정 0행)
- 칸: `slot text`🔑! · `client_id text`🔑! · `kind text`! · `display_name text`! · `redirects text[]`! · `scopes text[]`! · `enabled boolean`! · `policy_state text`! · `change_id uuid` · `change_kind text` · `new_redirects text[]`! · `new_scopes text[]`!

**code** (표, 추정 0행)
- 칸: `slot text`🔑! · `code_hash text`🔑! · `pending_id text`! · `grant_id uuid`! · `expires_at timestamp(6) with time zone`! · `consumed boolean`!
- UNIQUE: (slot, grant_id)
- FK: (slot, grant_id) → `mcp.grant_mirror`(slot, grant_id); (slot, pending_id) → `mcp.pending`(slot, pending_id)

**event** (표, 추정 0행)
- 칸: `slot text`🔑! · `event_id uuid`🔑! · `kind text`! · `grant_id uuid` · `client_id text` · `created_at timestamp(6) with time zone`!

**family** (표, 추정 8행)
- 칸: `slot text`🔑! · `grant_id uuid`🔑! · `client_id text`! · `person_id integer`! · `resource text`! · `scopes text[]`! · `created_at timestamp(6) with time zone`! · `absolute_until timestamp(6) with time zone`! · `idle_until timestamp(6) with time zone`! · `generation integer`! · `revoked boolean`!
- FK: (slot, client_id) → `mcp.client`(slot, client_id); (slot, grant_id) → `mcp.grant_mirror`(slot, grant_id)

**grant_mirror** (표, 추정 0행)
- 칸: `slot text`🔑! · `grant_id uuid`🔑! · `epoch integer`! · `state text`! · `person_id integer` · `expires_at timestamp(6) with time zone` · `granted_scopes text[]`! · `report_id uuid` · `reported boolean`!

**inbox** (표, 추정 0행)
- 칸: `slot text`🔑! · `event_id uuid`🔑! · `kind text`! · `decision_id uuid` · `grant_id uuid` · `body_hash text`! · `outcome text`! · `received_at timestamp(6) with time zone`!

**jti** (표, 추정 2행)
- 칸: `slot text`🔑! · `issuer text`🔑! · `jti text`🔑! · `expires_at timestamp(6) with time zone`!

**pending** (표, 추정 0행)
- 칸: `slot text`🔑! · `pending_id text`🔑! · `browser_hash text`! · `client_id text`! · `redirect_uri text`! · `resource text`! · `requested_scopes text[]`! · `challenge text`! · `oauth_state text`! · `created_at timestamp(6) with time zone`! · `expires_at timestamp(6) with time zone`! · `status text`! · `decision_id uuid` · `grant_id uuid` · `ticket_kid text` · `ticket_until timestamp(6) with time zone`
- FK: (slot, browser_hash) → `mcp.browser`(slot, browser_hash); (slot, client_id) → `mcp.client`(slot, client_id)

**person_budget** (표, 추정 0행)
- 칸: `slot text`🔑! · `person_id integer`🔑!

**token** (표, 추정 174행)
- 칸: `slot text`🔑! · `token_hash text`🔑! · `grant_id uuid`! · `generation integer`! · `kind text`! · `expires_at timestamp(6) with time zone`! · `consumed boolean`!
- FK: (slot, grant_id) → `mcp.family`(slot, grant_id)

**write_blob** (표, 추정 8행)
- 칸: `slot text`🔑! · `blob_id uuid`🔑! · `secret_sha256 text`! · `direction text`! · `state text`! · `grant_id uuid`! · `grant_epoch integer`! · `person_id integer`! · `client_kind text`! · `method text`! · `path text`! · `contract_id text`! · `contract_sha256 text`! · `content_type text`! · `bytes_reserved bigint`! · `bytes_received bigint` · `body_sha256 text` · `created_at timestamp(6) with time zone`!* · `expires_at timestamp(6) with time zone`! · `started_at timestamp(6) with time zone` · `finished_at timestamp(6) with time zone`
- UNIQUE: (secret_sha256)

**write_plan** (표, 추정 13행)
- 칸: `slot text`🔑! · `plan_id uuid`🔑! · `display_no text`! · `status text`! · `grant_id uuid`! · `grant_epoch integer`! · `person_id integer`! · `client_kind text`! · `method text`! · `path text`! · `query jsonb` · `contract_id text`! · `contract_sha256 text`! · `content_type text` · `body_sha256 text` · `body_bytes integer` · `inline_body bytea` · `blob_id uuid` · `created_at timestamp(6) with time zone`!* · `expires_at timestamp(6) with time zone`! · `consumed_at timestamp(6) with time zone` · `consumed_request_id uuid` · `result_status integer` · `result_code text` · `result_sha256 text` · `result_body bytea` · `result_cleared_at timestamp(6) with time zone`
- UNIQUE: (slot, display_no)
- FK: (slot, blob_id) → `mcp.write_blob`(slot, blob_id)

### `mst` — 조직·결재·재무

마스터 코드 거울(nest 마일스톤 64, #340, 2026-12-17 결정권자 새 스키마 승인): 맵 정본(developer/erp/fnj-erp-map, 이사 작업)에서 실은 판, 묶음·필드·값(라벨, 사용 상태 review·hold·aggregate_only, 사용 기간), 묶음 사이 관계, 레거시 대응표. 범위 = 근태 관련 23묶음. 사람이 ERP 에서 고치지 않는다(맵 → ERP 한쪽, 판 사본 `prisma/master/` → `scripts/master/build.js` → 마이그 안 생성 SQL). 기존 X 로 못 담는 이유: 어느 도메인 것도 아닌 회사 공통 철자 사전이고, org 는 조직·고용의 사실 원장이라 판 단위로 쌓는 사전을 담지 않는다

**FNJ_MST_crosswalk** (표, 추정 0행)
- 칸: `source character varying(80)`🔑! · `raw_value character varying(120)`🔑! · `targets text[]` · `relation character varying(16)`! · `note text` · `first_release character varying(40)`! · `last_release character varying(40)`
- FK: (first_release) → `mst.FNJ_MST_release`(source_commit); (last_release) → `mst.FNJ_MST_release`(source_commit)

**FNJ_MST_field** (표, 추정 0행)
- 칸: `group_id character varying(8)`🔑! · `field_key character varying(40)`🔑! · `title character varying(80)`! · `mode character varying(20)`! · `note text` · `first_release character varying(40)`! · `last_release character varying(40)`
- FK: (first_release) → `mst.FNJ_MST_release`(source_commit); (group_id) → `mst.FNJ_MST_group`(group_id); (last_release) → `mst.FNJ_MST_release`(source_commit)

**FNJ_MST_group** (표, 추정 0행)
- 칸: `group_id character varying(8)`🔑! · `name character varying(80)`! · `kind character varying(20)`! · `owner character varying(20)` · `stage smallint` · `record text` · `rule text` · `policy text` · `pending text[]`* · `first_release character varying(40)`! · `last_release character varying(40)`
- FK: (first_release) → `mst.FNJ_MST_release`(source_commit); (last_release) → `mst.FNJ_MST_release`(source_commit)

**FNJ_MST_group_link** (표, 추정 0행)
- 칸: `link_key character varying(120)`🔑! · `child_group character varying(8)`! · `parent_group character varying(8)`! · `parent_field character varying(40)` · `parent_code character varying(40)` · `relation character varying(16)`! · `first_release character varying(40)`! · `last_release character varying(40)`
- FK: (child_group) → `mst.FNJ_MST_group`(group_id); (first_release) → `mst.FNJ_MST_release`(source_commit); (last_release) → `mst.FNJ_MST_release`(source_commit); (parent_group) → `mst.FNJ_MST_group`(group_id)

**FNJ_MST_release** (표, 추정 0행)
- 칸: `source_commit character varying(40)`🔑! · `version character varying(16)`! · `review_date date`! · `status character varying(40)`! · `source_repo character varying(120)`! · `source_tag character varying(40)` · `source_sha256 character(64)`! · `received_on date`! · `loaded_at timestamp(6) with time zone`!*

**FNJ_MST_value** (표, 추정 155행)
- 칸: `group_id character varying(8)`🔑! · `field_key character varying(40)`🔑! · `code character varying(40)`🔑! · `label character varying(80)`! · `sort_order integer`! · `use_state character varying(16)`! · `parent_code character varying(40)` · `origin character varying(40)` · `valid_from_release character varying(40)`! · `valid_to_release character varying(40)` · `replaced_by character varying(40)`
- FK: (group_id, field_key) → `mst.FNJ_MST_field`(group_id, field_key); (valid_from_release) → `mst.FNJ_MST_release`(source_commit); (valid_to_release) → `mst.FNJ_MST_release`(source_commit)

### `ntf` — 공통 기반

ERP 공용 알림: 알림함 한 줄, MM 글과 앱 푸시 발송(채널 mm·push), 수신 설정(사람별 채널·조용한 시간, 사업장 기본 조용한 시간), 앱 기기 토큰(2026-12-10 #305), 알림함 없는 직접 푸시 입구(메신저 채팅, message 의 payload·source_key·collapse_key, 2026-12-11)

**FNJ_NTF_delivery** (표, 추정 318행)
- 칸: `delivery_id bigint`🔑!* · `notification_id bigint`! · `channel character varying(16)`!* · `message_id bigint` · `state character varying(24)`! · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (message_id) → `ntf.FNJ_NTF_message`(message_id); (notification_id) → `ntf.FNJ_NTF_notification`(notification_id)

**FNJ_NTF_device** (표, 추정 0행)
- 칸: `device_id bigint`🔑!* · `person_id integer`! · `expo_token character varying(200)`! · `platform character varying(10)`! · `app_variant character varying(16)`! · `app_version character varying(32)` · `session_id character varying(64)` · `created_at timestamp(6) with time zone`!* · `last_seen_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone` · `revoked_reason character varying(30)`

**FNJ_NTF_message** (표, 추정 337행)
- 칸: `message_id bigint`🔑!* · `slot character varying(10)`! · `person_id integer`! · `channel character varying(16)`!* · `topic_group character varying(40)`! · `window_start timestamp(6) with time zone`! · `state character varying(16)`!* · `desired_version integer`!* · `attempt_version integer`!* · `applied_version integer`!* · `external_id character varying(26)` · `external_channel_id character varying(26)` · `recipient_mm_uid character varying(26)` · `lease_token uuid` · `lease_until timestamp(6) with time zone` · `attempts integer`!* · `next_at timestamp(6) with time zone`!* · `last_error character varying(200)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `payload jsonb` · `source_key character varying(40)` · `collapse_key character varying(60)`

**FNJ_NTF_notification** (표, 추정 304행)
- 칸: `notification_id bigint`🔑!* · `person_id integer`! · `topic character varying(40)`! · `occurrence_key character varying(200)`! · `entity_type character varying(30)`! · `entity_id character varying(40)`! · `title character varying(200)`! · `body jsonb`!* · `link character varying(300)` · `desired_version integer`!* · `created_at timestamp(6) with time zone`!* · `read_at timestamp(6) with time zone` · `resolved_at timestamp(6) with time zone` · `resolved_reason character varying(30)` · `resolved_by integer`

**FNJ_NTF_preference** (표, 추정 0행)
- 칸: `person_id integer`🔑! · `mm_off text[]`!* · `quiet_enabled boolean` · `quiet_start character(5)` · `quiet_end character(5)` · `updated_at timestamp(6) with time zone`!* · `push_off text[]`!* · `mm_with_app text[]`!*

**FNJ_NTF_push_ticket** (표, 추정 0행)
- 칸: `ticket_id bigint`🔑!* · `message_id bigint`! · `device_id bigint`! · `expo_ticket_id character varying(64)` · `state character varying(16)`! · `error character varying(60)` · `created_at timestamp(6) with time zone`!* · `checked_at timestamp(6) with time zone`
- FK: (device_id) → `ntf.FNJ_NTF_device`(device_id); (message_id) → `ntf.FNJ_NTF_message`(message_id)

**FNJ_NTF_site_preference** (표, 추정 0행)
- 칸: `site_id integer`🔑! · `quiet_enabled boolean`! · `quiet_start character(5)`! · `quiet_end character(5)`! · `updated_at timestamp(6) with time zone`!* · `updated_by integer`
- FK: (site_id) → `org.FNJ_ORG_site`(site_id)

### `org` — 조직·결재·재무

법인, 사업장, 조직 단위, 고용, 소속(기간), ERP 역할 부여, 외부 키 다리

**FNJ_ORG_assignment** (표, 추정 87행)
- 칸: `assignment_id integer`🔑!* · `employment_id integer`! · `org_unit_id integer`! · `is_primary boolean`!* · `is_head boolean`!* · `position_code character varying(32)` · `display_title character varying(64)` · `valid_from date`! · `valid_to date` · `reason character varying(200)` · `created_at timestamp(6) with time zone`!* · `created_by_person_id integer`
- FK: (employment_id) → `org.FNJ_ORG_employment`(employment_id); (org_unit_id) → `org.FNJ_ORG_unit`(org_unit_id)

**FNJ_ORG_employment** (표, 추정 109행)
- 칸: `employment_id integer`🔑!* · `person_id integer`! · `legal_entity_id integer`! · `emp_no character varying(32)` · `employment_type character varying(16)`!* · `grade_code character varying(32)` · `hired_on date` · `left_on date` · `work_start character varying(5)`!* · `work_end character varying(5)`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (legal_entity_id) → `org.FNJ_ORG_legal_entity`(legal_entity_id)

**FNJ_ORG_employment_change** (표, 추정 0행)
- 칸: `employment_change_id integer`🔑!* · `employment_id integer`! · `field character varying(32)`! · `old_value character varying(100)` · `new_value character varying(100)` · `effective_on date`! · `recorded_at timestamp(6) with time zone`!* · `actor_person_id integer`
- FK: (employment_id) → `org.FNJ_ORG_employment`(employment_id)

**FNJ_ORG_external_key** (표, 추정 138행)
- 칸: `external_key_id integer`🔑!* · `source_system character varying(32)`! · `source_namespace character varying(64)`! · `source_key character varying(64)`! · `target_type character varying(32)`! · `target_id integer` · `confirmed boolean`!* · `note character varying(200)` · `created_at timestamp(6) with time zone`!*

**FNJ_ORG_job_code** (표, 추정 0행)
- 칸: `job_code_id integer`🔑!* · `type character varying(16)`! · `code character varying(32)`! · `name character varying(64)`! · `active boolean`!* · `created_at timestamp(6) with time zone`!*

**FNJ_ORG_kb_person_action_off** (표, 추정 0행)
- 칸: `person_id integer`🔑! · `action character varying(16)`🔑! · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*

**FNJ_ORG_legal_entity** (표, 추정 0행)
- 칸: `legal_entity_id integer`🔑!* · `code character varying(32)`! · `name character varying(100)`! · `active boolean`!* · `created_at timestamp(6) with time zone`!*

**FNJ_ORG_role_grant** (표, 추정 0행)
- 칸: `role_grant_id integer`🔑!* · `person_id integer`! · `role character varying(32)`! · `site_id integer` · `granted_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone`
- FK: (site_id) → `org.FNJ_ORG_site`(site_id)

**FNJ_ORG_site** (표, 추정 0행)
- 칸: `site_id integer`🔑!* · `code character varying(32)`! · `name character varying(100)`! · `legal_entity_id integer`! · `kind character varying(16)`! · `active boolean`!* · `created_at timestamp(6) with time zone`!*
- FK: (legal_entity_id) → `org.FNJ_ORG_legal_entity`(legal_entity_id)

**FNJ_ORG_site_engagement** (표, 추정 0행)
- 칸: `site_engagement_id integer`🔑!* · `site_id integer`! · `engagement_slug character varying(80)`! · `valid_from date`! · `valid_to date` · `created_at timestamp(6) with time zone`!*
- FK: (site_id) → `org.FNJ_ORG_site`(site_id)

**FNJ_ORG_unit** (표, 추정 0행)
- 칸: `org_unit_id integer`🔑!* · `code character varying(64)`! · `site_id integer`! · `parent_id integer` · `kind character varying(16)`! · `name character varying(100)`! · `sort_order integer`!* · `valid_from date`! · `valid_to date` · `active boolean`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (parent_id) → `org.FNJ_ORG_unit`(org_unit_id); (site_id) → `org.FNJ_ORG_site`(site_id)

**FNJ_ORG_unit_card_access** (표, 추정 0행)
- 칸: `unit_card_access_id integer`🔑!* · `org_unit_id integer`! · `card_id integer`! · `include_children boolean`!* · `granted_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `revoked_at timestamp(6) with time zone` · `revoked_by_person_id integer`
- FK: (org_unit_id) → `org.FNJ_ORG_unit`(org_unit_id)

**FNJ_ORG_unit_change** (표, 추정 0행)
- 칸: `org_unit_change_id integer`🔑!* · `org_unit_id integer`! · `field character varying(32)`! · `old_value character varying(200)` · `new_value character varying(200)` · `effective_on date`! · `recorded_at timestamp(6) with time zone`!* · `actor_person_id integer`
- FK: (org_unit_id) → `org.FNJ_ORG_unit`(org_unit_id)

### `public`

enum: `account_provider`(local, kakao); `account_status`(active, locked); `enrollment_state`(pending, active, archived, rejected); `merge_source`(auto-phone, manual-review, signup); `person_status`(active, inactive); `program_state`(active, closed, archived); `scope_type`(global, team, program)

**_prisma_migrations** (표, 추정 62행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

### `registry` — 공통 기반

사업 원장(등록부형 MDM): 사업·회차·발주처와 개발 사전(제품, kind product, 2026-12-05)의 영구 id, 이름 사전, 관계, 시스템 연결표(NAS·회계·GitLab·MM 등), 어휘

enum: `engagement_kind`(proposal, contract); `entity_kind`(business, program, client, engagement, doc_type, event, product); `entity_status`(active, ended, merged, proposed); `ext_system`(iam, kb, nas, g2b, erp, ntis, accounting, gitlab, mm); `name_type`(official, alias, abbr, hidden, rejected); `outcome`(won, lost, pending, withdrawn); `question_type`(abbr_of, same_as, part_of, folder_business, query_meaning, client_of, official_name, suggest_name); `ref_role`(same, folder_hint); `relation_type`(part_of, successor_of, derived_from, client_of, subcontract_of, related); `review_state`(candidate, confirmed, rejected); `sensitivity`(normal, restricted); `source`(kb_seed, rule, llm, contributor, owner)

**FNJ_REG_contribution** (표, 추정 0행)
- 칸: `contribution_id bigint`🔑!* · `created_at timestamp(6) with time zone`!* · `who_person_id integer`! · `target character varying(300)`! · `question_type registry.question_type`! · `answer jsonb`!

**FNJ_REG_engagement** (표, 추정 0행)
- 칸: `entity_id character varying(80)`🔑! · `business_id character varying(80)`! · `year smallint`! · `kind registry.engagement_kind`! · `stage character varying(30)` · `outcome registry.outcome` · `client_id character varying(80)` · `region character varying(30)` · `period_from date` · `period_to date`
- FK: (business_id) → `registry.FNJ_REG_entity`(id); (client_id) → `registry.FNJ_REG_entity`(id); (entity_id) → `registry.FNJ_REG_entity`(id)

**FNJ_REG_entity** (표, 추정 144행)
- 칸: `id character varying(80)`🔑! · `kind registry.entity_kind`! · `name character varying(200)`! · `group character varying(30)` · `status registry.entity_status`!* · `merged_into character varying(80)` · `owner_person_id integer` · `sensitivity registry.sensitivity`!* · `valid_from date` · `valid_to date` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `updated_by_person_id integer`
- FK: (merged_into) → `registry.FNJ_REG_entity`(id)

**FNJ_REG_entity_name** (표, 추정 174행)
- 칸: `name_id integer`🔑!* · `entity_id character varying(80)`! · `text character varying(200)`! · `type registry.name_type`! · `state registry.review_state`!* · `source registry.source`! · `evidence jsonb` · `valid_from date` · `valid_to date` · `decided_by_person_id integer` · `decided_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (entity_id) → `registry.FNJ_REG_entity`(id)

**FNJ_REG_entity_relation** (표, 추정 0행)
- 칸: `relation_id integer`🔑!* · `from_id character varying(80)`! · `to_id character varying(80)`! · `type registry.relation_type`! · `state registry.review_state`!* · `source registry.source`! · `valid_from date` · `valid_to date` · `decided_by_person_id integer` · `decided_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (from_id) → `registry.FNJ_REG_entity`(id); (to_id) → `registry.FNJ_REG_entity`(id)

**FNJ_REG_external_ref** (표, 추정 71행)
- 칸: `ref_id integer`🔑!* · `entity_id character varying(80)`! · `system registry.ext_system`! · `key character varying(500)`! · `role registry.ref_role`!* · `source registry.source`! · `valid_from date` · `valid_to date` · `created_at timestamp(6) with time zone`!*
- FK: (entity_id) → `registry.FNJ_REG_entity`(id)

**FNJ_REG_vocab** (표, 추정 0행)
- 칸: `domain character varying(20)`🔑! · `code character varying(40)`🔑! · `label character varying(100)`!

**_prisma_migrations** (표, 추정 0행)
- 칸: `id character varying(36)`🔑! · `checksum character varying(64)`! · `finished_at timestamp with time zone` · `migration_name character varying(255)`! · `logs text` · `rolled_back_at timestamp with time zone` · `started_at timestamp with time zone`!* · `applied_steps_count integer`!*

**v_entity_canonical** (뷰, 추정 0행)
- 칸: `id character varying(80)` · `canonical_id character varying(80)`

**v_pub_entity** (뷰, 추정 0행)
- 칸: `id character varying(80)` · `canonical_id character varying(80)` · `kind registry.entity_kind` · `name character varying(200)` · `group character varying(30)` · `status registry.entity_status` · `merged_into character varying(80)` · `sensitivity registry.sensitivity` · `valid_from date` · `valid_to date` · `updated_at timestamp(6) with time zone`

**v_pub_external_ref** (뷰, 추정 0행)
- 칸: `ref_id integer` · `entity_id character varying(80)` · `canonical_id character varying(80)` · `system registry.ext_system` · `key character varying(500)` · `role registry.ref_role` · `source registry.source` · `sensitivity registry.sensitivity` · `valid_from date` · `valid_to date`

**v_pub_name** (뷰, 추정 0행)
- 칸: `name_id integer` · `entity_id character varying(80)` · `canonical_id character varying(80)` · `text character varying(200)` · `type registry.name_type` · `state registry.review_state` · `source registry.source` · `sensitivity registry.sensitivity` · `valid_from date` · `valid_to date` · `updated_at timestamp(6) with time zone`

**v_pub_relation** (뷰, 추정 0행)
- 칸: `relation_id integer` · `from_id character varying(80)` · `from_canonical_id character varying(80)` · `to_id character varying(80)` · `to_canonical_id character varying(80)` · `type registry.relation_type` · `state registry.review_state` · `source registry.source` · `from_sensitivity registry.sensitivity` · `to_sensitivity registry.sensitivity` · `valid_from date` · `valid_to date` · `updated_at timestamp(6) with time zone`

### `staffing` — 교육 운영

수업 배정·신청의 정본(v1, 2026-11-22). 자리·배정·차시 예외·모집(회차, 신청)·역할 어휘 + 레거시 이관·리컨실(S3) + 스위치 세대(S3)

**FNJ_STF_application** (표, 추정 40,046행)
- 칸: `application_id integer`🔑!* · `round_id integer`! · `person_id integer`! · `status character varying(16)`!* · `overlap_hint jsonb` · `applied_at timestamp(6) with time zone`!* · `decided_at timestamp(6) with time zone` · `decided_by_person_id integer` · `source character varying(16)`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id); (round_id) → `staffing.FNJ_STF_round`(round_id)

**FNJ_STF_assignment** (표, 추정 3,633행)
- 칸: `assignment_id integer`🔑!* · `seat_id integer`! · `person_id integer`! · `source character varying(16)`! · `application_id integer` · `started_at timestamp(6) with time zone`!* · `ended_at timestamp(6) with time zone` · `end_reason character varying(16)` · `teacher_name character varying(50)` · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (application_id) → `staffing.FNJ_STF_application`(application_id); (person_id) → `iam.FNJ_IAM_person`(person_id); (seat_id) → `staffing.FNJ_STF_seat`(seat_id)

**FNJ_STF_import_link** (표, 추정 3,234행)
- 칸: `assignment_id integer`🔑! · `legacy_assignment_id integer`! · `run_id integer`! · `observed_at timestamp(6) with time zone`! · `started_basis character varying(24)`! · `class_name character varying(255)` · `lecture_at timestamp(6) with time zone` · `project_seq integer` · `project_name character varying(255)` · `role_key character varying(32)`! · `legacy_teacher_seq integer`! · `note character varying(200)` · `created_at timestamp(6) with time zone`!*
- FK: (assignment_id) → `staffing.FNJ_STF_assignment`(assignment_id); (legacy_assignment_id) → `staffing.FNJ_STF_legacy_import`(legacy_assignment_id); (run_id) → `staffing.FNJ_STF_import_run`(run_id)

**FNJ_STF_import_run** (표, 추정 0행)
- 칸: `run_id integer`🔑!* · `started_at timestamp(6) with time zone`!* · `finished_at timestamp(6) with time zone` · `status character varying(16)`!* · `legacy_rows_read integer` · `legacy_rows_expected integer` · `counts jsonb` · `full_read boolean`!* · `fail_reason character varying(200)` · `kind character varying(16)`!*

**FNJ_STF_legacy_import** (표, 추정 44,094행)
- 칸: `legacy_assignment_id integer`🔑! · `status character varying(16)`! · `current_assignment_id integer` · `current_application_id integer` · `seat_id integer` · `person_id integer` · `legacy_teacher_seq integer` · `legacy_class_id integer` · `role_key character varying(32)` · `legacy_apply_state character varying(4)` · `legacy_db_state character varying(4)` · `legacy_changed_at timestamp(6) with time zone` · `last_changed_run_id integer`! · `skip_reason character varying(32)` · `note character varying(200)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (current_application_id) → `staffing.FNJ_STF_application`(application_id); (current_assignment_id) → `staffing.FNJ_STF_assignment`(assignment_id); (last_changed_run_id) → `staffing.FNJ_STF_import_run`(run_id); (person_id) → `iam.FNJ_IAM_person`(person_id); (seat_id) → `staffing.FNJ_STF_seat`(seat_id)

**FNJ_STF_legacy_subject** (표, 추정 1,644행)
- 칸: `legacy_class_id integer`🔑! · `status character varying(16)`! · `project_seq integer` · `project_name character varying(255)` · `recruit_start timestamp(6) with time zone` · `recruit_end timestamp(6) with time zone` · `project_end timestamp(6) with time zone` · `class_name character varying(255)` · `subject character varying(255)` · `category character varying(100)` · `school_grade character varying(100)` · `grade integer` · `student_cnt integer` · `lecture_at timestamp(6) with time zone` · `lecture_period character varying(255)` · `location character varying(255)` · `institution_id integer` · `institution_name character varying(255)` · `sido character varying(50)` · `sigungu character varying(50)` · `legacy_updated_at timestamp(6) with time zone` · `last_changed_run_id integer`! · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `edu_class_id integer` · `moved_at timestamp(6) with time zone` · `move_kind character varying(16)` · `raw jsonb`
- FK: (last_changed_run_id) → `staffing.FNJ_STF_import_run`(run_id)

**FNJ_STF_mode_history** (표, 추정 0행)
- 칸: `epoch bigint`🔑! · `state character varying(16)`! · `changed_at timestamp(6) with time zone`!* · `changed_by character varying(8)`! · `note character varying(200)`

**FNJ_STF_mode_state** (표, 추정 0행)
- 칸: `id smallint`🔑! · `epoch bigint`! · `state character varying(16)`! · `changed_at timestamp(6) with time zone`!* · `changed_by character varying(8)`! · `note character varying(200)`

**FNJ_STF_role** (표, 추정 0행)
- 칸: `role_key character varying(32)`🔑! · `label character varying(40)`! · `assignee_kind character varying(16)`! · `sort_no integer`!* · `deprecated_at timestamp(6) with time zone` · `alias_of character varying(32)` · `created_at timestamp(6) with time zone`!*
- FK: (alias_of) → `staffing.FNJ_STF_role`(role_key)

**FNJ_STF_round** (표, 추정 3,303행)
- 칸: `round_id integer`🔑!* · `seat_id integer`! · `round_no integer`! · `status character varying(16)`!* · `apply_from timestamp(6) with time zone`! · `apply_until timestamp(6) with time zone`! · `max_applicants integer` · `scope_rev_at_open integer`! · `note character varying(500)` · `close_reason character varying(16)` · `closed_at timestamp(6) with time zone` · `closed_by_person_id integer` · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `gate_ref character varying(120)` · `gate_rule character varying(32)`! · `gate_snapshot jsonb`
- FK: (seat_id) → `staffing.FNJ_STF_seat`(seat_id)

**FNJ_STF_seat** (표, 추정 3,761행)
- 칸: `seat_id integer`🔑!* · `scope character varying(16)`!* · `state character varying(16)`!* · `scope_rev integer`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `posting character varying(16)`! · `role_key character varying(32)`! · `slot_no integer`!* · `subject_id character varying(80)`! · `subject_type character varying(32)`!
- FK: (role_key) → `staffing.FNJ_STF_role`(role_key)

**FNJ_STF_subject_sync** (표, 추정 229행)
- 칸: `subject_type character varying(32)`🔑! · `subject_id character varying(80)`🔑! · `aligned_epoch bigint`! · `aligned_at timestamp(6) with time zone`!*
- FK: (aligned_epoch) → `staffing.FNJ_STF_mode_history`(epoch)

**FNJ_STF_unit_exception** (표, 추정 133행)
- 칸: `exception_id integer`🔑!* · `seat_id integer`! · `unit_ref character varying(80)`! · `person_id integer` · `teacher_name character varying(50)` · `source character varying(16)`! · `started_at timestamp(6) with time zone`!* · `ended_at timestamp(6) with time zone` · `end_reason character varying(16)` · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (person_id) → `iam.FNJ_IAM_person`(person_id); (seat_id) → `staffing.FNJ_STF_seat`(seat_id)

### `survey` — 공통 기반

범용 설문(공동 도메인): 양식(form_key 슬러그, 사용 중지), 발행판 불변의 판, 실시(자리 source 세 칸 전체 이력 유일, 평가 대상, 응답자 종류, 공개 정책, 가림 하한, 그때의 사진 dims, 실시가 싣는 보기), 응답(진행 중, 완료, 전체 건너뜀), 문항 단위 답(건너뜀, 머문 시간), 관리 API 재요청 멱등(request, #325)

**answer** (표, 추정 479행)
- 칸: `response_id bigint`🔑! · `item_id character varying(65)`🔑! · `state character varying(10)`! · `value_num integer` · `option_ids character varying(64)[]` · `text_value character varying(2000)` · `elapsed_ms integer` · `updated_at timestamp(6) with time zone`!*
- FK: (response_id) → `survey.response`(id)

**campaign** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `form_revision_id bigint`! · `source_domain character varying(32)`! · `source_ref character varying(128)`! · `source_slot character varying(32)`! · `entity_type character varying(32)`! · `entity_id character varying(64)`! · `dims jsonb`!* · `dims_version smallint`!* · `item_options jsonb`!* · `audience character varying(16)`! · `respondent_visibility character varying(8)`! · `min_report_n smallint`! · `state character varying(8)`!* · `opens_at timestamp(6) with time zone`!* · `closes_at timestamp(6) with time zone` · `closed_at timestamp(6) with time zone` · `close_reason character varying(64)` · `created_at timestamp(6) with time zone`!*
- FK: (form_revision_id) → `survey.form_revision`(id)

**campaign_subject** (표, 추정 0행)
- 칸: `campaign_id bigint`🔑! · `person_id integer`🔑! · `role character varying(16)`🔑!
- FK: (campaign_id) → `survey.campaign`(id); (person_id) → `iam.FNJ_IAM_person`(person_id)

**form** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `form_key character varying(48)`! · `title character varying(120)`! · `owner_domain character varying(32)` · `status character varying(8)`!* · `created_by_person_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!*
- FK: (created_by_person_id) → `iam.FNJ_IAM_person`(person_id)

**form_revision** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `form_id bigint`! · `rev_no integer` · `state character varying(10)`!* · `contract jsonb`! · `contract_version character varying(16)`!* · `edit_seq integer`!* · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `published_at timestamp(6) with time zone` · `created_by_person_id integer` · `updated_by_person_id integer` · `published_by_person_id integer`
- FK: (created_by_person_id) → `iam.FNJ_IAM_person`(person_id); (form_id) → `survey.form`(id); (published_by_person_id) → `iam.FNJ_IAM_person`(person_id); (updated_by_person_id) → `iam.FNJ_IAM_person`(person_id)

**request** (표, 추정 0행)
- 칸: `id bigint`🔑!* · `scope character varying(64)`! · `actor_key character varying(80)`! · `request_id uuid`! · `action character varying(32)`! · `body_hash character(64)`! · `http_status smallint`! · `result jsonb`! · `created_at timestamp(6) with time zone`!*

**response** (표, 추정 72행)
- 칸: `id bigint`🔑!* · `campaign_id bigint`! · `respondent_kind character varying(16)`! · `respondent_key character varying(80)` · `segment character varying(32)` · `started_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `completed_at timestamp(6) with time zone` · `skipped_all boolean`!* · `source character varying(12)`!* · `purged_at timestamp(6) with time zone`
- FK: (campaign_id) → `survey.campaign`(id)

### `weekly` — 조직·결재·재무

주간업무보고 작업본과 AI 초안(상신본은 wf 판)

**FNJ_WEEKLY_ai_run** (표, 추정 85행)
- 칸: `ai_run_id integer`🔑!* · `report_id integer`! · `status character varying(12)`!* · `requested_by_person_id integer`! · `started_at timestamp(6) with time zone` · `finished_at timestamp(6) with time zone` · `summary jsonb` · `error character varying(500)` · `created_at timestamp(6) with time zone`!* · `lease_token character varying(40)` · `lease_until timestamp(6) with time zone`
- FK: (report_id) → `weekly.FNJ_WEEKLY_report`(report_id)

**FNJ_WEEKLY_day** (표, 추정 340행)
- 칸: `day_id integer`🔑!* · `report_id integer`! · `day date`! · `text text`! · `updated_at timestamp(6) with time zone`!*
- FK: (report_id) → `weekly.FNJ_WEEKLY_report`(report_id)

**FNJ_WEEKLY_refine_turn** (표, 추정 0행)
- 칸: `turn_id integer`🔑!* · `ai_run_id integer`! · `person_id integer`! · `seq smallint`! · `instruction character varying(200)`! · `changed integer`!* · `snapshot jsonb`! · `created_at timestamp(6) with time zone`!* · `undone_at timestamp(6) with time zone`
- FK: (ai_run_id) → `weekly.FNJ_WEEKLY_ai_run`(ai_run_id)

**FNJ_WEEKLY_report** (표, 추정 65행)
- 칸: `report_id integer`🔑!* · `person_id integer`! · `year_week character varying(8)`! · `week_start date`! · `days smallint`!* · `note text`!* · `doc_id integer` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `saturday boolean`!* · `sunday boolean`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_WEEKLY_suggestion** (표, 추정 3,352행)
- 칸: `suggestion_id integer`🔑!* · `report_id integer`! · `day date`! · `text character varying(500)`! · `source_kind character varying(24)`! · `source_ref jsonb` · `state character varying(12)`!* · `ai_run_id integer` · `created_at timestamp(6) with time zone`!* · `tag character varying(20)` · `original_text character varying(500)`
- FK: (ai_run_id) → `weekly.FNJ_WEEKLY_ai_run`(ai_run_id); (report_id) → `weekly.FNJ_WEEKLY_report`(report_id)

### `wf` — 조직·결재·재무

결재 문서, 판(revision), 결재 단계, 첨부, 감사 사건, 열람 기록

**FNJ_WF_attachment** (표, 추정 134행)
- 칸: `attachment_id integer`🔑!* · `owner_type character varying(32)`! · `owner_id character varying(64)`! · `kind character varying(16)`!* · `file_name character varying(200)`! · `mime character varying(128)`! · `size integer`! · `sha256 character(64)`! · `path character varying(300)`! · `uploaded_by_person_id integer`! · `created_at timestamp(6) with time zone`!* · `removed_at timestamp(6) with time zone` · `removed_by_person_id integer`

**FNJ_WF_audit_event** (표, 추정 1,882행)
- 칸: `audit_event_id bigint`🔑!* · `entity_type character varying(32)`! · `entity_id character varying(64)`! · `action character varying(32)`! · `actor_person_id integer` · `data jsonb` · `created_at timestamp(6) with time zone`!*

**FNJ_WF_doc** (표, 추정 100행)
- 칸: `doc_id integer`🔑!* · `doc_type character varying(32)`! · `doc_no character varying(40)` · `site_id integer`! · `legal_entity_id integer`! · `author_person_id integer`! · `subject_person_id integer`! · `subject_employment_id integer`! · `attribution_assignment_id integer`! · `org_unit_id integer`! · `unit_path integer[]` · `status character varying(16)`!* · `current_revision integer`!* · `approved_revision integer` · `current_round integer`!* · `period_ym character varying(7)`! · `retention_class character varying(16)`!* · `idempotency_key character varying(64)` · `submitted_at timestamp(6) with time zone` · `decided_at timestamp(6) with time zone` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `engagement_slug character varying(80)`
- FK: (attribution_assignment_id) → `org.FNJ_ORG_assignment`(assignment_id); (legal_entity_id) → `org.FNJ_ORG_legal_entity`(legal_entity_id); (org_unit_id) → `org.FNJ_ORG_unit`(org_unit_id); (site_id) → `org.FNJ_ORG_site`(site_id); (subject_employment_id) → `org.FNJ_ORG_employment`(employment_id)

**FNJ_WF_doc_print** (표, 추정 0행)
- 칸: `doc_print_id integer`🔑!* · `doc_id integer`! · `revision integer`! · `format character varying(16)`! · `sha256 character(64)`! · `nas_path character varying(512)` · `byte_size integer` · `created_by_person_id integer`! · `created_at timestamp(6) with time zone`!*
- UNIQUE: (doc_id, revision, format, sha256)
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_WF_doc_revision** (표, 추정 108행)
- 칸: `doc_revision_id integer`🔑!* · `doc_id integer`! · `revision integer`! · `payload jsonb`! · `header_snapshot jsonb`! · `calc jsonb` · `created_by_person_id integer`! · `created_at timestamp(6) with time zone`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_WF_doc_step** (표, 추정 266행)
- 칸: `doc_step_id integer`🔑!* · `doc_id integer`! · `round integer`! · `seq integer`! · `step_role character varying(16)`! · `assignee_person_id integer` · `state character varying(16)`!* · `act character varying(16)` · `acted_by_person_id integer` · `acted_at timestamp(6) with time zone` · `revision integer` · `comment character varying(500)` · `created_at timestamp(6) with time zone`!* · `assignee_role character varying(30)` · `signature_id integer` · `assign_gen integer`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id); (doc_id, revision) → `wf.FNJ_WF_doc_revision`(doc_id, revision)

**FNJ_WF_doc_view_log** (표, 추정 0행)
- 칸: `view_log_id bigint`🔑!* · `doc_id integer`! · `revision integer` · `viewer_person_id integer`! · `access character varying(16)`! · `target character varying(16)`! · `target_id integer` · `created_at timestamp(6) with time zone`!*
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_WF_notification** (표, 추정 0행)
- 칸: `notification_id bigint`🔑!* · `doc_id integer`! · `round integer`! · `person_id integer`! · `kind character varying(16)`! · `channel character varying(16)`!* · `mm_post_id character varying(26)` · `state character varying(24)`! · `error character varying(200)` · `created_at timestamp(6) with time zone`!* · `updated_at timestamp(6) with time zone`!* · `slot character varying(10)`
- FK: (doc_id) → `wf.FNJ_WF_doc`(doc_id)

**FNJ_WF_setting** (표, 추정 0행)
- 칸: `key character varying(64)`🔑! · `value jsonb`! · `updated_by_person_id integer` · `updated_at timestamp(6) with time zone`!*
