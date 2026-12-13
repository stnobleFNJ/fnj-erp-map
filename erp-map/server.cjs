'use strict';
const {createServer}=require('node:http'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const Model=require('./core.js'),seed=require('./seed.json'),{page}=require('./build.cjs'),Store=require('./db.cjs');
const port=Number(process.env.FNJ_PORT||47821);
const folder=process.env.FNJ_DATA||path.join(__dirname,'data');
const origin=process.env.FNJ_ORIGIN||'';
if(origin&&(!origin.startsWith('https://')||new URL(origin).origin!==origin))throw Error('FNJ_ORIGIN must be a single HTTPS origin, no trailing slash.');
const db=Store.open(folder);
Store.fill(db,folder,seed,(()=>{try{return fs.readFileSync(path.join(__dirname,'version.txt'),'utf8').trim()}catch{return ''}})());
const run=(q,...values)=>db.prepare(q).run(...values),get=(q,...values)=>db.prepare(q).get(...values);
const sessions=new Map(),attempts=new Map(),html=page('local');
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
 if(!url.pathname.startsWith('/api/'))return fail('찾을 수 없습니다.',404);
 if(req.headers['x-fnj-app']!=='erp-map'||(req.headers.origin&&req.headers.origin!==(local?'http://'+host:origin)))return fail('사이트에서 다시 요청하세요.',403);
 try{
 if(req.method==='GET'){
  if(action==='session')return json({me:me||null,first:local&&first()});
  if(!me)return fail('세션이 만료됐습니다.',401);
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
   attempts.delete(id);const k=token();sessions.set(k,{id,end:Date.now()+28800000});cookie(k,28800);return json({ok:true})
 }
 if(!me)return fail('다시 로그인하세요.',401);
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
 }catch(e){return fail(e.message)}
});
server.listen(port,'127.0.0.1',()=>console.log('FNJ ERP Map  http://127.0.0.1:'+port));
