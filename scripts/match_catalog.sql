-- 코드 반영 분포도(match.html)용 운영 PG 카탈로그 — 읽기만
-- 행 내용(사람·금액 등)은 읽지 않습니다. 표·칸 이름과 타입, enum 값, 추정 행 수(pg_class.reltuples), mst 묶음 이름·값 수만 봅니다.
--
-- 돌리는 법(회사 규칙: 운영 PG 조회는 nest 레포의 조회 틀로만, fnj:note/pg-agent-ops-rules)
--   1. nest scripts/ops/_template.js 를 레포 밖 작업 폴더로 복사(예: <works>/YYYYMMDD-match-catalog.js)
--   2. '대상 읽기' 자리에 이 파일의 SELECT 하나를 넣고, 결과 한 칸(catalog)을 json 파일로 저장하게 함
--   3. node <works>/YYYYMMDD-match-catalog.js <nest> --db=erp_iam --session=<세션명>   (--execute 없이 = BEGIN READ ONLY)
--   4. python scripts/refresh_match.py --catalog <저장한 json>
-- application_name 은 템플릿이 ops:match-catalog:<사람>-<세션> 으로 붙입니다.

SELECT json_build_object(
  'measured_at', to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'),
  'db', current_database(),
  'tables', (
    SELECT json_agg(json_build_object(
             'schema', n.nspname,
             'table',  c.relname,
             'kind',   CASE WHEN c.relkind IN ('v', 'm') THEN '뷰' ELSE '표' END,
             'rows',   CASE WHEN c.reltuples < 0 THEN NULL ELSE c.reltuples::bigint END,
             'cols',   (SELECT json_agg(json_build_array(a.attname, pg_catalog.format_type(a.atttypid, a.atttypmod)) ORDER BY a.attnum)
                          FROM pg_catalog.pg_attribute a
                         WHERE a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped))
           ORDER BY n.nspname, c.relname)
      FROM pg_catalog.pg_class c
      JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
     WHERE c.relkind IN ('r', 'p', 'v', 'm')
       AND n.nspname NOT IN ('pg_catalog', 'information_schema') AND n.nspname NOT LIKE 'pg\_%'),
  'enums', (
    SELECT json_object_agg(s, e) FROM (
      SELECT n.nspname AS s,
             json_object_agg(t.typname, (SELECT json_agg(enumlabel ORDER BY enumsortorder) FROM pg_catalog.pg_enum WHERE enumtypid = t.oid)) AS e
        FROM pg_catalog.pg_type t
        JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace
       WHERE t.typtype = 'e'
       GROUP BY n.nspname) x),
  -- mst 거울: 묶음 이름과 묶음별 값 수(값 자체는 코드·라벨이라 개인정보 아님)
  'mst_groups', (SELECT json_agg(g.name ORDER BY g.group_id) FROM mst."FNJ_MST_group" g),
  'mst_values', (SELECT json_object_agg(g.name, (SELECT count(*) FROM mst."FNJ_MST_value" v WHERE v.group_id = g.group_id))
                   FROM mst."FNJ_MST_group" g)
) AS catalog;
