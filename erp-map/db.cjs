'use strict';
// FNJ ERP Map 데이터베이스 — 표 이름은 모두 ERP_ 로 시작
// 서버(server.cjs)가 이 파일로 분류·이력·계정을 읽고 씁니다.
// 단독 실행: node db.cjs  → data/FNJ_ERP.sqlite 를 만들고(없으면 seed.json으로 채움) 개수를 보여 줌
const {DatabaseSync}=require('node:sqlite'),fs=require('node:fs'),path=require('node:path');
const Model=require('./core.js');

const FILE='FNJ_ERP.sqlite';
// 앱 속성 → 표 열. desc·group은 SQL 예약어라 이름을 바꿈
const COLS={
 large:[['code','code'],['zone','zone'],['name','name'],['desc','description']],
 middle:[['code','code'],['parent','parent'],['name','name'],['desc','description']],
 small:[['code','code'],['parent','parent'],['name','name'],['desc','description'],['group','biz_group'],['state','state'],['phase','phase'],['way','way'],['usage','usage'],['source','source'],['dev','dev'],['assignee','assignee'],['note','note']]
};
const TABLE={large:'ERP_LARGE',middle:'ERP_MIDDLE',small:'ERP_SMALL'};

const SCHEMA=`
CREATE TABLE IF NOT EXISTS ERP_META(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS ERP_USERS(id TEXT PRIMARY KEY, name TEXT, role TEXT, pass TEXT, disabled INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS ERP_LARGE(
 code TEXT PRIMARY KEY, zone TEXT NOT NULL, name TEXT NOT NULL, description TEXT NOT NULL, sort INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ERP_MIDDLE(
 code TEXT PRIMARY KEY, parent TEXT NOT NULL REFERENCES ERP_LARGE(code), name TEXT NOT NULL, description TEXT NOT NULL, sort INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ERP_SMALL(
 code TEXT PRIMARY KEY, parent TEXT NOT NULL REFERENCES ERP_MIDDLE(code), name TEXT NOT NULL, description TEXT NOT NULL,
 biz_group TEXT NOT NULL, state TEXT NOT NULL, phase TEXT NOT NULL, way TEXT NOT NULL,
 usage TEXT NOT NULL,                                     -- 국가사업·CX·일반사업 3자리: 2 핵심(●) 1 함께 씀(○) 0 없음
 usage_national TEXT GENERATED ALWAYS AS (substr(usage,1,1)) VIRTUAL,
 usage_cx       TEXT GENERATED ALWAYS AS (substr(usage,2,1)) VIRTUAL,
 usage_general  TEXT GENERATED ALWAYS AS (substr(usage,3,1)) VIRTUAL,
 source TEXT NOT NULL, dev TEXT NOT NULL, assignee TEXT NOT NULL, note TEXT NOT NULL, sort INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS ERP_MIDDLE_PARENT ON ERP_MIDDLE(parent);
CREATE INDEX IF NOT EXISTS ERP_SMALL_PARENT ON ERP_SMALL(parent);
CREATE TABLE IF NOT EXISTS ERP_LOG(
 id INTEGER PRIMARY KEY, type TEXT NOT NULL, by_name TEXT, time TEXT, level TEXT, code TEXT,
 entry TEXT NOT NULL);                                    -- 앱이 쓰는 기록 한 건 전체(JSON)
CREATE INDEX IF NOT EXISTS ERP_LOG_CODE ON ERP_LOG(code);
CREATE TABLE IF NOT EXISTS ERP_PENDING(id INTEGER PRIMARY KEY REFERENCES ERP_LOG(id), sort INTEGER NOT NULL);
-- 마스터코드 설정 탭에서 받은 입력. 반영 여부는 분류표 저장소에서 정함(scripts/master_inbox.py → 동기화 키로 status를 바꿈)
CREATE TABLE IF NOT EXISTS ERP_MASTER_INPUT(
 id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,   -- 값 추가 · 고침 · 새 묶음
 grp TEXT NOT NULL, value TEXT NOT NULL, area TEXT NOT NULL DEFAULT '', codes TEXT NOT NULL DEFAULT '', reason TEXT NOT NULL DEFAULT '',
 by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT '검토 대기',                   -- 검토 대기 · 반영 · 반려
 decision TEXT NOT NULL DEFAULT '', decided TEXT NOT NULL DEFAULT '');
-- 마스터코드 '확인할 것' 질문에 대한 응답(질문 키 = master-code/check_questions.csv의 키). 저장소로는 master_inbox.py answers로 받아 감
CREATE TABLE IF NOT EXISTS ERP_MASTER_ANSWER(
 id INTEGER PRIMARY KEY AUTOINCREMENT, qkey TEXT NOT NULL, choice TEXT NOT NULL DEFAULT '', answer TEXT NOT NULL DEFAULT '',
 by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL);
-- 사내 결정(docs/결정, 결정_목록.json)에 대한 검토 의견. 지우거나 고치지 않고 쌓음(검토자 계정·권한·시각이 이력)
CREATE TABLE IF NOT EXISTS ERP_DECISION_REVIEW(
 id INTEGER PRIMARY KEY AUTOINCREMENT, dno TEXT NOT NULL, choice TEXT NOT NULL DEFAULT '', org TEXT NOT NULL DEFAULT '', opinion TEXT NOT NULL DEFAULT '',
 by_id TEXT NOT NULL, by_name TEXT NOT NULL, by_role TEXT NOT NULL DEFAULT '', created TEXT NOT NULL);
-- 결정마다 검토가 끝났는지 사람이 바꾼 판단(자동 판단은 review.js가 의견을 읽어 함). last = 그때 마지막 의견 번호, 뒤에 새 의견이 오면 풀림
CREATE TABLE IF NOT EXISTS ERP_DECISION_MARK(
 id INTEGER PRIMARY KEY AUTOINCREMENT, dno TEXT NOT NULL, state TEXT NOT NULL DEFAULT '', last INTEGER NOT NULL, note TEXT NOT NULL DEFAULT '',
 by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL);
-- 업무 책임자·개발 담당 배정(설계 산출물 화면). ref = 결정 번호·대분류·중분류 코드. 고치지 않고 쌓으며 지금 값은 ref마다 마지막 줄
CREATE TABLE IF NOT EXISTS ERP_DUTY(
 id INTEGER PRIMARY KEY AUTOINCREMENT, ref TEXT NOT NULL, owner TEXT NOT NULL DEFAULT '', deputy TEXT NOT NULL DEFAULT '', dev TEXT NOT NULL DEFAULT '',
 due TEXT NOT NULL DEFAULT '', note TEXT NOT NULL DEFAULT '', by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL);
-- 코드 반영 분포도(/match)의 '운영 PG 다시 읽기' 요청. 사내망 PC의 scripts/refresh_match.py가 동기화 키로 받아 처리하고 상태를 바꿈(대기 → 완료·실패)
CREATE TABLE IF NOT EXISTS ERP_MATCH_REQUEST(
 id INTEGER PRIMARY KEY AUTOINCREMENT, by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT '대기', note TEXT NOT NULL DEFAULT '', done TEXT NOT NULL DEFAULT '');
-- 사람이 읽기 좋은 보기: 세분류에 대·중분류 이름과 사업 구분 기호를 붙임
CREATE VIEW IF NOT EXISTS ERP_V_SMALL AS
SELECT s.code AS 코드, l.code AS 대분류코드, l.name AS 대분류, l.zone AS 영역, m.code AS 중분류코드, m.name AS 중분류,
 s.name AS 세분류, s.description AS 설명, s.biz_group AS 적용사업군, s.state AS 현재상태, s.phase AS 권장단계, s.way AS 교육방식,
 CASE s.usage_national WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS 국가사업,
 CASE s.usage_cx       WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS CX,
 CASE s.usage_general  WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS 일반사업,
 s.source AS 현재처리처, s.dev AS 개발상태, s.assignee AS 담당자, s.note AS 비고
FROM ERP_SMALL s JOIN ERP_MIDDLE m ON m.code=s.parent JOIN ERP_LARGE l ON l.code=m.parent
ORDER BY l.sort, m.sort, s.sort;
`;

function open(folder){
 fs.mkdirSync(folder,{recursive:true});
 const db=new DatabaseSync(path.join(folder,FILE));
 db.exec('PRAGMA journal_mode=WAL;PRAGMA busy_timeout=5000;');
 rename(db);
 db.exec('PRAGMA foreign_keys=ON;'+SCHEMA);
 return db;
}
// 예전 표 이름(FNJ_ERP_…)으로 만든 DB면 내용을 그대로 두고 이름만 ERP_…로 바꿈
function rename(db){
 const has=n=>!!db.prepare("SELECT 1 FROM sqlite_master WHERE name=?").get(n);
 if(!has('FNJ_ERP_META')||has('ERP_META'))return;
 db.exec('PRAGMA foreign_keys=OFF');
 tx(db,()=>{
  db.exec('DROP VIEW IF EXISTS FNJ_ERP_V_SMALL;DROP INDEX IF EXISTS FNJ_ERP_MIDDLE_PARENT;DROP INDEX IF EXISTS FNJ_ERP_SMALL_PARENT;DROP INDEX IF EXISTS FNJ_ERP_LOG_CODE;');
  for(const t of ['META','USERS','LARGE','MIDDLE','SMALL','LOG','PENDING'])if(has('FNJ_ERP_'+t))db.exec(`ALTER TABLE FNJ_ERP_${t} RENAME TO ERP_${t}`);
 });
}
const meta=(db,key)=>db.prepare('SELECT value FROM ERP_META WHERE key=?').get(key)?.value;
const setMeta=(db,key,value)=>db.prepare('INSERT INTO ERP_META(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value').run(key,String(value));
const rev=db=>Number(meta(db,'rev'));
const ready=db=>meta(db,'rev')!==undefined;

// 표 → 앱 상태 {large,middle,small,log,pending,rev}
function load(db){
 const s={};
 for(const level of Model.levels){
  const cols=COLS[level];
  s[level]=db.prepare(`SELECT ${cols.map(c=>c[1]).join(',')} FROM ${TABLE[level]} ORDER BY sort`).all()
   .map(r=>Object.fromEntries(cols.map(([k,c])=>[k,r[c]])));
 }
 s.log=db.prepare('SELECT entry FROM ERP_LOG ORDER BY id DESC').all().map(r=>JSON.parse(r.entry));
 s.pending=db.prepare('SELECT id FROM ERP_PENDING ORDER BY sort').all().map(r=>r.id);
 s.rev=rev(db);
 return s;
}

// 앱 상태 → 표 (트랜잭션 안에서 부름). 분류는 통째로 다시 쓰고, 기록은 새 것만 더함
function write(db,s){
 for(const level of ['small','middle','large'])db.exec('DELETE FROM '+TABLE[level]);
 for(const level of Model.levels){
  const cols=COLS[level],ins=db.prepare(`INSERT INTO ${TABLE[level]}(${cols.map(c=>c[1]).join(',')},sort) VALUES(${cols.map(()=>'?').join(',')},?)`);
  s[level].forEach((r,i)=>ins.run(...cols.map(([k])=>r[k]),i));
 }
 const last=db.prepare('SELECT max(id) AS id FROM ERP_LOG').get().id||0;
 const ins=db.prepare('INSERT INTO ERP_LOG(id,type,by_name,time,level,code,entry) VALUES(?,?,?,?,?,?,?)');
 for(const e of [...s.log].reverse())if(e.id>last)ins.run(e.id,e.type,e.by??null,e.time??null,e.level??null,e.code??null,JSON.stringify(e));
 db.exec('DELETE FROM ERP_PENDING');
 const pin=db.prepare('INSERT INTO ERP_PENDING(id,sort) VALUES(?,?)');
 s.pending.forEach((id,i)=>pin.run(id,i));
 setMeta(db,'rev',s.rev);
}

function tx(db,fn){
 db.exec('BEGIN IMMEDIATE');
 try{const v=fn();db.exec('COMMIT');return v}catch(e){db.exec('ROLLBACK');throw e}
}

// 처음 열 때 채우기: 예전 서버 파일(fnj.sqlite)이 있으면 그 데이터와 계정을, 없으면 seed.json을 넣음
function fill(db,folder,seed,version){
 if(ready(db))return 'kept';
 const legacy=path.join(folder,'fnj.sqlite');
 let state,from='seed',users=[];
 if(fs.existsSync(legacy)){
  const old=new DatabaseSync(legacy,{readOnly:true});
  try{
   const row=old.prepare('SELECT state FROM map WHERE id=1').get();
   if(row){state=JSON.parse(row.state);from='fnj.sqlite'}
   users=old.prepare('SELECT id,name,role,pass,disabled FROM users').all();
  }catch{}finally{old.close()}
 }
 if(!state){Model.validate(seed);state=Model.init(seed)}
 Model.validate(state);
 tx(db,()=>{
  write(db,state);
  const u=db.prepare('INSERT OR IGNORE INTO ERP_USERS(id,name,role,pass,disabled) VALUES(?,?,?,?,?)');
  for(const r of users)u.run(r.id,r.name,r.role,r.pass,r.disabled);
  setMeta(db,'version',from==='seed'?version:'(예전 서버 데이터)');setMeta(db,'filled_from',from);setMeta(db,'filled_at',new Date().toISOString());
 });
 return from;
}

module.exports={FILE,TABLE,open,load,write,tx,fill,rev,meta};

if(require.main===module){
 const folder=process.env.FNJ_DATA||path.join(__dirname,'data');
 const version=(()=>{try{return fs.readFileSync(path.join(__dirname,'version.txt'),'utf8').trim()}catch{return ''}})();
 const db=open(folder),from=fill(db,folder,require('./seed.json'),version);
 const n=t=>db.prepare('SELECT count(*) AS n FROM '+t).get().n;
 console.log(path.join(folder,FILE)+(from==='kept'?' (이미 있음 — 그대로 둠)':' (채움: '+from+')'));
 console.log(`판 ${meta(db,'version')} · rev ${rev(db)} · 대 ${n('ERP_LARGE')} · 중 ${n('ERP_MIDDLE')} · 세 ${n('ERP_SMALL')} · 기록 ${n('ERP_LOG')} · 승인 대기 ${n('ERP_PENDING')} · 계정 ${n('ERP_USERS')}`);
 db.close();
}
