'use strict';
const {createServer}=require('node:http'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const Model=require('./core.js'),seed=require('./seed.json'),{page}=require('./build.cjs'),Design=require('./design.cjs'),Store=require('./db.cjs'),Dict=require('./dict.cjs');
const port=Number(process.env.FNJ_PORT||47821);
const folder=process.env.FNJ_DATA||path.join(__dirname,'data');
const origin=process.env.FNJ_ORIGIN||'';
if(origin&&(!origin.startsWith('https://')||new URL(origin).origin!==origin))throw Error('FNJ_ORIGIN must be a single HTTPS origin, no trailing slash.');
const db=Store.open(folder);
Store.fill(db,folder,seed,(()=>{try{return fs.readFileSync(path.join(__dirname,'version.txt'),'utf8').trim()}catch{return ''}})());
Dict.fill(db,Store.tx);
const run=(q,...values)=>db.prepare(q).run(...values),get=(q,...values)=>db.prepare(q).get(...values);
const sessions=new Map(),attempts=new Map(),html=page('local');
// 로그인 세션: 아무 조작이 없으면 2시간 뒤 풀림. 사람이 쓴 요청마다 2시간 연장, 자동 새로고침(X-FNJ-Idle: 1)은 연장하지 않음
const IDLE_MS=2*60*60*1000;
// ---- 마스터코드 설정: 입력 저장(편집자 이상)·목록, 저장소 쪽 반영 결정(동기화 키). web/api.php와 같게 맞춤
const KINDS=['값 추가','고침','새 묶음'],DECIDE=['반영','반려'];
function masterInput(d){
 const kind=String(d.kind||'');if(!KINDS.includes(kind))throw Error('입력 종류를 고르세요.');
 const t=(k,max,need,label)=>{const v=String(d[k]??'').trim();if((need&&!v)||v.length>max)throw Error(label+'은(는) '+(need?'1~':'')+max+'자로 입력하세요.');return v};
 return [kind,t('group',60,true,'묶음'),t('value',1000,true,'값'),t('area',60,false,'영역'),t('codes',80,false,'분류 코드'),t('reason',1000,false,'이유·근거')]
}
// 확인할 것(master-code/check_questions.csv)에 대한 응답 — 로그인한 사람 누구나(조회자 포함). 응답은 기록으로 쌓기만 함
function masterAnswer(d){
 const t=(k,max,label)=>{const v=String(d[k]??'').trim();if(v.length>max)throw Error(label+'은(는) '+max+'자까지 입력하세요.');return v};
 const key=t('key',80,'질문'),choice=t('choice',20,'선택'),answer=t('answer',1000,'응답');
 if(!key)throw Error('질문을 고르세요.');if(!choice&&!answer)throw Error('선택하거나 응답을 적으세요.');
 return [key,choice,answer]
}
// 사내 결정 검토 의견 — 로그인한 사람 누구나. 고치거나 지우지 않고 쌓음(계정·권한·시각을 함께 남김). web/api.php와 같게 맞춤
const DCHOICE=['제안 동의','다른 안','추가 확인 필요','기타'];
function decisionInput(d){
 const t=(k,max,label)=>{const v=String(d[k]??'').trim();if(v.length>max)throw Error(label+'은(는) '+max+'자까지 입력하세요.');return v};
 const no=t('no',3,'결정 번호'),choice=t('choice',20,'의견 구분'),org=t('org',40,'소속·직책'),opinion=t('opinion',2000,'검토 의견');
 if(!/^\d{3}$/.test(no))throw Error('결정을 고르세요.');if(choice&&!DCHOICE.includes(choice))throw Error('의견 구분을 다시 고르세요.');if(!opinion)throw Error('검토 의견을 적으세요.');
 return [no,choice,org,opinion]
}
// 업무 책임자·개발 담당 배정 — 편집자 이상. 고칠 때마다 한 줄씩 쌓고 지금 값은 ref마다 마지막 줄. web/api.php와 같게 맞춤
function dutyInput(d){
 const t=(k,max,label)=>{const v=String(d[k]??'').trim();if(v.length>max)throw Error(label+'은(는) '+max+'자까지 입력하세요.');return v};
 const ref=t('ref',5,'배정할 곳'),due=t('due',10,'기한'),row=[ref,t('owner',40,'업무 책임자'),t('deputy',40,'대체자'),t('dev',40,'개발 담당'),due,t('note',500,'메모')];
 if(!/^(\d{3}|[A-Z]{2}(-\d{2})?)$/.test(ref)||(/^[A-Z]/.test(ref)&&!get(`SELECT code FROM ${ref.length===2?'ERP_LARGE':'ERP_MIDDLE'} WHERE code=?`,ref)))throw Error('배정할 결정이나 분류를 고르세요.');
 if(due&&!(/^\d{4}-\d{2}-\d{2}$/.test(due)&&new Date(due+'T00:00:00Z').toJSON()?.startsWith(due)))throw Error('기한을 날짜로 입력하세요.');
 return row
}
const dutyList=()=>db.prepare('SELECT id,ref,owner,deputy,dev,due,note,by_name AS byName,created FROM ERP_DUTY ORDER BY id DESC').all();
const markList=()=>db.prepare('SELECT id,dno AS "no",state,last,note,by_name AS byName,created FROM ERP_DECISION_MARK ORDER BY id DESC').all();
const decisionData=()=>({reviews:reviewList(),marks:markList()});
const reviewList=()=>db.prepare('SELECT id,dno AS "no",choice,org,opinion,by_id AS byId,by_name AS byName,by_role AS byRole,created FROM ERP_DECISION_REVIEW ORDER BY id DESC').all();
const answerList=()=>db.prepare('SELECT id,qkey AS "key",choice,answer,by_name AS byName,created FROM ERP_MASTER_ANSWER ORDER BY id DESC').all();
const masterList=()=>db.prepare('SELECT id,kind,grp AS "group",value,area,codes,reason,by_name AS byName,created,status,decision,decided FROM ERP_MASTER_INPUT ORDER BY id DESC').all();
const syncKey=(()=>{const f=path.join(folder,'sync.key');try{return fs.readFileSync(f,'utf8').trim()}catch{const k=crypto.randomBytes(32).toString('hex');fs.writeFileSync(f,k,{mode:0o600});return k}})();
// 코드 반영 분포도의 '운영 PG 다시 읽기' 요청: 로그인한 사람 누구나 남기고(대기 중이면 하나만), 사내망 PC가 동기화 키로 받아 처리
const matchList=all=>db.prepare('SELECT id,by_name AS byName,created,status,note,done FROM ERP_MATCH_REQUEST'+(all?'':" WHERE status='대기'")+' ORDER BY id DESC LIMIT 20').all();
const keyOk=req=>{const k=Buffer.from(String(req.headers['x-fnj-key']||'')),s=Buffer.from(syncKey);return k.length===s.length&&crypto.timingSafeEqual(k,s)};
const token=()=>crypto.randomBytes(32).toString('hex');
function protect(password,salt=token()){
 if(typeof password!=='string'||password.length<7||password.length>140)throw Error('비밀번호는 7~140자로 입력하세요.');
 return salt+':'+crypto.scryptSync(password,salt,64).toString('hex')
}
function matches(r,pass){
 try{return !!r&&crypto.timingSafeEqual(Buffer.from(r.pass),Buffer.from(protect(pass,r.pass.split(':')[0])))}catch{return false}
}
function addUser(data,role){
 const id=String(data.id||'').trim().toLowerCase(),name=String(data.name||'').trim();
 if(!/^[a-z0-9._@-]{2,70}$/.test(id)||!name||name.length>40)throw Error('아이디는 영문·숫자 2~70자, 이름은 1~40자로 설정하세요.');
 if(get('SELECT id FROM ERP_USERS WHERE id=?',id))throw Error('이미 등록한 아이디입니다.');
 run('INSERT INTO ERP_USERS(id,name,role,pass) VALUES(?,?,?,?)',id,name,role,protect(data.password));return id
}
const first=()=>!get('SELECT id FROM ERP_USERS LIMIT 1');
const revoke=id=>{for(const [k,v] of sessions)if(v.id===id)sessions.delete(k)};
const server=createServer(async(req,res)=>{
 const host=req.headers.host,local=['localhost:'+port,'127.0.0.1:'+port].includes(host);
 const external=origin&&host===new URL(origin).host;
 const url=new URL(req.url,'http://localhost'),action=url.pathname.slice(5);
 const json=(v,status=200)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8'});res.end(JSON.stringify(v))};
 const fail=(msg,code=400)=>json({error:msg},code);
 const ticket=req.headers.cookie?.match(/(?:^|;\s*)fnj_session=([a-f0-9]+)/)?.[1];
 const session=sessions.get(ticket);
 const me=session&&session.end>Date.now()?get('SELECT id,name,role FROM ERP_USERS WHERE id=? AND disabled=0',session.id):null;
 const cookie=(key,ttl)=>res.setHeader('Set-Cookie','fnj_session='+key+'; SameSite=Strict; Path=/; HttpOnly; Max-Age='+ttl+(external?'; Secure':''));
 if(me&&req.headers['x-fnj-idle']!=='1'){session.end=Date.now()+IDLE_MS;cookie(ticket,IDLE_MS/1000)}
 res.setHeader('Cache-Control','no-store');
 res.setHeader('X-Content-Type-Options','nosniff');
 res.setHeader('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; frame-src 'self'; frame-ancestors 'none'; form-action 'self'");
 if(!local&&!external)return fail('등록된 서버 주소가 아닙니다.',403);
 if(url.pathname==='/'&&req.method==='GET'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(html)}
 // 시각화 탭: 로그인한 사람에게만 viz 단독 사본(엑셀을 넣어 둔 구조도)을 줌. 그림 도구(ECharts·SheetJS)와 글꼴은 CDN에서 받음
 if(url.pathname==='/viz'&&req.method==='GET'){
  if(!me){res.writeHead(401,{'Content-Type':'text/plain; charset=utf-8'});return res.end('로그인한 뒤 볼 수 있습니다.')}
  const file=path.join(__dirname,'..','viz','index_단독.html');
  if(!fs.existsSync(file)){res.writeHead(404,{'Content-Type':'text/plain; charset=utf-8'});return res.end('시각화 사본이 없습니다. python scripts/build_viz.py 를 먼저 실행하세요.')}
  res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline' https://cdnjs.cloudflare.com; style-src 'unsafe-inline' https://cdn.jsdelivr.net; font-src https://cdn.jsdelivr.net; img-src data: blob:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'");
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(fs.readFileSync(file))
 }
 // 코드 반영 분포도: 로그인한 사람에게만 docs/시스템현황/match.html(scripts/build_match.py가 만듦)을 줌. 외부 자원 없음
 // 전체 시스템 ERD(/erd)도 같음: docs/시스템현황/erd.html(scripts/build_erd.py가 만듦)
 const docPage={'/match':['match.html','코드 반영 분포도','build_match.py'],'/erd':['erd.html','전체 시스템 ERD','build_erd.py']}[url.pathname];
 if(docPage&&req.method==='GET'){
  if(!me){res.writeHead(401,{'Content-Type':'text/plain; charset=utf-8'});return res.end('로그인한 뒤 볼 수 있습니다.')}
  const file=path.join(__dirname,'..','docs','시스템현황',docPage[0]);
  if(!fs.existsSync(file)){res.writeHead(404,{'Content-Type':'text/plain; charset=utf-8'});return res.end(docPage[1]+'가 없습니다. python scripts/'+docPage[2]+' 를 먼저 실행하세요.')}
  res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'");
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(fs.readFileSync(file))
 }
 // 설계 산출물(/design): 요청마다 docs/설계·docs/결정을 다시 읽어 만듦(design.cjs). 웹판은 deploy.cjs가 만든 사본을 web/design.php가 줌
 if(url.pathname==='/design'&&req.method==='GET'){
  if(!me){res.writeHead(401,{'Content-Type':'text/plain; charset=utf-8'});return res.end('로그인한 뒤 볼 수 있습니다.')}
  let body;try{body=Design.page()}catch(e){console.error('design:',e.message);res.writeHead(500,{'Content-Type':'text/plain; charset=utf-8'});return res.end('설계 문서를 읽지 못했습니다. '+e.message)}
  res.setHeader('Content-Security-Policy',Design.csp);res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(body)
 }
 if(!url.pathname.startsWith('/api/'))return fail('찾을 수 없습니다.',404);
 if(req.headers['x-fnj-app']!=='erp-map'||(req.headers.origin&&req.headers.origin!==(local?'http://'+host:origin)))return fail('사이트에서 다시 요청하세요.',403);
 try{
 if(req.method==='GET'){
  if(action==='session')return json({me:me||null,first:local&&first()});
  if(action==='matchinbox'&&keyOk(req))return json({requests:matchList(false)});
  if(action==='masterinbox'&&keyOk(req))return json({inputs:masterList(),answers:answerList(),...decisionData()});
  if(!me)return fail('세션이 만료됐습니다.',401);
  if(action==='master')return json({inputs:masterList(),answers:answerList()});
  if(action==='decision')return json(decisionData());
  if(action==='duty')return json({duties:dutyList()});
  if(action==='matchreq')return json({requests:matchList(true)});
  if(action==='dict')return json(url.searchParams.has('log')?{log:Dict.history(db,url.searchParams.get('log'))}:Dict.list(db));
  if(action==='state'){
    const rev=Store.rev(db);
    return json({me,state:url.searchParams.get('rev')===String(rev)?null:Store.load(db)})
  }
  if(action==='members'&&me.role==='admin')return json({users:db.prepare('SELECT id,name,role,disabled FROM ERP_USERS ORDER BY rowid').all()});
  return fail('권한이 없습니다.',403)
 }
 if(req.method!=='POST'||!req.headers['content-type']?.startsWith('application/json'))return fail('요청 형식이 다릅니다.',405);
 const chunks=[];let len=0;for await(const x of req){len+=x.length;if(len>4000000)return fail('변경 용량을 줄여 주세요.',413);chunks.push(x)}
 const data=JSON.parse(Buffer.concat(chunks).toString());
 if(action==='setup'||action==='login'){
   const setup=action==='setup';if(setup&&(!local||!first()))return fail('최초 설정은 서버 PC에서만 가능합니다.',403);
   const id=setup?addUser(data,'admin'):String(data.id||'').trim().toLowerCase();
   const account=get('SELECT * FROM ERP_USERS WHERE id=?',id),record=attempts.get(id);
   if(record?.count>=6&&record.until>Date.now())return fail('잠시 뒤 다시 시도하세요.',429);
   if(!matches(account,data.password)||account.disabled){
    attempts.set(id,{count:record?.until>Date.now()?record.count+1:1,until:Date.now()+60000});return fail('아이디 또는 비밀번호를 확인하세요.',401)
   }
   attempts.delete(id);const k=token();sessions.set(k,{id,end:Date.now()+IDLE_MS});cookie(k,IDLE_MS/1000);return json({ok:true})
 }
 if(action==='masterdecide'&&keyOk(req)){
   const status=String(data.status||''),note=String(data.note||'').trim();
   if(!DECIDE.includes(status)||note.length>500)return fail('반영 또는 반려와 500자 이하 메모를 보내세요.');
   const r=run("UPDATE ERP_MASTER_INPUT SET status=?,decision=?,decided=? WHERE id=? AND status='검토 대기'",status,note,new Date().toISOString(),Number(data.id)||0);
   return r.changes?json({ok:true}):fail('이미 정했거나 없는 입력입니다.',409)
 }
 if(action==='matchdone'&&keyOk(req)){
   const status=String(data.status||''),note=String(data.note||'').trim();
   if(!['완료','실패'].includes(status)||note.length>500)return fail('완료 또는 실패와 500자 이하 메모를 보내세요.');
   const r=run("UPDATE ERP_MATCH_REQUEST SET status=?,note=?,done=? WHERE status='대기' AND id<=?",status,note,new Date().toISOString(),Number(data.id)||0);
   return r.changes?json({ok:true,n:r.changes}):fail('대기 중인 요청이 없습니다.',409)
 }
 if(!me)return fail('다시 로그인하세요.',401);
 if(action==='matchreq'){
   if(!get("SELECT id FROM ERP_MATCH_REQUEST WHERE status='대기'"))run('INSERT INTO ERP_MATCH_REQUEST(by_id,by_name,created) VALUES(?,?,?)',me.id,me.name,new Date().toISOString());
   return json({requests:matchList(true)})
 }
 if(action==='master'){
   if(me.role==='viewer')return fail('편집자 이상만 입력할 수 있습니다.',403);
   run('INSERT INTO ERP_MASTER_INPUT(kind,grp,value,area,codes,reason,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?,?)',...masterInput(data),me.id,me.name,new Date().toISOString());
   return json({inputs:masterList()})
 }
 // 공통코드(Dictionary): 로그인한 사람 누구나(조회자 포함) 그룹·값을 바로 고침. 바꾼 내용은 ERP_CODE_LOG에 쌓임
 if(action==='dict'){
   Dict.save(db,Store.tx,data,me);return json(Dict.list(db))
 }
 if(action==='decision'){
   run('INSERT INTO ERP_DECISION_REVIEW(dno,choice,org,opinion,by_id,by_name,by_role,created) VALUES(?,?,?,?,?,?,?,?)',...decisionInput(data),me.id,me.name,me.role,new Date().toISOString());
   return json(decisionData())
 }
 // 검토가 끝났는지 사람이 바꿈(편집자 이상). 완료로 바꿀 때는 이유를 남김. state가 비면 자동 판단으로 돌아감
 if(action==='decisionmark'){
   if(me.role==='viewer')return fail('편집자 이상만 검토 상태를 바꿀 수 있습니다.',403);
   const no=String(data.no??''),state=String(data.state??''),note=String(data.note??'').trim(),last=get('SELECT MAX(id) AS id FROM ERP_DECISION_REVIEW WHERE dno=?',no)?.id;
   if(!['완료','진행',''].includes(state)||note.length>500)throw Error('검토 상태와 500자 이하 이유를 보내세요.');
   if(!last)throw Error('의견이 있는 결정만 바꿀 수 있습니다.');if(state==='완료'&&!note)throw Error('검토가 끝났다고 본 이유를 적으세요.');
   if(last!==Number(data.last))return fail('그사이 새 의견이 들어왔습니다. 의견을 확인한 뒤 다시 바꾸세요.',409);
   run('INSERT INTO ERP_DECISION_MARK(dno,state,last,note,by_id,by_name,created) VALUES(?,?,?,?,?,?,?)',no,state,last,note,me.id,me.name,new Date().toISOString());
   return json(decisionData())
 }
 if(action==='duty'){
   if(me.role==='viewer')return fail('편집자 이상만 배정할 수 있습니다.',403);
   const row=dutyInput(data),last=get('SELECT MAX(id) AS id FROM ERP_DUTY WHERE ref=?',row[0]);
   if((last?.id||0)!==(Number(data.base)||0))return fail('다른 사용자가 먼저 배정을 바꿨습니다. 창을 닫고 바뀐 값을 확인한 뒤 다시 저장하세요.',409);
   run('INSERT INTO ERP_DUTY(ref,owner,deputy,dev,due,note,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?,?)',...row,me.id,me.name,new Date().toISOString());
   return json({duties:dutyList()})
 }
 if(action==='masteranswer'){
   run('INSERT INTO ERP_MASTER_ANSWER(qkey,choice,answer,by_id,by_name,created) VALUES(?,?,?,?,?,?)',...masterAnswer(data),me.id,me.name,new Date().toISOString());
   return json({answers:answerList()})
 }
 if(action==='logout'){sessions.delete(ticket);cookie('',0);return json({ok:true})}
 if(action==='password'){
  if(!matches(get('SELECT pass FROM ERP_USERS WHERE id=?',me.id),data.old))return fail('현재 비밀번호가 일치하지 않습니다.');
  run('UPDATE ERP_USERS SET pass=? WHERE id=?',protect(data.password),me.id);revoke(me.id);cookie('',0);return json({ok:true})
 }
 if(action==='members'&&me.role==='admin'){addUser(data,data.role==='editor'?'editor':'viewer');return json({ok:true})}
 if(action==='access'&&me.role==='admin'){
  run("UPDATE ERP_USERS SET disabled=? WHERE id=? AND role!='admin'",data.disabled?1:0,data.id);revoke(data.id);return json({ok:true})
 }
 if(action==='save'){
   const state=Store.tx(db,()=>{
    const current=Store.load(db);
    if(current.rev!==data.rev)return null;
    const next=Model.apply(current,data,me);Store.write(db,next);return next
   });
   if(!state)return fail('다른 사용자가 변경했습니다. 닫은 뒤 새로고침하세요.',409);
   return json({state})
 }
 return fail('작업 권한이 없습니다.',403);
 }catch(e){return fail(e.message,e.status||400)}
});
server.listen(port,'127.0.0.1',()=>console.log('FNJ ERP Map  http://127.0.0.1:'+port));
