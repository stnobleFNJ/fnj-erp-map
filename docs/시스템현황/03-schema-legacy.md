# 레거시 MariaDB 스키마 정리 (cafe24 `fnjdev` 외, nest TypeORM 엔티티 기준)

- 근거: nest 레포 `developer/server/nestjs-server-vm` main c28b8a1(2026-12-17)의 `@Entity` 선언을 정적으로 읽었다. **DB 실측이 아니다**: MariaDB 자격은 레포 `.env`(GitLab Secure Files)에만 있어 이번에 접속하지 않았다.
- 엔티티에 선언된 칸만 보인다. 실제 표에는 코드가 매핑하지 않은 칸·표가 더 있을 수 있다(레거시 PHP 관리자·studyT 가 쓰는 표 포함).
- 연결 이름: `default(FNJDEV_DEV)` = 메인 fnjdev, `FNJCDN_DEV` = CDN DB, `DIGITAL` = 경기디지털배움터 fnjdigital, `kioskCon` = 키오스크 DB(접두 전략). 연결 판정은 `TypeOrmModule.forFeature` 사용처 기준이며 `?` 는 찾지 못한 것.

엔티티 108개, 모듈 4개.

## 1. 모듈별 요약

| 모듈(src/…) | 엔티티 수 | 표 이름 |
|---|---|---|
| `common` | 3 | `FNJ_MSG_SendTarget`, `FNJ_MSG_Send`, `FNJ_MSG_Sender` |
| `databases` | 23 | `(class name / prefix strategy)`, `FNJ_PM_Assignment`, `FNJ_teacher`, `KI_library_rfid`, `PS_odinol_brain_level_status`, `PS_odinol_brain_test_log`, `PS_odinol_health_test_log`, `PS_odinol_user`, `UNITY_racing_quiz` |
| `fnj-works-admin` | 72 | `(class name / prefix strategy)`, `24DB_board_certi`, `24DB_board_equip_reply`, `24DB_board_equip`, `24DB_board_op_coop_reply`, `24DB_board_op_coop`, `24DB_board_op_csu_reply`, `24DB_board_op_csu`, `24DB_board_psd`, `24DB_board_return_equip_reply`, `24DB_board_return_equip`, `24DB_board_tc`, `24DB_board_zone_log`, `24DB_board_zone`, `24DB_qrcheck`, `24DB_upload_file`, `25DB_board_certi`, `25DB_board_equip_reply`, `25DB_board_equip`, `25DB_board_gallery`, `25DB_board_op_coop_reply`, `25DB_board_op_coop`, `25DB_board_op_csu_reply`, `25DB_board_op_csu`, `25DB_board_psd`, `25DB_board_return_equip_reply`, `25DB_board_return_equip`, `25DB_board_tc`, `25DB_board_zone_log`, `25DB_board_zone`, `25DB_qrcheck`, `25DB_report`, `25DB_upload_file`, `FNJ_board_notice`, `FNJ_board_op_coop_reply`, `FNJ_board_op_coop`, `FNJ_board_project_notice`, `FNJ_camp_artifact_token`, `FNJ_camp_attendance`, `FNJ_camp_class`, `FNJ_camp_cohort`, `FNJ_camp_gen_artifact`, `FNJ_camp_guardian`, `FNJ_camp_print_log`, `FNJ_camp_program_attendance`, `FNJ_camp_program`, `FNJ_camp_robot_image`, `FNJ_camp_robot`, `FNJ_camp_send_log`, `FNJ_camp_send_summary`, `FNJ_camp_student`, `FNJ_camp_submission`, `FNJ_camp`, `FNJ_class`, `FNJ_company_board_notice`, `FNJ_content_inquiry`, `FNJ_inquiry`, `FNJ_institution`, `FNJ_kiosk_inquiry`, `FNJ_project_info`, `FNJ_teacher_assignment`, `FNJ_teacher_monitoring_cache`, `FNJ_teacher_project`, `FNJ_upload_file`, `temp_gh2026_application`, `temp_gh2026_class`, `temp_gh2026_login_attempt`, `temp_gh2026_otp`, `temp_gh2026_teacher` |
| `kiosk` | 10 | `(class name / prefix strategy)` |

## 2. 엔티티 상세

### `src/common`

**FNJ_MSG_Send** (class `MessageSend`, 연결 FNJDEV_DEV, `src/common/ppurio/entities/message-send.entity.ts`)
- 칸: `id int`🔑 · `ref_key varchar` · `source varchar` · `source_ref varchar` · `sent_by int` · `sent_by_name varchar` · `request_ip varchar` · `sender_phone varchar` · `message_type varchar` · `subject varchar` · `content text` · `target_count int` · `send_time datetime` · `status varchar` · `message_key varchar` · `error_code varchar` · `error_desc varchar` · `canceled_by int` · `canceled_at datetime` · `created_at datetime` · `updated_at datetime`

**FNJ_MSG_SendTarget** (class `MessageSendTarget`, 연결 FNJDEV_DEV, `src/common/ppurio/entities/message-send-target.entity.ts`)
- 칸: `id int`🔑 · `send_id int` · `to_phone varchar` · `name varchar` · `vars text` · `skipped_reason varchar`

**FNJ_MSG_Sender** (class `MessageSender`, 연결 FNJDEV_DEV, `src/common/ppurio/entities/message-sender.entity.ts`)
- 칸: `id int`🔑 · `phone varchar` · `label varchar` · `is_active tinyint` · `sort_order int` · `created_by int` · `created_at datetime` · `updated_at datetime`

### `src/databases`

**(class name / prefix strategy)** (class `Attendance`, 연결 FNJDEV_DEV,fnjdevCon, `src/databases/fnjdev/entities/attendance.entity.ts`)
- 칸: `seq`🔑 · `user_seq integer` · `latitude float` · `longitude float` · `state varchar` · `user_name varchar` · `location varchar`

**(class name / prefix strategy)** (class `TeacherTest`, 연결 fnjdevTestCon, `src/databases/fnjdev/entities/test.entity.ts`)
- 칸: `seq`🔑 · `lv integer` · `name varchar`

**(class name / prefix strategy)** (class `SeniorData`, 연결 fnjdevTestCon, `src/databases/fnjdev/entities/unitySenior.entity.ts`)
- 칸: `id`🔑 · `grid_id varchar` · `data text`

**(class name / prefix strategy)** (class `DepartmentPermissionAssignment`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/department-permission-assginment.entity.ts`)
- 칸: `id increment`🔑
- 관계: ManyToOne→Department, ManyToOne→Permission, ManyToOne→TeamProject

**(class name / prefix strategy)** (class `Position`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/department-position.entity.ts`)
- 칸: `id increment`🔑 · `title varchar` · `project varchar` · `sort_order int`

**(class name / prefix strategy)** (class `Department`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/department.entity.ts`)
- 칸: `id increment`🔑 · `name`
- 관계: ManyToOne→Department, ManyToOne→TeamProject, OneToMany→Department, OneToMany→User

**(class name / prefix strategy)** (class `Permission`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/permission.entity.ts`)
- 칸: `id increment`🔑 · `action` · `subject`

**(class name / prefix strategy)** (class `TeamMembership`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/team-membership.entity.ts`)
- 칸: `id increment`🔑
- 관계: ManyToOne→TeamProject, ManyToOne→User

**(class name / prefix strategy)** (class `TeamProject`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/team-project.entity.ts`)
- 칸: `id increment`🔑 · `name` · `desc` · `iconName` · `url` · `iconColor` · `iconBackgroundColor` · `root_department_id int`
- 관계: OneToMany→Department, OneToMany→DepartmentPermissionAssignment, OneToMany→TeamMembership, OneToMany→UserPermissionAssignment

**(class name / prefix strategy)** (class `UserPermissionAssignment`, 연결 ?, `src/databases/fnjdev/entities/administrator/user-permission-assignment.entity.ts`)
- 칸: `id increment`🔑
- 관계: ManyToOne→Permission, ManyToOne→TeamProject, ManyToOne→User

**(class name / prefix strategy)** (class `NoticeAttachment`, 연결 ?, `src/databases/fnjdev/entities/notice/notice-attachment.entity.ts`)
- 칸: `id`🔑 · `notice_id int` · `original_filename varchar` · `file_key varchar` · `file_url varchar` · `mime_type varchar` · `file_size int` · `created_at timestamp`
- 관계: ManyToOne→Notice

**(class name / prefix strategy)** (class `Notice`, 연결 ?, `src/databases/fnjdev/entities/notice/notice.entity.ts`)
- 칸: `id`🔑 · `title varchar` · `content text` · `type enum` · `importance enum` · `department_id int` · `department_name varchar` · `author_id int` · `author_name varchar` · `author_position varchar` · `is_pinned boolean` · `view_count int` · `db_state varchar` · `created_at timestamp` · `updated_at timestamp` · `deleted_at timestamp`
- 관계: OneToMany→NoticeAttachment, OneToMany→NoticeView

**(class name / prefix strategy)** (class `ObjectModel`, 연결 fnjdevTestCon, `src/databases/fnjdev/entities/senior-admin/object-model.entity.ts`)
- 칸: `id`🔑 · `name varchar` · `objectType` · `color varchar` · `event longtext` · `isBase varchar`

**(class name / prefix strategy)** (class `ScoreboardModel`, 연결 fnjdevTestCon, `src/databases/fnjdev/entities/service/scoreboard/scoreboard.entity.ts`)
- 칸: `id`🔑 · `code varchar` · `user_name varchar` · `user_school varchar` · `score float` · `time float` · `column1 varchar` · `column2 varchar` · `column3 varchar` · `column4 varchar`

**(class name / prefix strategy)** (class `DrawingDataModel`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/unity/drawing-server/textureData.entity.ts`)
- 칸: `id`🔑 · `serverName varchar` · `textureData` · `state enum` · `modelType enum`

**FNJ_PM_Assignment** (class `PmAssignment`, 연결 FNJDEV_DEV, `src/databases/fnjdev/entities/administrator/pm-assignment.entity.ts`)
- 칸: `id increment`🔑 · `user_seq int` · `department_id int` · `project varchar` · `can_edit boolean`
- 관계: ManyToOne→Department, ManyToOne→User

**FNJ_teacher** (class `User`, 연결 FNJDEV_DEV,fnjdevCon, `src/databases/fnjdev/entities/teacher.entity.ts`)
- 칸: `seq`🔑 · `lv integer` · `name varchar` · `auth varchar` · `role varchar` · `has_vacation integer` · `department varchar` · `department_detail varchar` · `department_position varchar` · `id varchar` · `password varchar` · `teacher_type varchar` · `db_state varchar` · `sign_state varchar` · `teacher_state varchar` · `set_pwd varchar` · `cellphone varchar` · `is_pm boolean` · `work_type_sub varchar` · `desired_sido1 varchar` · `desired_sigungu1 varchar` · `start_date varchar` · `end_date varchar` · `created_at timestamp` · `email varchar` · `birth_date varchar` · `db_career varchar` · `retire_date varchar` · `teacher_account_hana varchar` · `teacher_account_ori varchar` · `bank_header varchar` · `bank_info varchar` · `hana_bank varchar` · `addr varchar` · `addr_detail varchar` · `home_lat double` · `home_lng double`
- 관계: ManyToOne→Department

**KI_library_rfid** (class `KioskLibrary`, 연결 FNJCDN_DEV, `src/databases/fnjdev/entities/kiosk-library.entity.ts`)
- 칸: `id increment`🔑 · `seq` · `rfid` · `name` · `imgUrl` · `img_url` · `createdAt` · `updatedAt` · `deletedAt` · `db_state char`

**PS_odinol_brain_level_status** (class `OdinolBrainLevelStatus`, 연결 ?, `src/databases/fnjcdn/entities/odinol/odinol-brain-level-status.ts`)
- 칸: `userId` · `category` · `subCategory` · `data json`

**PS_odinol_brain_test_log** (class `OdinolBrainTestLog`, 연결 ?, `src/databases/fnjcdn/entities/odinol/odinol-brain-test-log.entity.ts`)
- 칸: `userId` · `loggedAt` · `category` · `subCategory` · `level` · `score` · `time`

**PS_odinol_health_test_log** (class `OdinolHealthTestLog`, 연결 ?, `src/databases/fnjcdn/entities/odinol/odinol-health-test-log.entity.ts`)
- 칸: `userId` · `loggedAt` · `testType` · `score` · `depressionSpecialFlag` · `answerList`

**PS_odinol_user** (class `OdinolUser`, 연결 ?, `src/databases/fnjcdn/entities/odinol/odinol-user.entity.ts`)
- 칸: `name` · `cellphone` · `age` · `gender` · `privacyAgreement boolean` · `privacyAgreementAt timestamp`

**UNITY_racing_quiz** (class `UnityRacingQuizModel`, 연결 fnjdevTestCon, `src/databases/fnjdev/entities/unity/racing/racingQuiz.entity.ts`)
- 칸: `id`🔑 · `group varchar` · `quiz varchar` · `answer boolean`

### `src/fnj-works-admin`

**(class name / prefix strategy)** (class `ExpenseItem`, 연결 ?, `src/fnj-works-admin/proposal/entities/expense-item.entity.ts`)
- 칸: `id`🔑 · `proposal_id` · `date date` · `category` · `amount int` · `description text` · `created_at`
- 관계: ManyToOne→Proposal

**(class name / prefix strategy)** (class `ProposalAttachment`, 연결 ?, `src/fnj-works-admin/proposal/entities/proposal-attachment.entity.ts`)
- 칸: `id`🔑 · `proposal_id` · `file_key` · `original_filename` · `mime_type` · `file_size bigint` · `file_url text` · `created_at`
- 관계: ManyToOne→Proposal

**(class name / prefix strategy)** (class `Proposal`, 연결 ?, `src/fnj-works-admin/proposal/entities/proposal.entity.ts`)
- 칸: `id`🔑 · `type enum` · `title` · `content text` · `status enum` · `author_id` · `approver_id` · `approved_at timestamp` · `rejected_at timestamp` · `rejection_reason text` · `deleted_at timestamp` · `created_at` · `updated_at`
- 관계: OneToMany→ExpenseItem, OneToMany→ProposalAttachment, OneToOne→VacationInfo

**(class name / prefix strategy)** (class `VacationInfo`, 연결 ?, `src/fnj-works-admin/proposal/entities/vacation-info.entity.ts`)
- 칸: `id`🔑 · `proposal_id` · `date date` · `duration enum` · `period enum` · `created_at`
- 관계: OneToOne→Proposal

**24DB_board_certi** (class `Y24BoardCerti`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-certi/board-certi.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**24DB_board_equip** (class `Y24BoardEquip`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-equip/board-equip.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar` · `notebook varchar` · `tablet varchar` · `coding varchar` · `etc varchar` · `delivery_addr text` · `start_date date` · `end_date date` · `kiosk varchar`

**24DB_board_equip_reply** (class `Y24BoardEquipReply`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-equip/board-equip-reply.entity.ts`)
- 칸: `seq`🔑 · `board_seq int` · `reply_seq int` · `category varchar` · `contents text` · `answer_check char` · `user_seq int` · `user_id varchar` · `user_name varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**24DB_board_op_coop** (class `Y24BoardOpCoop`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-op-coop/board-op-coop.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `name varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**24DB_board_op_coop_reply** (class `Y24BoardOpCoopReply`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-op-coop/board-op-coop-reply.entity.ts`)
- 칸: `seq`🔑 · `category varchar` · `ori_seq int` · `re_contents text` · `user_name varchar` · `user_id varchar` · `user_seq int` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**24DB_board_op_csu** (class `Y24BoardOpCsu`, 연결 ?, `src/fnj-works-admin/digital/y24/board-op-csu/board-op-csu.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `name varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**24DB_board_op_csu_reply** (class `Y24BoardOpCsuReply`, 연결 ?, `src/fnj-works-admin/digital/y24/board-op-csu/board-op-csu-reply.entity.ts`)
- 칸: `seq`🔑 · `category varchar` · `ori_seq int` · `re_contents text` · `user_name varchar` · `user_id varchar` · `user_seq int` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**24DB_board_psd** (class `Y24BoardPds`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-pds/board-pds.entity.ts`)
- 칸: `contents text` · `category varchar` · `priority_check varchar`

**24DB_board_return_equip** (class `Y24BoardReturnEquip`, 연결 ?, `src/fnj-works-admin/digital/y24/board-return-equip/board-return-equip.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `b_name varchar` · `return_name varchar` · `rent_name varchar` · `return_cellphone varchar` · `boxNo int` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar` · `notebook varchar` · `tablet varchar` · `coding varchar` · `etc varchar` · `delivery_addr text` · `start_date date` · `end_date date` · `kiosk varchar`

**24DB_board_return_equip_reply** (class `Y24BoardReturnEquipReply`, 연결 ?, `src/fnj-works-admin/digital/y24/board-return-equip/board-return-equip-reply.entity.ts`)
- 칸: `seq`🔑 · `board_seq int` · `reply_seq int` · `category varchar` · `contents text` · `answer_check char` · `user_seq int` · `user_id varchar` · `user_name varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**24DB_board_tc** (class `Y24BoardTc`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/entities/board-tc.entity.ts`)
- 칸: (데코레이터 파싱 실패 — 파일 직접 확인)

**24DB_board_zone** (class `Y24BoardZone`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-zone/board-zone.entity.ts`)
- 칸: `seq`🔑 · `name varchar` · `date varchar` · `region varchar` · `addr varchar` · `manager varchar` · `manager_call varchar` · `zone_info varchar` · `zone_root text` · `db_state char` · `created_at timestamp`

**24DB_board_zone_log** (class `Y24BoardZoneLog`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/board-zone/board-zone-log.entity.ts`)
- 칸: `seq`🔑 · `user_name varchar` · `gender varchar` · `birth varchar` · `user_call varchar` · `sido varchar` · `sigungu varchar` · `classification varchar` · `link_seq varchar` · `link_name text` · `db_state char` · `created_at timestamp`

**24DB_qrcheck** (class `Y24Qrcheck`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/qrcheck/qrcheck.entity.ts`)
- 칸: `seq`🔑 · `org_name varchar` · `category varchar` · `user_name varchar` · `cellphone varchar` · `cellphone_ori varchar` · `eamil varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar` · `ip varchar` · `lat varchar` · `lng varchar` · `real_addr varchar`

**24DB_upload_file** (class `Y24UploadFile`, 연결 DIGITAL, `src/fnj-works-admin/digital/y24/entities/upload-file.entity.ts`)
- 칸: (데코레이터 파싱 실패 — 파일 직접 확인)

**25DB_board_certi** (class `Y25BoardCerti`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-certi/board-certi.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**25DB_board_equip** (class `Y25BoardEquip`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-equip/board-equip.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar` · `notebook varchar` · `tablet varchar` · `coding varchar` · `etc varchar` · `delivery_addr text` · `start_date date` · `end_date date` · `kiosk varchar`

**25DB_board_equip_reply** (class `Y25BoardEquipReply`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-equip/board-equip-reply.entity.ts`)
- 칸: `seq`🔑 · `board_seq int` · `reply_seq int` · `category varchar` · `contents text` · `answer_check char` · `user_seq int` · `user_id varchar` · `user_name varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**25DB_board_gallery** (class `Y25BoardGallery`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-gallery/board-gallery.entity.ts`)
- 칸: `contents text` · `category varchar` · `priority_check varchar`

**25DB_board_op_coop** (class `Y25BoardOpCoop`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-op-coop/board-op-coop.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `name varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**25DB_board_op_coop_reply** (class `Y25BoardOpCoopReply`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-op-coop/board-op-coop-reply.entity.ts`)
- 칸: `seq`🔑 · `category varchar` · `ori_seq int` · `re_contents text` · `user_name varchar` · `user_id varchar` · `user_seq int` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**25DB_board_op_csu** (class `Y25BoardOpCsu`, 연결 ?, `src/fnj-works-admin/digital/y25/board-op-csu/board-op-csu.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `name varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar`

**25DB_board_op_csu_reply** (class `Y25BoardOpCsuReply`, 연결 ?, `src/fnj-works-admin/digital/y25/board-op-csu/board-op-csu-reply.entity.ts`)
- 칸: `seq`🔑 · `category varchar` · `ori_seq int` · `re_contents text` · `user_name varchar` · `user_id varchar` · `user_seq int` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**25DB_board_psd** (class `Y25BoardPds`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-pds/board-pds.entity.ts`)
- 칸: `contents text` · `category varchar` · `priority_check varchar`

**25DB_board_return_equip** (class `Y25BoardReturnEquip`, 연결 ?, `src/fnj-works-admin/digital/y25/board-return-equip/board-return-equip.entity.ts`)
- 칸: `contents text` · `cellphone varchar` · `b_name varchar` · `return_name varchar` · `rent_name varchar` · `return_cellphone varchar` · `boxNo int` · `user_seq int` · `user_id varchar` · `user_name varchar` · `passwd varchar` · `notebook varchar` · `tablet varchar` · `coding varchar` · `etc varchar` · `delivery_addr text` · `start_date date` · `end_date date` · `kiosk varchar`

**25DB_board_return_equip_reply** (class `Y25BoardReturnEquipReply`, 연결 ?, `src/fnj-works-admin/digital/y25/board-return-equip/board-return-equip-reply.entity.ts`)
- 칸: `seq`🔑 · `board_seq int` · `reply_seq int` · `category varchar` · `contents text` · `answer_check char` · `user_seq int` · `user_id varchar` · `user_name varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar`

**25DB_board_tc** (class `Y25BoardTc`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/entities/board-tc.entity.ts`)
- 칸: (데코레이터 파싱 실패 — 파일 직접 확인)

**25DB_board_zone** (class `Y25BoardZone`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-zone/board-zone.entity.ts`)
- 칸: `seq`🔑 · `name varchar` · `date varchar` · `region varchar` · `addr varchar` · `manager varchar` · `manager_call varchar` · `zone_info varchar` · `zone_root text` · `db_state char` · `created_at timestamp`

**25DB_board_zone_log** (class `Y25BoardZoneLog`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/board-zone/board-zone-log.entity.ts`)
- 칸: `seq`🔑 · `user_name varchar` · `gender varchar` · `birth varchar` · `user_call varchar` · `sido varchar` · `sigungu varchar` · `classification varchar` · `link_seq varchar` · `link_name text` · `db_state char` · `created_at timestamp`

**25DB_qrcheck** (class `Y25Qrcheck`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/qrcheck/qrcheck.entity.ts`)
- 칸: `seq`🔑 · `org_name varchar` · `category varchar` · `user_name varchar` · `cellphone varchar` · `cellphone_ori varchar` · `eamil varchar` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar` · `ip varchar` · `lat varchar` · `lng varchar` · `real_addr varchar`

**25DB_report** (class `Y25Report`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/report/report.entity.ts`)
- 칸: `seq`🔑 · `month varchar` · `category varchar` · `total_cnt int` · `user_display varchar` · `title varchar` · `file_name varchar` · `contents text` · `hit int` · `created_at timestamp` · `updated_at timestamp` · `db_state char` · `register_id varchar` · `total_man varchar` · `total_time varchar`

**25DB_upload_file** (class `Y25UploadFile`, 연결 DIGITAL, `src/fnj-works-admin/digital/y25/entities/upload-file.entity.ts`)
- 칸: (데코레이터 파싱 실패 — 파일 직접 확인)

**FNJ_board_notice** (class `FnjBoardNotice`, 연결 FNJDEV_DEV, `src/fnj-works-admin/fnjdev/admin/boards/entities/board-notice.entity.ts`)
- 칸: `seq int`🔑 · `category varchar` · `priority_check varchar` · `title varchar` · `contents text` · `hit int` · `reply_seq int` · `reply_type varchar` · `answer_seq int` · `reply_content varchar` · `reply_user_seq int` · `reply_user_id varchar` · `reply_user_name varchar` · `answer_user_seq int` · `answer_user_id varchar` · `db_state char` · `register_id varchar` · `project_seq int` · `project_name varchar`

**FNJ_board_op_coop** (class `FnjBoardOpCoop`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/op-coop/entities/board-op-coop.entity.ts`)
- 칸: `seq int`🔑 · `category varchar` · `cellphone varchar` · `name varchar` · `user_seq int` · `user_id varchar` · `user_name varchar` · `title varchar` · `contents text` · `hit int` · `db_state char` · `register_id varchar` · `ip varchar`

**FNJ_board_op_coop_reply** (class `FnjBoardOpCoopReply`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/op-coop/entities/board-op-coop-reply.entity.ts`)
- 칸: `seq int`🔑 · `ori_seq int` · `re_contents text` · `user_seq int` · `user_id varchar` · `user_name varchar` · `db_state char` · `register_id varchar` · `ip varchar`

**FNJ_board_project_notice** (class `FnjProjectNotice`, 연결 FNJDEV_DEV, `src/fnj-works-admin/fnjdev/admin/project-notice/entities/project-notice.entity.ts`)
- 칸: `seq int`🔑 · `project_seq int` · `category varchar` · `priority_check varchar` · `title varchar` · `contents text` · `hit int` · `db_state char` · `register_id varchar`

**FNJ_camp** (class `Camp`, 연결 ?, `src/fnj-works-admin/camp/entities/camp.entity.ts`)
- 칸: `id increment`🔑 · `name varchar` · `partner varchar` · `db_state varchar`

**FNJ_camp_artifact_token** (class `CampArtifactToken`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-artifact-token.entity.ts`)
- 칸: `id increment`🔑 · `token varchar` · `student_id int` · `program_id varchar` · `expires_at datetime` · `created_at datetime` · `db_state varchar`

**FNJ_camp_attendance** (class `CampAttendance`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-attendance.entity.ts`)
- 칸: `id increment`🔑 · `student_id int` · `date date` · `state varchar` · `db_state varchar`

**FNJ_camp_class** (class `CampClass`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-class.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `name varchar` · `level varchar` · `teacher_seq int` · `assistant_teacher_seq int` · `capacity int` · `db_state varchar`

**FNJ_camp_cohort** (class `CampCohort`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-cohort.entity.ts`)
- 칸: `id increment`🔑 · `camp_id int` · `year int` · `term tinyint` · `name varchar` · `start_date date` · `end_date date` · `naver_cafe_url varchar` · `state varchar` · `db_state varchar`

**FNJ_camp_gen_artifact** (class `CampGenArtifact`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-gen-artifact.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `class_id int` · `student_id int` · `program_id varchar` · `page_id varchar` · `prompt longtext` · `html longtext` · `description text` · `status varchar` · `job_id varchar` · `model varchar` · `in_tokens int` · `out_tokens int` · `updated_at datetime` · `db_state varchar`

**FNJ_camp_guardian** (class `CampGuardian`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-guardian.entity.ts`)
- 칸: `id increment`🔑 · `name varchar` · `tel varchar` · `employee_no varchar` · `relation varchar` · `db_state varchar`

**FNJ_camp_print_log** (class `CampPrintLog`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-print-log.entity.ts`)
- 칸: `id increment`🔑 · `student_id int` · `robot_id int` · `cohort_id int` · `kiosk_id varchar` · `override tinyint` · `printed_at datetime`

**FNJ_camp_program** (class `CampProgram`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-program.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `name varchar` · `content varchar` · `lesson_id varchar` · `send_type varchar` · `nday tinyint` · `sort int` · `db_state varchar`

**FNJ_camp_program_attendance** (class `CampProgramAttendance`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-program-attendance.entity.ts`)
- 칸: `id increment`🔑 · `student_id int` · `program_id int` · `state varchar` · `db_state varchar`

**FNJ_camp_robot** (class `CampRobot`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-robot.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `class_id int` · `student_id int` · `program_id varchar` · `name varchar` · `grade varchar` · `meta longtext` · `stats longtext` · `image_url varchar` · `image_job_id varchar` · `card_url varchar` · `video_url varchar` · `video_job_id varchar` · `status varchar` · `updated_at datetime` · `db_state varchar`

**FNJ_camp_robot_image** (class `CampRobotImage`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-robot-image.entity.ts`)
- 칸: `id increment`🔑 · `robot_id bigint` · `url varchar` · `job_id varchar` · `is_selected tinyint` · `status varchar` · `created_at datetime` · `db_state varchar`

**FNJ_camp_send_log** (class `CampSendLog`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-send-log.entity.ts`)
- 칸: `id increment`🔑 · `program_attendance_id int` · `type varchar` · `tpl_code varchar` · `register_id varchar` · `result varchar` · `sent_at datetime`

**FNJ_camp_send_summary** (class `CampSendSummary`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-send-summary.entity.ts`)
- 칸: `id increment`🔑 · `teacher_seq int` · `program_id int` · `type varchar` · `count int` · `register_id varchar` · `sent_at datetime`

**FNJ_camp_student** (class `CampStudent`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-student.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `class_id int` · `guardian_id int` · `name varchar` · `school varchar` · `grade varchar` · `level varchar` · `student_code varchar` · `seat_no varchar` · `db_state varchar`

**FNJ_camp_submission** (class `CampSubmission`, 연결 ?, `src/fnj-works-admin/camp/entities/camp-submission.entity.ts`)
- 칸: `id increment`🔑 · `cohort_id int` · `class_id int` · `student_id int` · `program_id varchar` · `page_id varchar` · `entry_id varchar` · `mode varchar` · `updated_at datetime` · `db_state varchar`

**FNJ_class** (class `FnjClass`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/schedule/entities/class.entity.ts`)
- 칸: `id int`🔑 · `project_seq int` · `institution_id int` · `class_name varchar` · `teacher_id int` · `main_teacher_id int` · `main_confirm_state varchar` · `sub_teacher_id int` · `sub_confirm_state varchar` · `confirm_state varchar` · `memo text` · `manager_name varchar` · `manager_cellphone varchar` · `category varchar` · `subject varchar` · `lecture_period varchar` · `location varchar` · `school_grade varchar` · `grade int` · `class_cnt varchar` · `student_total_cnt int` · `student_cnt int` · `lecture_at timestamp` · `register varchar` · `updated_at timestamp` · `db_state char` · `newsac_teacher_id int`

**FNJ_company_board_notice** (class `FnjCompanyBoardNotice`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/company/board-notice/entities/company-board-notice.entity.ts`)
- 칸: `seq int`🔑 · `type varchar` · `priority_check varchar` · `title varchar` · `reporter_name varchar` · `date date` · `thumbnail_origin varchar` · `thumbnail_origin_href varchar` · `contents text` · `hashtag varchar` · `updated_at timestamp` · `db_state char`

**FNJ_content_inquiry** (class `FnjContentInquiry`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/company/inquiry/entities/content-inquiry.entity.ts`)
- 칸: `seq int`🔑 · `type varchar` · `company_name varchar` · `manager_name varchar` · `manager_phone varchar` · `manager_email varchar` · `content_use varchar` · `inquiry_txt varchar` · `personal_info_agree varchar` · `created_at timestamp` · `db_state varchar`

**FNJ_inquiry** (class `FnjInquiry`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/company/inquiry/entities/inquiry.entity.ts`)
- 칸: `seq int`🔑 · `inquiry_name varchar` · `inquiry_email varchar` · `inquiry_phone varchar` · `inquiry_tit varchar` · `inquiry_txt varchar` · `inquiry_file1 varchar` · `inquiry_file2 varchar` · `personal_info_agree varchar` · `db_state varchar`

**FNJ_institution** (class `FnjInstitution`, 연결 FNJDEV_DEV, `src/fnj-works-admin/fnjdev/admin/institution/entities/institution.entity.ts`)
- 칸: `id int`🔑 · `name varchar` · `category varchar` · `school_level varchar` · `sido varchar` · `sigungu varchar` · `address varchar` · `road_address varchar` · `lat double` · `lng double` · `kakao_place_id varchar` · `manager_name varchar` · `phone varchar` · `memo text` · `db_state char` · `updated_at timestamp`

**FNJ_kiosk_inquiry** (class `FnjKioskInquiry`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/company/inquiry/entities/kiosk-inquiry.entity.ts`)
- 칸: `seq int`🔑 · `type varchar` · `company_name varchar` · `manager_name varchar` · `manager_phone varchar` · `manager_email varchar` · `kiosk_num varchar` · `manager_inquiry_txt varchar` · `personal_info_agree varchar` · `created_at timestamp` · `db_state varchar`

**FNJ_project_info** (class `FnjProject`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/project/entities/project.entity.ts`)
- 칸: `seq int`🔑 · `project_icon varchar` · `project_color varchar` · `project_name varchar` · `project_comment varchar` · `project_code varchar` · `project_start varchar` · `project_end varchar` · `recruit_start varchar` · `recruit_end varchar` · `project_url varchar` · `custom_url1 varchar` · `custom_name1 varchar` · `custom_url2 varchar` · `custom_name2 varchar` · `updated_at timestamp` · `db_state varchar` · `register_id varchar`

**FNJ_teacher_assignment** (class `FnjTeacherAssignment`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/schedule/entities/teacher-assignment.entity.ts`)
- 칸: `id int`🔑 · `project_seq int` · `class_id int` · `class_name varchar` · `apply_at timestamp` · `lecture_at timestamp` · `apply_category varchar` · `teacher_id int` · `teacher_user_id varchar` · `teacher_name varchar` · `apply_state varchar` · `register varchar` · `sub_teacher_id int` · `sub_teacher_user_id varchar` · `sub_teacher_name varchar` · `confirm_state varchar` · `manager_name varchar` · `manager_cellphone varchar` · `category varchar` · `subject varchar` · `lecture_period varchar` · `location varchar` · `school_grade varchar` · `grade int` · `class_cnt varchar` · `student_total_cnt int` · `student_cnt int` · `updated_at timestamp` · `db_state char` · `newsac_teacher_id int` · `main_confirm_state varchar` · `sub_confirm_state varchar` · `reg_type varchar`

**FNJ_teacher_monitoring_cache** (class `FnjTeacherMonitoringCache`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/teacher/monitoring/teacher-monitoring-cache.entity.ts`)
- 칸: `teacher_seq int`🔑 · `overall_avg decimal` · `response_count int`

**FNJ_teacher_project** (class `FnjTeacherProject`, 연결 ?, `src/fnj-works-admin/fnjdev/admin/teacher/entities/teacher-project.entity.ts`)
- 칸: `seq int`🔑 · `project_seq varchar` · `project_code varchar` · `teacher_seq varchar` · `teacher_state varchar` · `updated_at timestamp` · `db_state varchar`

**FNJ_upload_file** (class `FnjUploadFile`, 연결 FNJDEV_DEV, `src/fnj-works-admin/fnjdev/admin/boards/entities/upload-file.entity.ts`)
- 칸: `seq int`🔑 · `dsp_no int` · `title varchar` · `menu varchar` · `sub_menu varchar` · `tbl varchar` · `link_seq int` · `item varchar` · `itemDsp varchar` · `fileName varchar` · `oriName varchar` · `fileDir varchar` · `updated_at timestamp` · `db_state varchar` · `register_id varchar`

**temp_gh2026_application** (class `WorkshopApplication`, 연결 ?, `src/fnj-works-admin/workshop-gh2026/entities/workshop-application.entity.ts`)
- 칸: `id increment`🔑 · `teacher_id int` · `class_id int` · `state varchar` · `confirmed_at datetime` · `operator_memo varchar`
- 관계: ManyToOne→WorkshopClass, ManyToOne→WorkshopTeacher

**temp_gh2026_class** (class `WorkshopClass`, 연결 ?, `src/fnj-works-admin/workshop-gh2026/entities/workshop-class.entity.ts`)
- 칸: `id increment`🔑 · `no int` · `school varchar` · `school_grade varchar` · `people varchar` · `submitter_name varchar` · `submitter_contact varchar` · `manager_name varchar` · `manager_contact varchar` · `confirmed_date date` · `confirmed_time_start varchar` · `confirmed_time_end varchar` · `assigned_rank tinyint` · `module_required varchar` · `module_optional varchar` · `ab_class boolean` · `contacted boolean` · `pref_1_raw varchar` · `pref_2_raw varchar` · `pref_3_raw varchar` · `memo text` · `status varchar` · `institution_id int`

**temp_gh2026_login_attempt** (class `WorkshopLoginAttempt`, 연결 ?, `src/fnj-works-admin/workshop-gh2026/entities/workshop-login-attempt.entity.ts`)
- 칸: `id increment`🔑 · `contact varchar` · `success boolean` · `ip varchar`

**temp_gh2026_otp** (class `WorkshopOtp`, 연결 ?, `src/fnj-works-admin/workshop-gh2026/entities/workshop-otp.entity.ts`)
- 칸: `id increment`🔑 · `contact varchar` · `code_hash varchar` · `purpose varchar` · `expires_at datetime` · `used boolean` · `attempt_count int`

**temp_gh2026_teacher** (class `WorkshopTeacher`, 연결 ?, `src/fnj-works-admin/workshop-gh2026/entities/workshop-teacher.entity.ts`)
- 칸: `id increment`🔑 · `name varchar` · `contact varchar` · `password_hash varchar` · `password_changed boolean` · `school_grade varchar` · `affiliation_school varchar` · `position varchar` · `last_login_at datetime`

### `src/kiosk`

**(class name / prefix strategy)** (class `Address`, 연결 kioskCon, `src/kiosk/address/entities/address.entity.ts`)
- 칸: `address` · `addressDetail` · `location` · `locationDetail` · `contactName` · `contactNumber` · `description` · `registerUserName`
- 관계: OneToMany→Deployment

**(class name / prefix strategy)** (class `Application`, 연결 kioskCon, `src/kiosk/application/entities/application.entity.ts`)
- 칸: `packageName` · `name` · `state` · `icon`
- 관계: OneToMany→Version

**(class name / prefix strategy)** (class `Version`, 연결 kioskCon, `src/kiosk/application/version/entities/version.entity.ts`)
- 칸: `applicationId` · `version` · `releaseDate` · `releaseNote` · `apkUrl` · `state`
- 관계: ManyToOne→Application

**(class name / prefix strategy)** (class `DeploymentLog`, 연결 kioskCon, `src/kiosk/deployment/entities/deployment-log.entity.ts`)
- 칸: `type enum` · `registerUserName` · `oldDeviceId` · `newDeviceId` · `oldAddressId` · `newAddressId`
- 관계: ManyToOne→Address, ManyToOne→Deployment, ManyToOne→Device

**(class name / prefix strategy)** (class `Deployment`, 연결 kioskCon, `src/kiosk/deployment/entities/deployment.entity.ts`)
- 칸: `type` · `businessName` · `projectName` · `addressId` · `contactName` · `contactNumber` · `outBoundDate` · `inBoundDate` · `state enum` · `description` · `registerUserName`
- 관계: ManyToOne→Address, ManyToOne→Device, OneToMany→DeploymentLog

**(class name / prefix strategy)** (class `Device`, 연결 kioskCon, `src/kiosk/device/entities/device.entity.ts`)
- 칸: `serialNumber` · `size` · `modelTag` · `teamViewerId` · `state` · `description` · `receivedAt`
- 관계: OneToMany→Deployment, OneToMany→Installation, OneToOne→QrCode

**(class name / prefix strategy)** (class `DeviceModel`, 연결 kioskCon, `src/kiosk/device/model/entities/device-model.entity.ts`)
- 칸: `tag` · `name` · `description` · `releaseDate` · `releaseNote`
- 관계: OneToMany→DeviceSize

**(class name / prefix strategy)** (class `DeviceSize`, 연결 kioskCon, `src/kiosk/device/model/size/entities/device-size.entity.ts`)
- 칸: `modelId` · `size` · `description`
- 관계: ManyToOne→DeviceModel

**(class name / prefix strategy)** (class `QrCode`, 연결 kioskCon, `src/kiosk/device/qr-code/entities/qr-code.entity.ts`)
- 칸: `qrCode`🔑 · `isAssigned` · `assignDeviceId` · `createdAt` · `updatedAt` · `deletedAt`
- 관계: OneToOne→Device

**(class name / prefix strategy)** (class `Installation`, 연결 kioskCon, `src/kiosk/installation/entities/installation.entity.ts`)
- 칸: (데코레이터 파싱 실패 — 파일 직접 확인)
- 관계: ManyToOne→Application, ManyToOne→Device, ManyToOne→Version
