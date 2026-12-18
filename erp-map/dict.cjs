'use strict';
// 공통코드(Dictionary) — 그룹·상세 2개 표 + 변경 이력. web/_lib/dict.php와 같게 맞춤
// 지우지 않고 '사용 안 함'으로 둠. 전사 마스터(M·C)와 같은 그룹은 만들지 못하게 막음
const fs=require('node:fs'),path=require('node:path');
const source=()=>JSON.parse(fs.readFileSync(path.join(__dirname,'..','master-code','common_code.json'),'utf8'));
const CATEGORY=['진행 상태','판정·등급','사유','종류·구분','신고·외부 코드','공용값'];   // common_code.json categories와 같아야 함
const norm=s=>String(s).replace(/[\s·_./()-]/g,'').toLowerCase();
const SCHEMA=`
CREATE TABLE IF NOT EXISTS ERP_CODE_GROUP(
 group_code TEXT PRIMARY KEY, group_name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', category TEXT NOT NULL, owner TEXT NOT NULL DEFAULT '',
 ref_no TEXT NOT NULL DEFAULT '', sort_order INTEGER NOT NULL DEFAULT 0, use_yn TEXT NOT NULL DEFAULT 'Y',
 created_by TEXT NOT NULL, created_at TEXT NOT NULL, updated_by TEXT NOT NULL, updated_at TEXT NOT NULL, ver INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS ERP_CODE(
 code_id INTEGER PRIMARY KEY AUTOINCREMENT, group_code TEXT NOT NULL REFERENCES ERP_CODE_GROUP(group_code), code TEXT NOT NULL, code_name TEXT NOT NULL,
 description TEXT NOT NULL DEFAULT '', sort_order INTEGER NOT NULL DEFAULT 0, use_yn TEXT NOT NULL DEFAULT 'Y',
 created_by TEXT NOT NULL, created_at TEXT NOT NULL, updated_by TEXT NOT NULL, updated_at TEXT NOT NULL, ver INTEGER NOT NULL DEFAULT 1,
 UNIQUE(group_code,code));
CREATE TABLE IF NOT EXISTS ERP_CODE_LOG(
 id INTEGER PRIMARY KEY AUTOINCREMENT, group_code TEXT NOT NULL, code_id INTEGER, action TEXT NOT NULL, before_json TEXT NOT NULL DEFAULT '', after_json TEXT NOT NULL,
 by_id TEXT NOT NULL, by_name TEXT NOT NULL, created TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ERP_CODE_LOG_GROUP ON ERP_CODE_LOG(group_code);`;

// 처음 한 번만 채움(그룹 표가 비어 있을 때)
// 처음 값 넣기. 표에 없는 그룹만 통째로 더함(이미 있는 그룹·값은 화면에서 고친 값이 원본이라 건드리지 않음).
// 같은 이름의 그룹을 누가 먼저 만들었으면 그 그룹은 건너뜀
function fill(db,tx){
 db.exec(SCHEMA);
 const have=db.prepare('SELECT group_code AS code,group_name AS name FROM ERP_CODE_GROUP').all(),codes=new Set(have.map(x=>x.code)),names=new Set(have.map(x=>norm(x.name)));
 const add=source().groups.map((x,i)=>[x,i]).filter(([x])=>!codes.has(x.code)&&!names.has(norm(x.name)));
 const at=new Date().toISOString(),by='처음 값';
 if(add.length)tx(db,()=>{
  const g=db.prepare('INSERT INTO ERP_CODE_GROUP(group_code,group_name,description,category,owner,ref_no,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)');
  const c=db.prepare('INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)');
  add.forEach(([x,i])=>{
   g.run(x.code,x.name,x.desc,x.category,x.owner,x.ref,(i+1)*10,x.use||'Y',by,at,by,at);
   x.codes.forEach((v,j)=>c.run(x.code,v.code,v.name,v.desc,(j+1)*10,v.use,by,at,by,at));
  });
 });
 patch(db,tx);
}
// 일괄 수정(common_code.json patches): DB마다 한 번만. 바꾸기 전 값이 그대로인 칸만 바꾸고(화면에서 고친 값은 둠), 바꾼 것은 이력에 남김.
// 적용했다는 표시는 ERP_CODE_LOG에 group_code '_PATCH' 줄로 남김
const GCOL={name:'group_name',desc:'description',category:'category',owner:'owner',use:'use_yn',sort:'sort_order'},CCOL={code:'code',name:'code_name',desc:'description',use:'use_yn',sort:'sort_order'};
function patch(db,tx){
 const done=new Set(db.prepare("SELECT action FROM ERP_CODE_LOG WHERE group_code='_PATCH'").all().map(r=>r.action));
 for(const p of source().patches||[]){
  if(done.has(p.id))continue;
  tx(db,()=>{
   const at=new Date().toISOString(),log=(g,id,action,b,a)=>db.prepare('INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)').run(g,id,action,b?JSON.stringify(pub(b)):'',JSON.stringify(pub(a)),'system',p.by,at);
   const getG=g=>db.prepare(GROUP+' WHERE group_code=?').get(g),getC=(g,c)=>db.prepare(CODE+' WHERE group_code=? AND code=?').get(g,c);
   let n=0;
   for(const o of p.ops){
    if(o.op==='group'){
     const old=getG(o.group);if(!old)continue;
     const f=Object.entries(o.set).filter(([k,[a,b]])=>old[k]===a&&(k!=='name'||!db.prepare('SELECT group_code AS g,group_name AS n FROM ERP_CODE_GROUP WHERE group_code<>?').all(o.group).some(x=>norm(x.n)===norm(b))));
     if(!f.length)continue;
     db.prepare(`UPDATE ERP_CODE_GROUP SET ${f.map(([k])=>GCOL[k]+'=?').join(',')},updated_by=?,updated_at=?,ver=ver+1 WHERE group_code=?`).run(...f.map(([,[,b]])=>b),p.by,at,o.group);
     log(o.group,null,'그룹 수정',old,getG(o.group));n++
    }else if(o.op==='code'){
     const old=getC(o.group,o.code);if(!old)continue;
     const f=Object.entries(o.set).filter(([k,[a,b]])=>old[k]===a&&(k!=='code'||!getC(o.group,b)));
     if(!f.length)continue;
     db.prepare(`UPDATE ERP_CODE SET ${f.map(([k])=>CCOL[k]+'=?').join(',')},updated_by=?,updated_at=?,ver=ver+1 WHERE code_id=?`).run(...f.map(([,[,b]])=>b),p.by,at,old.id);
     log(o.group,old.id,'값 수정',old,db.prepare(CODE+' WHERE code_id=?').get(old.id));n++
    }else if(o.op==='add'){
     if(!getG(o.group))continue;
     const cs=db.prepare(CODE+' WHERE group_code=?').all(o.group);
     if(cs.some(c=>c.code===o.code||norm(c.name)===norm(o.name)))continue;
     const r=db.prepare('INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)').run(o.group,o.code,o.name,o.desc,Math.max(0,...cs.map(c=>c.sort))+10,o.use,p.by,at,p.by,at),id=Number(r.lastInsertRowid);
     log(o.group,id,'값 추가',null,db.prepare(CODE+' WHERE code_id=?').get(id));n++
    }
   }
   db.prepare('INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)').run('_PATCH',null,p.id,'',JSON.stringify({by:p.by,applied:n}),'system',p.by,at);
  });
 }
}
const GROUP='SELECT group_code AS "group",group_name AS name,description AS "desc",category,owner,ref_no AS ref,sort_order AS sort,use_yn AS "use",created_by AS createdBy,created_at AS createdAt,updated_by AS byName,updated_at AS updated,ver FROM ERP_CODE_GROUP';
const CODE='SELECT code_id AS id,group_code AS "group",code,code_name AS name,description AS "desc",sort_order AS sort,use_yn AS "use",created_by AS createdBy,created_at AS createdAt,updated_by AS byName,updated_at AS updated,ver FROM ERP_CODE';
const list=db=>({groups:db.prepare(GROUP+' ORDER BY sort_order,group_code').all(),codes:db.prepare(CODE+' ORDER BY group_code,sort_order,code_id').all()});
const history=(db,group)=>db.prepare('SELECT id,code_id AS codeId,action,before_json AS "before",after_json AS "after",by_name AS byName,by_id AS byId,created FROM ERP_CODE_LOG WHERE group_code=? ORDER BY id DESC LIMIT 200').all(String(group))
 .map(r=>({...r,before:r.before?JSON.parse(r.before):null,after:JSON.parse(r.after)}));

function read(d){
 const t=(k,max,need,label)=>{const v=String(d[k]??'').trim();if((need&&!v)||v.length>max)throw Error(label+'은(는) '+(need?'1~':'')+max+'자로 입력하세요.');return v};
 const sort=Number(d.sort);if(!Number.isInteger(sort)||sort<0||sort>99999)throw Error('순서는 0~99999 사이 숫자로 입력하세요.');
 const use=d.use==='N'?'N':'Y',name=t('name',100,true,'이름'),desc=t('desc',500,false,'설명');
 return {t,sort,use,name,desc}
}
const KEY=/^[A-Z][A-Z0-9_]{1,39}$/,VALUE=/^[A-Z0-9][A-Z0-9_-]{0,39}$/;
function clash(code,name){
 const n=norm(name),r=source().reserved.find(x=>x.codes.includes(code)||x.names.some(y=>norm(y)===n));
 if(r)throw Error(`이미 마스터코드 ${r.no} ${r.name}에서 관리하는 항목입니다. 여기서 따로 만들지 않고 마스터코드를 씁니다.`)
}
const pub=r=>{const {byName,updated,ver,createdBy,createdAt,...x}=r;return x};
// 저장 한 건: {op:'group'|'code', isNew, ver, …}. 다른 사람이 먼저 고쳤으면 막음
function save(db,tx,d,me){
 const at=new Date().toISOString(),log=(g,id,action,b,a)=>db.prepare('INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)').run(g,id,action,b?JSON.stringify(pub(b)):'',JSON.stringify(pub(a)),me.id,me.name,at);
 const stale=()=>{throw Object.assign(Error('다른 사용자가 먼저 고쳤습니다. 새로고침한 뒤 다시 저장하세요.'),{status:409})};
 const same=(a,b)=>JSON.stringify(pub(a))===JSON.stringify(pub(b));
 return tx(db,()=>{
  const {t,sort,use,name,desc}=read(d),group=String(d.group??'').trim().toUpperCase(),getG=()=>db.prepare(GROUP+' WHERE group_code=?').get(group),old=getG();
  if(d.op==='group'){
   const category=t('category',20,true,'종류'),owner=t('owner',20,false,'관리 기능');
   if(!CATEGORY.includes(category))throw Error('종류를 고르세요.');
   if(!KEY.test(group))throw Error('그룹 코드는 영문 대문자로 시작하고 대문자·숫자·밑줄(_)로 2~40자입니다.');
   const twin=db.prepare('SELECT group_code AS code,group_name AS name FROM ERP_CODE_GROUP WHERE group_code<>?').all(group).find(x=>norm(x.name)===norm(name));
   if(twin)throw Error(`같은 이름의 그룹이 있습니다: ${twin.code} ${twin.name}`);
   if(d.isNew){
    if(old)throw Error('이미 있는 그룹 코드입니다: '+group);
    clash(group,name);
    db.prepare('INSERT INTO ERP_CODE_GROUP(group_code,group_name,description,category,owner,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)').run(group,name,desc,category,owner,sort,use,me.name,at,me.name,at);
    log(group,null,'그룹 추가',null,getG());return
   }
   if(!old)throw Error('없는 그룹입니다.');if(old.ver!==Number(d.ver))stale();
   if(norm(old.name)!==norm(name))clash('',name);
   if(same(old,{...old,name,desc,category,owner,sort,use}))return;
   db.prepare('UPDATE ERP_CODE_GROUP SET group_name=?,description=?,category=?,owner=?,sort_order=?,use_yn=?,updated_by=?,updated_at=?,ver=ver+1 WHERE group_code=?').run(name,desc,category,owner,sort,use,me.name,at,group);
   log(group,null,'그룹 수정',old,getG());return
  }
  if(d.op!=='code')throw Error('요청 내용을 확인하세요.');
  if(!old)throw Error('없는 그룹입니다.');
  const code=String(d.code??'').trim().toUpperCase(),id=Number(d.id)||0,getC=i=>db.prepare(CODE+' WHERE code_id=? AND group_code=?').get(i,group);
  if(!VALUE.test(code))throw Error('코드는 영문 대문자·숫자·밑줄(_)·빼기(-)로 1~40자입니다.');
  for(const x of db.prepare('SELECT code,code_name AS name FROM ERP_CODE WHERE group_code=? AND code_id<>?').all(group,id)){
   if(x.code===code)throw Error('이 그룹에 이미 있는 코드입니다: '+code);
   if(norm(x.name)===norm(name))throw Error(`이 그룹에 같은 이름이 있습니다: ${x.code} ${x.name}`)
  }
  if(d.isNew){
   const r=db.prepare('INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)').run(group,code,name,desc,sort,use,me.name,at,me.name,at),n=Number(r.lastInsertRowid);
   log(group,n,'값 추가',null,getC(n));return
  }
  const was=getC(id);if(!was)throw Error('없는 값입니다.');if(was.ver!==Number(d.ver))stale();
  if(same(was,{...was,code,name,desc,sort,use}))return;
  db.prepare('UPDATE ERP_CODE SET code=?,code_name=?,description=?,sort_order=?,use_yn=?,updated_by=?,updated_at=?,ver=ver+1 WHERE code_id=? AND group_code=?').run(code,name,desc,sort,use,me.name,at,id,group);
  log(group,id,'값 수정',was,getC(id))
 })
}
module.exports={fill,list,history,save};
