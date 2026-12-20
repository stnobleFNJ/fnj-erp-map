"""전체 시스템 ERD(개발자용) — 분류표 기준.

개발은 분류표의 대분류 › 중분류(모듈) 단위로 하므로, 운영 시스템의 표를 모듈에 배정해
대분류마다 ERD 한 장, 그 안을 모듈별로 나눠 그린다.

근거
  docs/시스템현황/02-schema-pg.md     운영 PG 카탈로그 실측(PK·FK 포함)
  docs/시스템현황/03-schema-legacy.md 레거시 TypeORM 엔티티(코드 기준)
  data/01_대분류.csv · 02_중분류.csv  분류표 v7.x 에서 뽑은 것
  docs/시스템현황/erd-분류배정.csv     표 → 중분류 배정(사람이 고침)
  scripts/code_links.py               마스터·공통코드 ↔ 칸 대응표(build_match.py 와 같이 씀)
                                      코드 칸은 카드에 늘 보이고, 마스터 키(코드 원장 표의 키)는 강조한다
결과
  docs/시스템현황/06-erd.md   (Mermaid)
  docs/시스템현황/erd.html    (단독 화면, scripts/erd_template.html)

관계 세 종류
  FK      : DB 제약(실선)
  값 참조  : FK 없이 같은 값으로 잇는 칸. 칸 이름 규칙(REF_RULES)으로 찾은 추정(점선)
  레거시   : TypeORM 관계 선언(코드 기준)

python scripts/build_erd.py
"""
import csv, fnmatch, json, os, re, sys, time
from collections import Counter, defaultdict

from code_links import L as CODE_LINKS, MASTER_KEYS, MST_KEY, MST_MAP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, 'docs', '시스템현황')
PG_MD = os.path.join(DOC, '02-schema-pg.md')
LG_MD = os.path.join(DOC, '03-schema-legacy.md')
MAP_CSV = os.path.join(DOC, 'erd-분류배정.csv')
MAJOR_CSV = os.path.join(ROOT, 'data', '01_대분류.csv')
MINOR_CSV = os.path.join(ROOT, 'data', '02_중분류.csv')
OUT = os.path.join(DOC, '06-erd.md')
HTML_OUT = os.path.join(DOC, 'erd.html')
TEMPLATE = os.path.join(ROOT, 'scripts', 'erd_template.html')
CODE_JSON = os.path.join(ROOT, 'master-code', 'common_code.json')

LEGACY = 'legacy'
TEACHER = 'legacy.FNJ_teacher'

# FK 가 없는 칸 → 가리키는 표(이름 규칙, 추정). (칸 정규식, 대상 표 id, 대상 칸, 뜻)
REF_RULES = [
    (r'^(?:[a-z]+_)*person_id$', 'iam.FNJ_IAM_person', 'person_id', 'IAM 사람 번호'),
    (r'^(?:legacy_seq|teacher_seq|user_seq)$', TEACHER, 'seq', '레거시 직원·강사 번호'),
    (r'^engagement_slug$', 'registry.FNJ_REG_engagement', 'entity_id', '사업 원장 수행건 id'),
    (r'^registry_entity_id$', 'registry.FNJ_REG_entity', 'id', '사업 원장 id'),
    (r'^site_id$', 'org.FNJ_ORG_site', 'site_id', '사업장'),
    (r'^org_unit_id$', 'org.FNJ_ORG_unit', 'org_unit_id', '조직 단위'),
    (r'^legal_entity_id$', 'org.FNJ_ORG_legal_entity', 'legal_entity_id', '법인'),
    (r'^doc_id$', 'wf.FNJ_WF_doc', 'doc_id', '결재 문서'),
]
# 이름 규칙으로 안 잡히는 다리 연결(04-attendance.md 근거)
EXTRA_REFS = [
    ('org.FNJ_ORG_external_key', 'legacy.FNJ_TEAM_Department', 'source_key', 'id', '레거시 부서 키'),
    ('org.FNJ_ORG_external_key', 'org.FNJ_ORG_unit', 'target_id', 'org_unit_id', '조직 단위'),
    ('legacy.FNJ_employee_attendance', TEACHER, 'user_seq', 'seq', '레거시 직원 번호'),
    ('legacy.FNJ_PM_Assignment', TEACHER, 'user_seq', 'seq', '레거시 직원 번호'),
]
# 레거시 클래스 → 표 이름(03 문서에 빠진 것 중 04 문서로 확인되는 것)
LEGACY_TABLE_HINT = {
    'User': 'FNJ_teacher',
    'Department': 'FNJ_TEAM_Department',
    'TeamProject': 'FNJ_TEAM_TeamProject',
    'Attendance': 'FNJ_employee_attendance',
}
SKIP_TABLES = {'_prisma_migrations'}


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def save(path, text):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    for _ in range(6):
        try:
            os.replace(tmp, path)
            return
        except OSError:
            time.sleep(0.5)
    raise OSError(f'{path} 를 쓰지 못함')


def short_type(t):
    t = (t or '').strip()
    if not t:
        return 'col'
    m = [('character varying', 'varchar'), ('character', 'char'), ('integer', 'int'), ('bigint', 'bigint'),
         ('smallint', 'smallint'), ('uuid', 'uuid'), ('text', 'text'), ('boolean', 'bool'), ('jsonb', 'jsonb'),
         ('json', 'json'), ('date', 'date'), ('timestamp', 'timestamp'), ('numeric', 'numeric'),
         ('bytea', 'bytea'), ('double', 'double')]
    arr = t.endswith('[]')
    base = re.sub(r'\(.*?\)', '', t.replace('[]', '')).strip()
    if 'with time zone' in base:
        s = 'timestamptz'
    else:
        s = next((v for k, v in m if base.startswith(k)), None)
        if s is None:
            s = 'enum' if '.' in base else re.sub(r'\W+', '_', base.split()[0])
    return s + ('_arr' if arr else '')


# ---------- 운영 PG ----------
def parse_pg(text):
    meta = {}
    m = re.search(r'실측: 운영 `erp_iam` 카탈로그 (\S+?)[,.]', text)
    meta['measured'] = m.group(1) if m else '?'
    m = re.search(r'합계: 운영 표·뷰 (\d+)개', text)
    meta['total_declared'] = int(m.group(1)) if m else None
    groups, sdesc = {}, {}
    s1 = text.split('## 1.', 1)[1].split('## 2.', 1)[0]
    for line in s1.splitlines():
        mm = re.match(r'^\| `([a-z_]+)` \|(.*)$', line)
        if mm:
            cells = [c.strip() for c in mm.group(2).split('|')]
            groups[mm.group(1)] = cells[0]
            sdesc[mm.group(1)] = cells[5] if len(cells) > 5 else ''
    sec3 = {}
    s3 = text.split('## 3.', 1)[1].split('## 4.', 1)[0]
    for a, b, n in re.findall(r'^\| `([a-z_]+)` \| `([a-z_]+)` \| (\d+) \|', s3, re.M):
        sec3[(a, b)] = int(n)
    tables = {}
    schema = cur = None
    for line in text.split('## 4.', 1)[1].splitlines():
        m = re.match(r'^### `([a-z_]+)`', line)
        if m:
            schema, cur = m.group(1), None
            continue
        m = re.match(r'^\*\*([^*]+)\*\* \((표|뷰), 추정 ([\d,]+)행\)', line)
        if m and schema:
            cur = {'s': schema, 't': m.group(1), 'kind': m.group(2), 'rows': int(m.group(3).replace(',', '')),
                   'cols': [], 'pk': [], 'fks': []}
            tables[f'{schema}.{m.group(1)}'] = cur
            continue
        if not cur:
            continue
        if line.startswith('- 칸:'):
            for part in line[len('- 칸:'):].split(' · '):
                mm = re.match(r'\s*`([^ `]+)(?: ([^`]*))?`(.*)$', part)
                if mm:
                    cur['cols'].append((mm.group(1), short_type(mm.group(2))))
                    if '🔑' in mm.group(3):
                        cur['pk'].append(mm.group(1))
        elif line.startswith('- FK:'):
            for fk in line[len('- FK:'):].split(';'):
                mm = re.match(r'\s*\(([^)]*)\) → `([a-z_]+)\.([^`]+)`\(([^)]*)\)', fk)
                if mm:
                    cur['fks'].append({'cols': [c.strip() for c in mm.group(1).split(',')],
                                       'to': f'{mm.group(2)}.{mm.group(3)}',
                                       'tocols': [c.strip() for c in mm.group(4).split(',')]})
    return tables, sec3, groups, sdesc, meta


# ---------- 레거시 ----------
def parse_legacy(text):
    ents = []
    module = cur = None
    for line in text.split('## 2.', 1)[1].splitlines():
        m = re.match(r'^### `src/([^`]+)`', line)
        if m:
            module = m.group(1).split('/')[0]
            continue
        m = re.match(r'^\*\*(.+?)\*\* \(class `([^`]+)`, 연결 ([^`]*?), `([^`]+)`\)', line)
        if m:
            tname, cls = m.group(1), m.group(2)
            table = None if 'prefix strategy' in tname else tname
            hinted = False
            if table is None and cls in LEGACY_TABLE_HINT:
                table, hinted = LEGACY_TABLE_HINT[cls], True
            cur = {'cls': cls, 'table': table, 'hinted': hinted, 'mod': module, 'conn': m.group(3),
                   'cols': [], 'pk': [], 'rels': []}
            ents.append(cur)
            continue
        if not cur:
            continue
        if line.startswith('- 칸:'):
            for part in line[len('- 칸:'):].split(' · '):
                mm = re.match(r'\s*`([^ `]+)(?: ([^`]*))?`(.*)$', part)
                if mm:
                    cur['cols'].append((mm.group(1), short_type(mm.group(2))))
                    if '🔑' in mm.group(3):
                        cur['pk'].append(mm.group(1))
        elif line.startswith('- 관계:'):
            for r in line[len('- 관계:'):].split(','):
                mm = re.match(r'\s*(ManyToOne|OneToMany|OneToOne|ManyToMany)→(\w+)', r)
                if mm:
                    cur['rels'].append((mm.group(1), mm.group(2)))
    return ents


# ---------- 분류표·배정 ----------
def load_taxonomy():
    majors = []
    with open(MAJOR_CSV, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            majors.append({'code': r['코드'], 'area': r['영역'], 'name': r['대분류'], 'does': r['하는 일']})
    mods = []
    with open(MINOR_CSV, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            mods.append({'code': r['코드'], 'major': r['코드'][:2], 'name': r['중분류'], 'does': r['하는 일'],
                         'state': r['현재 상태'], 'erp': r['현재 ERP'], 'stage': r['권장 단계'],
                         'move': r['이관 방식']})
    return majors, mods


def load_map():
    rules = []
    with open(MAP_CSV, encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.reader(f), 1):
            if not r or not r[0].strip() or r[0].startswith('#') or r[0] == '대상':
                continue
            rules.append({'pat': r[0].strip(), 'code': r[1].strip(), 'why': (r[2] if len(r) > 2 else '').strip(),
                          'line': i})
    return rules


def load_code_names():
    with open(CODE_JSON, encoding='utf-8') as f:
        cc = json.load(f)
    names = {}
    for r in cc['reserved']:
        names.setdefault(r['no'], r['name'])
    for g in cc['groups']:
        names[g['code']] = g['name']
    names['MST'] = '마스터 코드 거울(mst)'
    return names


def resolve_col(ref, T):
    """'스키마.표.칸' → (표 id, 칸). 표 이름은 FNJ_ 접두어·끝부분만 적어도 된다(그 스키마에서 하나일 때)"""
    sch, tbl, col = ref.split('.')
    for pred in (lambda t: t['t'] == tbl, lambda t: t['t'] == 'FNJ_' + tbl, lambda t: t['t'].endswith('_' + tbl)):
        c = [tid for tid, t in T.items() if t['s'] == sch and pred(t)]
        if len(c) == 1:
            return (c[0], col) if col in dict(T[c[0]]['cols']) else None
        if c:
            return None
    return None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pg, sec3, groups, sdesc, meta = parse_pg(read(PG_MD))
    lg = parse_legacy(read(LG_MD))
    majors, mods = load_taxonomy()
    rules = load_map()
    modset = {m['code'] for m in mods}
    bad_codes = [r for r in rules if r['code'] not in modset]

    # 표 모으기
    T = {}
    for tid, t in pg.items():
        if t['t'] in SKIP_TABLES or t['kind'] != '표':
            continue
        T[tid] = {'id': tid, 's': t['s'], 't': t['t'], 'rows': t['rows'], 'cols': t['cols'], 'pk': t['pk'],
                  'fks': t['fks'], 'sys': t['s']}
    cls_id = {}
    for e in lg:
        label = e['table'] or e['cls']
        lid = f'legacy.{label}'
        if lid in T:
            lid += '@' + e['mod']
        T[lid] = {'id': lid, 's': LEGACY, 't': lid[len('legacy.'):], 'rows': None, 'cols': e['cols'],
                  'pk': e['pk'], 'fks': [], 'sys': 'legacy', 'cls': e['cls'], 'mod': e['mod'], 'conn': e['conn'],
                  'named': int(bool(e['table']) and not e['hinted']), 'hinted': int(e['hinted']), 'rels': e['rels']}
        cls_id.setdefault(e['cls'], lid)

    # 연결
    E = []
    for tid, t in T.items():
        for fk in t['fks']:
            E.append({'f': tid, 't': fk['to'], 'k': 'fk', 'l': ','.join(fk['cols']), 'tl': ','.join(fk['tocols']),
                      'one': int(set(fk['cols']) == set(t['pk']))})
    for tid, t in T.items():
        if t['s'] == LEGACY:
            continue
        fkcols = {c for fk in t['fks'] for c in fk['cols']}
        for col, _ in t['cols']:
            if col in fkcols:
                continue
            for rx, target, tcol, why in REF_RULES:
                if re.match(rx, col):
                    if target != tid and target in T:
                        E.append({'f': tid, 't': target, 'k': 'ref', 'l': col, 'tl': tcol, 'why': why})
                    break
    for tid, t in T.items():
        for kind, c in t.get('rels', []):
            if kind != 'OneToMany' and c in cls_id:
                E.append({'f': tid, 't': cls_id[c], 'k': 'orm', 'l': kind})
    for f, t_, l, tl, why in EXTRA_REFS:
        if f in T and t_ in T and not any(x['f'] == f and x['t'] == t_ and x['l'] == l for x in E):
            E.append({'f': f, 't': t_, 'k': 'ref', 'l': l, 'tl': tl, 'why': why})
    missing_targets = sorted({x['t'] for x in E if x['t'] not in T})
    E = [x for x in E if x['f'] in T and x['t'] in T]
    for x in E:
        for col in (x.get('l') or '').split(','):
            pass
    # 칸 표시(FK·값)
    for tid, t in T.items():
        fkc = {c for x in E if x['f'] == tid and x['k'] == 'fk' for c in x['l'].split(',')}
        rfc = {x['l'] for x in E if x['f'] == tid and x['k'] == 'ref'}
        t['colsx'] = [[c, ty, int(c in t['pk']), int(c in fkc), int(c in rfc), [], 0] for c, ty in t['cols']]

    # 마스터·공통코드 칸 (scripts/code_links.py) — 카드에 반드시 보이고 코드 번호를 단다
    code_names = load_code_names()
    code_miss = []
    def colref(ref):
        hit = resolve_col(ref, T)
        if not hit:
            code_miss.append(ref)
            return None
        tid, col = hit
        return next(c for c in T[tid]['colsx'] if c[0] == col), tid
    for cid, ref, lv, note in CODE_LINKS:
        r = colref(ref)
        if r and not any(x[0] == cid for x in r[0][5]):
            r[0][5].append([cid, lv])
    for tid in T:
        T[tid]['mk'] = []
    for cid, ref in MASTER_KEYS:
        r = colref(ref)
        if r:
            r[0][6] = 1
            r[0][5][:] = [[cid, 1]] + [x for x in r[0][5] if x[0] != cid]
            if cid not in T[r[1]]['mk']:
                T[r[1]]['mk'].append(cid)
    mst_codes = sorted({c for v in MST_MAP.values() for c in v})
    r = colref(MST_KEY)
    if r:
        r[0][6] = 1
        T[r[1]]['mk'].append('MST')
    for tid, t in T.items():
        if t['s'] == 'mst' and 'MST' not in t['mk']:
            t['mk'].append('MST')
    # 마스터 표를 FK·값 참조로 가리키는 칸 = 그 마스터 코드를 키로 쓰는 칸(4: 키 참조)
    for x in E:
        tgt = T[x['t']]
        if x['k'] == 'orm' or not tgt['mk'] or 'MST' in tgt['mk'] or x['f'] == x['t'] or ',' in (x.get('l') or ''):
            continue
        col = next((c for c in T[x['f']]['colsx'] if c[0] == x['l']), None)
        if col is None or col[6]:
            continue
        for cid in tgt['mk']:
            if not any(y[0] == cid for y in col[5]):
                col[5].append([cid, 4])
    for t in T.values():
        t['colsx'].sort(key=lambda c: (-c[6], -c[2], not c[5]))   # 마스터 키 → PK → 코드 칸 → 나머지(원래 순서)
    code_used = sorted({x[0] for t in T.values() for c in t['colsx'] for x in c[5]} | set(mst_codes))

    # 배정
    unassigned = []
    used_rules = Counter()
    for tid, t in T.items():
        name = tid.split('@')[0]
        alt = f'legacy.{t["cls"]}' if t['s'] == LEGACY else None
        hit = next((r for r in rules if fnmatch.fnmatchcase(name, r['pat']) or
                    (alt and fnmatch.fnmatchcase(alt, r['pat']))), None)
        if hit and hit['code'] in modset:
            t['m'], t['why'] = hit['code'], hit['why']
            used_rules[hit['line']] += 1
        else:
            t['m'], t['why'] = None, ''
            unassigned.append(tid)
    unused = [r for r in rules if used_rules[r['line']] == 0]

    # 검증: 02 문서 3절(스키마 사이 FK) 대조
    cross = Counter((x['f'].split('.')[0], x['t'].split('.')[0]) for x in E
                    if x['k'] == 'fk' and x['f'].split('.')[0] != x['t'].split('.')[0])
    fk_all = sum(len(t['fks']) for t in pg.values())
    cross_all = Counter()
    for tid, t in pg.items():
        for fk in t['fks']:
            if fk['to'].split('.')[0] != t['s']:
                cross_all[(t['s'], fk['to'].split('.')[0])] += 1
    mism = [(k, sec3.get(k, 0), cross_all.get(k, 0)) for k in set(sec3) | set(cross_all)
            if sec3.get(k, 0) != cross_all.get(k, 0)]

    major = {m['code']: m for m in majors}
    mod = {m['code']: m for m in mods}
    tm = lambda tid: T[tid]['m']
    mj = lambda tid: (T[tid]['m'] or '??')[:2]

    # 모듈별 표
    by_mod = defaultdict(list)
    for tid, t in T.items():
        if t['m']:
            by_mod[t['m']].append(tid)

    # ---------- 웹 데이터 ----------
    model = {
        'measured': meta['measured'], 'built': time.strftime('%Y-%m-%d %H:%M'),
        'counts': {'pg': len(pg), 'pg_declared': meta['total_declared'],
                   'tables': sum(1 for t in T.values() if t['s'] != LEGACY),
                   'legacy': sum(1 for t in T.values() if t['s'] == LEGACY),
                   'legacy_named': sum(1 for t in T.values() if t['s'] == LEGACY and (t['named'] or t['hinted'])),
                   'fk': fk_all, 'ref': sum(1 for x in E if x['k'] == 'ref'),
                   'orm': sum(1 for x in E if x['k'] == 'orm'),
                   'assigned': sum(1 for t in T.values() if t['m']), 'unassigned': len(unassigned),
                   'mods': len(mods), 'mods_used': len(by_mod), 'sec3_ok': int(not mism),
                   'master_tables': sum(1 for t in T.values() if t['mk']),
                   'code_cols': sum(1 for t in T.values() for c in t['colsx'] if c[5] and not c[6]),
                   'codes_used': len(code_used)},
        'codes': {k: code_names.get(k, k) for k in code_used + ['MST']},
        'mst_codes': mst_codes,
        'majors': majors, 'mods': mods,
        'schemas': [{'s': s, 'g': groups.get(s, ''), 'desc': sdesc.get(s, ''),
                     'n': sum(1 for t in T.values() if t['s'] == s)} for s in sorted({t['s'] for t in T.values()} - {LEGACY})],
        'tables': [{'id': t['id'], 's': t['s'], 't': t['t'], 'rows': t['rows'], 'm': t['m'], 'why': t['why'],
                    'cols': t['colsx'], 'mk': t['mk'], **({'cls': t['cls'], 'mod': t['mod'], 'conn': t['conn'], 'named': t['named'],
                                            'hinted': t['hinted']} if t['s'] == LEGACY else {})}
                   for t in sorted(T.values(), key=lambda x: ((x['m'] or 'ZZ'), x['s'] == LEGACY, x['id']))],
        'edges': E,
        'rules': [{'rx': rx, 'to': to, 'col': c, 'why': why} for rx, to, c, why in REF_RULES],
    }
    html = read(TEMPLATE).replace('/*DATA*/null', json.dumps(model, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    save(HTML_OUT, html)

    # ---------- md ----------
    out = []
    w = out.append

    def mname(tid):
        t = T[tid]
        code = (t['m'] or 'XX-00').replace('-', '_')
        nm = ('L_' if t['s'] == LEGACY else t['s'] + '__') + t['t']
        return re.sub(r'[^A-Za-z0-9_]', '_', f'{code}__{nm}')

    def cstr(codes):
        return ', '.join(f'{c} {code_names.get(c, c)}' + (' 후보' if lv == 3 else ' 키 참조' if lv == 4 else '') for c, lv in codes).replace('"', "'")

    def label(tid):
        t = T[tid]
        return f'레거시 `{t["t"]}`' if t['s'] == LEGACY else f'`{tid}`'

    w('# 전체 시스템 ERD — 분류표 기준 (개발자용)\n')
    w(f'> 만든 날 {time.strftime("%Y-%m-%d")} · `python scripts/build_erd.py` 가 만든다(손으로 고치지 않는다). 화면으로 보려면 [erd.html](erd.html).\n>')
    w('> **기준**: 개발은 분류표의 **대분류 › 중분류(모듈)** 단위로 한다. 그래서 운영 시스템의 표를 모듈에 배정해 대분류마다 ERD 를 그렸다. '
      '배정은 [erd-분류배정.csv](erd-분류배정.csv)(초안, 개발 담당이 확인해 고친다).\n>')
    w(f'> **근거**: 운영 PG [02-schema-pg.md](02-schema-pg.md)(카탈로그 실측 {meta["measured"]}, PK·FK 포함) · '
      '레거시 [03-schema-legacy.md](03-schema-legacy.md)(nest TypeORM 엔티티, **DB 실측 아님**) · 분류표 `data/01_대분류.csv`·`02_중분류.csv`.\n')

    w('## 읽는 법\n')
    w('| 표시 | 뜻 | 확실한 정도 |')
    w('|---|---|---|')
    w('| 엔티티 이름 `HR_04__hr__FNJ_HR_attendance` | `중분류 코드__스키마__표`. 레거시는 `중분류__L_표` | 배정은 초안 |')
    w('| 실선 `--` | **FK** (DB 제약) · 레거시는 TypeORM 관계 선언 | 실측 · 코드 기준 |')
    w('| 점선 `..` | **값 참조**: FK 없이 같은 값으로 잇는 칸(칸 이름 규칙) | **추정** |')
    w('| `PK` `FK` | 칸은 키와 연결에 쓰는 것만 적었다(사내지식 다이어그램 표준) | |')
    w('| `"★마스터 키 M03 …"` | **마스터 표**의 키: 이 표가 우리 마스터·공통코드의 원장(사전)이고 이 칸이 코드 값이다 | 사람이 판단(code_links.py) |')
    w('| `"코드 M03 …"` | **마스터·공통코드 칸**: 우리 코드 값을 담는 칸. 키가 아니어도 반드시 적는다. `후보` 는 쪼갬이 달라 확인 필요, `키 참조` 는 마스터 표를 FK·값 참조로 가리키는 칸 | 사람이 판단(code_links.py) · 키 참조는 FK 에서 |\n')

    w('## 숫자\n')
    c = model['counts']
    w('| 항목 | 값 |')
    w('|---|---|')
    w(f'| 운영 PG 표 (표·뷰 {c["pg"]}개 중 이관용·뷰 뺌, 02 문서 합계 {c["pg_declared"]}) | {c["tables"]} |')
    w(f'| 레거시 엔티티 | {c["legacy"]} |')
    w(f'| 모듈에 배정한 표 / 못 한 표 | {c["assigned"]} / {c["unassigned"]} |')
    w(f'| 표가 있는 모듈 / 분류표 중분류 | {c["mods_used"]} / {c["mods"]} |')
    w(f'| FK · 값 참조(추정) · 레거시 관계 | {c["fk"]} · {c["ref"]} · {c["orm"]} |')
    w(f'| 마스터 표 · 마스터·공통코드 칸 · 쓰이는 코드 | {c["master_tables"]} · {c["code_cols"]} · {c["codes_used"]} |')
    w(f'| 02 문서 3절(스키마 사이 FK)과 대조 | {"일치" if not mism else "다름"} |\n')

    # 1. 분류 지도
    w('## 1. 분류 지도 — 대분류 사이 연결\n')
    w('모듈을 만들 때 다른 대분류의 어느 표에 기대는지 보여 준다. 굵은 실선 = FK·레거시 관계, 점선 = 값 참조(추정). 같은 대분류 안 연결은 뺐다.\n')
    medge = defaultdict(lambda: [0, 0])
    for x in E:
        a, b = mj(x['f']), mj(x['t'])
        if a != b and '??' not in (a, b):
            medge[(a, b)][0 if x['k'] != 'ref' else 1] += 1
    used_major = [m for m in majors if any(k.startswith(m['code'] + '-') for k in by_mod)]
    w('```mermaid')
    w('flowchart LR')
    for i, area in enumerate(dict.fromkeys(m['area'] for m in majors)):
        w(f'  subgraph A{i}["{area}"]')
        for m in majors:
            if m['area'] == area:
                n = sum(len(v) for k, v in by_mod.items() if k.startswith(m['code'] + '-'))
                w(f'    {m["code"]}["{m["code"]} {m["name"]}<br/>표 {n}"]')
        w('  end')
    for (a, b), (fk, rf) in sorted(medge.items()):
        if fk:
            w(f'  {a} ==>|{fk}| {b}')
        if rf:
            w(f'  {a} -.->|{rf}| {b}')
    w('```\n')
    w('| 대분류 | 모듈(중분류) | 표가 있는 모듈 | 새 시스템 표 | 레거시 표 | 다른 대분류로 나가는 연결 | 들어오는 연결 |')
    w('|---|---|---|---|---|---|---|')
    for m in majors:
        ms = [x for x in mods if x['major'] == m['code']]
        ids = [t for k in ms for t in by_mod.get(k['code'], [])]
        outn = sum(sum(v) for (a, b), v in medge.items() if a == m['code'])
        inn = sum(sum(v) for (a, b), v in medge.items() if b == m['code'])
        w(f'| **{m["code"]}** {m["name"]} | {len(ms)} | {sum(1 for k in ms if by_mod.get(k["code"]))} | '
          f'{sum(1 for t in ids if T[t]["s"] != LEGACY)} | {sum(1 for t in ids if T[t]["s"] == LEGACY)} | {outn or ""} | {inn or ""} |')
    w('')

    w('### 대분류별 마스터·공통코드\n')
    w('그 대분류의 표가 담거나 가리키는 우리 코드. ★ 원장 = 그 코드의 마스터 표가 이 대분류에 있음, 값 = 코드 값을 칸에 담음, '
      '키 참조 = 마스터 표를 FK·값 참조로 가리킴, 후보 = 쪼갬이 달라 확인 필요. 코드별 칸은 4절.\n')
    w('| 대분류 | ★ 원장 | 값 | 키 참조 | 후보 |')
    w('|---|---|---|---|---|')
    for m in majors:
        g = {1: set(), 2: set(), 3: set(), 4: set()}
        for t in T.values():
            if not (t['m'] or '').startswith(m['code'] + '-'):
                continue
            for col in t['colsx']:
                for cid, lv in col[5]:
                    g[1 if col[6] and lv == 1 else lv].add(cid)
            if 'MST' in t['mk']:
                g[1] |= set(mst_codes)
        g[2] -= g[1]; g[4] -= g[1] | g[2]; g[3] -= g[1] | g[2] | g[4]
        if any(g.values()):
            f = lambda k: ', '.join(f'{code_names.get(x, x)} `{x}`' for x in sorted(g[k])) or '—'
            w(f'| **{m["code"]}** {m["name"]} | {f(1)} | {f(2)} | {f(4)} | {f(3)} |')
    w('')

    # 2. 모듈 배정
    w('## 2. 모듈별 표 배정\n')
    w('분류표의 중분류 하나가 개발 모듈 하나다. **현재 ERP** 는 분류표 Q열 값이고, 표 배정과 어긋나면 ⚠ 를 붙였다.\n')
    w('- ⚠ 표 있음: 분류표는 `없음` 인데 운영 시스템에 표가 있다(분류표나 배정을 고칠 후보)')
    w('- ⚠ 표 없음: 분류표는 `있음`·`일부` 인데 배정된 표가 없다(다른 시스템·엑셀에 있거나 배정이 빠짐)\n')
    for m in majors:
        ms = [x for x in mods if x['major'] == m['code']]
        w(f'### {m["code"]} {m["name"]}\n')
        w('| 모듈 | 이름 | 현재 ERP | 권장 단계 | 새 시스템 표 | 레거시 표 |')
        w('|---|---|---|---|---|---|')
        for k in ms:
            ids = sorted(by_mod.get(k['code'], []))
            nw = [t for t in ids if T[t]['s'] != LEGACY]
            lgx = [t for t in ids if T[t]['s'] == LEGACY]
            warn = ''
            if ids and k['erp'] == '없음':
                warn = ' ⚠ 표 있음'
            elif not ids and k['erp'] in ('있음', '일부', '있음·AI창구'):
                warn = ' ⚠ 표 없음'
            w(f'| {k["code"]} | {k["name"]} | {k["erp"]}{warn} | {k["stage"]} | '
              f'{", ".join(f"`{t}`" for t in nw) or "—"} | {", ".join(f"`{T[t]["t"]}`" for t in lgx) or "—"} |')
        w('')

    # 3. 대분류별 ERD
    w('## 3. 대분류별 ERD\n')
    w('그 대분류의 표(엔티티 이름 앞 코드가 모듈) + 밖에서 가리키는 표(이름만). 칸은 PK·FK·값 참조 칸만.\n')
    for m in used_major:
        own = [t for t in T if (T[t]['m'] or '').startswith(m['code'] + '-')]
        ownset = set(own)
        es = [x for x in E if x['f'] in ownset]
        outside = sorted({x['t'] for x in es if x['t'] not in ownset})
        mused = sorted({T[t]['m'] for t in own})
        w(f'### {m["code"]} {m["name"]}\n')
        w('모듈: ' + ' · '.join(f'**{k}** {mod[k]["name"]}({len(by_mod[k])})' for k in mused) + '\n')
        w('```mermaid')
        w('erDiagram')
        if len(own) > 12:
            w('  direction LR')
        for tid in sorted(own, key=lambda x: (T[x]['m'], x)):
            t = T[tid]
            attrs = []
            for cname, ty, pk, fk, rf, codes, mk in t['colsx']:
                if pk or fk or rf or codes or mk:
                    keys = ', '.join(k for k, v in (('PK', pk), ('FK', fk)) if v)
                    notes = []
                    if mk:
                        notes.append('★마스터 키 ' + (cstr(codes) if codes else '마스터 코드 거울'))
                    elif codes:
                        notes.append('코드 ' + cstr(codes))
                    if rf and not fk:
                        r = next(x for x in E if x['f'] == tid and x['k'] == 'ref' and x['l'] == cname)
                        notes.append(f'값→{r["t"]}')
                    note = f' "{" · ".join(notes)}"' if notes else ''
                    attrs.append(f'    {ty} {cname}' + (' ' + keys if keys else '') + note)
            w(f'  {mname(tid)} {{')
            for a in attrs or ['    _ no_key']:
                w(a)
            w('  }')
        for o in outside:
            w(f'  {mname(o)} {{\n    _ outside\n  }}')
        for x in es:
            if x['k'] == 'ref':
                w(f'  {mname(x["t"])} ||..o{{ {mname(x["f"])} : "{x["l"]} (값)"')
            elif x['k'] == 'orm':
                w(f'  {mname(x["t"])} ||--o{{ {mname(x["f"])} : "{x["l"]}"')
            else:
                w(f'  {mname(x["t"])} {"||--o|" if x.get("one") else "||--o{"} {mname(x["f"])} : "{x["l"]}"')
        w('```\n')

    # 4. 마스터·공통코드
    w('## 4. 마스터·공통코드 칸\n')
    w('우리 마스터·공통코드(`master-code/common_code.json`)가 어느 모듈의 어느 칸에 들어가는지. ★ 는 그 코드의 원장인 **마스터 표의 키**. '
      '도메인 표는 `mst` 에 FK 를 걸지 않으므로 이 칸들은 ERD 선으로는 안 보인다 — 개발할 때 코드 값을 이 사전에 맞춘다. '
      '대응표는 [code_links.py](../../scripts/code_links.py)(코드 반영 분포도 [05-코드매칭.md](05-코드매칭.md)와 같은 표).\n')
    w('| 코드 | 이름 | 마스터 키(원장) | 쓰는 칸 (모듈) |')
    w('|---|---|---|---|')
    for cid in code_used:
        keys, uses = [], []
        for tid in sorted(T):
            for col in T[tid]['colsx']:
                hit = next((x for x in col[5] if x[0] == cid), None)
                if not hit:
                    continue
                ref = f'`{tid}.{col[0]}`'
                if col[6]:
                    keys.append(f'★ {ref} ({T[tid]["m"] or "?"})')
                else:
                    uses.append(f'{ref} ({T[tid]["m"] or "?"}){" 후보" if hit[1] == 3 else " → 키 참조" if hit[1] == 4 else ""}')
        if cid in mst_codes:
            keys.insert(0, '★ `mst.FNJ_MST_value.code` (SY-01)')
        w(f'| `{cid}` | {code_names.get(cid, cid)} | {"<br/>".join(keys) or "—"} | {"<br/>".join(uses) or "—"} |')
    w('')

    # 5. 다리
    w('## 5. 레거시 ↔ 새 시스템 다리\n')
    w('사람 번호가 둘(레거시 `FNJ_teacher.seq` / IAM `person_id`), 조직이 둘(레거시 부서 / `org.unit`)이라 다리 표로 잇는다. '
      '레거시 번호를 아직 쓰는 새 시스템 표도 함께 그렸다.\n')
    bridge = {'iam.FNJ_IAM_teacher_link', 'org.FNJ_ORG_external_key', 'iam.FNJ_IAM_person', 'org.FNJ_ORG_unit',
              TEACHER, 'legacy.FNJ_TEAM_Department', 'legacy.FNJ_TEAM_TeamProject', 'legacy.FNJ_PM_Assignment',
              'legacy.FNJ_employee_attendance'}
    bridge |= {x['f'] for x in E if x['t'].startswith('legacy.') and not x['f'].startswith('legacy.')}
    bridge &= set(T)
    w('```mermaid')
    w('erDiagram')
    w('  direction LR')
    for tid in sorted(bridge):
        t = T[tid]
        attrs = [f'    {ty} {cn}' + (' PK' if pk else ' FK' if fk else '') for cn, ty, pk, fk, rf, _, _ in t['colsx']
                 if pk or (fk and any(x['f'] == tid and x['t'] in bridge and cn in x['l'].split(',') for x in E))
                 or (rf and any(x['f'] == tid and x['t'] in bridge and x['l'] == cn for x in E))]
        w(f'  {mname(tid)} {{')
        for a in attrs or ['    _ no_key']:
            w(a)
        w('  }')
    for x in E:
        if x['f'] in bridge and x['t'] in bridge:
            line = '..' if x['k'] == 'ref' else '--'
            w(f'  {mname(x["t"])} ||{line}o{{ {mname(x["f"])} : "{x["l"]}{" (값)" if x["k"] == "ref" else ""}"')
    w('```\n')

    # 규칙·확인
    w('## 값 참조 규칙\n')
    w('FK 가 없는 칸 중 이름이 아래와 맞는 것을 점선으로 그렸다. **추정**이므로 nest `prisma/DOMAINS.md` 연결 칸으로 확인한다.\n')
    w('| 칸 이름 | 가리키는 표 | 뜻 | 찾은 수 |')
    w('|---|---|---|---|')
    for rx, to, col, why in REF_RULES:
        n = sum(1 for x in E if x['k'] == 'ref' and x['t'] == to and re.match(rx, x['l']))
        w(f'| `{rx}` | `{to}`.{col} | {why} | {n} |')
    w('')
    w('## 확인할 것\n')
    w('1. **모듈 배정**([erd-분류배정.csv](erd-분류배정.csv))은 초안이다. 모듈 담당이 자기 모듈 표가 맞는지 확인하고 CSV 를 고친 뒤 다시 만든다.')
    w('2. **⚠ 표시**(2절): 분류표 `현재 ERP` 값과 실제 표가 어긋나는 모듈. 분류표를 고칠 일이면 `/new-version` 으로.')
    w('3. **값 참조(점선)** 를 코드로 확정·삭제한다.')
    w('4. **레거시 표 이름**: 03 문서에서 클래스 이름만 남은 엔티티는 MariaDB 실측이 필요하다.')
    if unassigned:
        w(f'5. **배정 못 한 표** {len(unassigned)}개: ' + ', '.join(f'`{x}`' for x in sorted(unassigned)))
    w('')
    save(OUT, '\n'.join(out))

    print(f'PG 표 {c["tables"]} · 레거시 {c["legacy"]} · 배정 {c["assigned"]} / 못함 {c["unassigned"]} · '
          f'모듈 {c["mods_used"]}/{c["mods"]} · FK {c["fk"]} · 값 {c["ref"]} · 레거시 관계 {c["orm"]}')
    print('3절 대조:', '일치' if not mism else mism)
    for r in bad_codes:
        print(f'⚠ 배정 CSV {r["line"]}줄: 분류표에 없는 코드 {r["code"]}')
    for r in unused:
        print(f'· 배정 CSV {r["line"]}줄 {r["pat"]}: 맞는 표 없음')
    if unassigned:
        print('⚠ 배정 못 한 표:', ', '.join(sorted(unassigned)))
    for r in code_miss:
        print('⚠ code_links.py 칸을 ERD 표에서 못 찾음:', r)
    if missing_targets:
        print('FK 대상 없음:', missing_targets)
    print('→', os.path.relpath(OUT, ROOT), '+', os.path.relpath(HTML_OUT, ROOT))


if __name__ == '__main__':
    main()
