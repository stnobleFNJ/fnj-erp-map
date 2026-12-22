const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const m=require('./core.js'),data=require('./seed.json');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'fnj-map-test-'));
process.env.FNJ_DATA=tmp;process.env.FNJ_PORT='47827';delete process.env.FNJ_ORIGIN;
const base='http://127.0.0.1:47827/';
require('./server.cjs');
async function req(url,body,cookie='',status=200){
 const res=await fetch(base+'api/'+url,{method:body?'POST':'GET',headers:{Cookie:cookie,Origin:base.slice(0,-1),'X-FNJ-App':'erp-map','Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
 const obj=await res.json();assert.equal(res.status,status,JSON.stringify(obj.error||url));return {...obj,cookie:res.headers.get('set-cookie')?.split(';')[0]};
}
(async()=>{
 const html=await(await fetch(base)).text();assert(!html.includes('ED-13-04'));assert(!html.includes('/*APP*/'));
 assert((await req('session')).first);
 await req('state',null,'',401);
 const id='test',password=crypto.randomUUID(),name='검증';
 const seven=crypto.randomUUID().slice(0,7), six=seven.slice(0,6);
 assert.equal(html.split('7자 이상').length-1,4);
 assert.match((await req('setup',{id,name,password:six},'',400)).error,/7~140/);
 const {cookie:a}=await req('setup',{id,name,password:seven});
 await req('setup',{id,name,password},'',403);
 const {state}=await req('state',null,a);
 assert.equal(state.small.length,data.small.length);assert.equal(state.middle.length,data.middle.length);assert.equal(state.large.length,data.large.length);
 m.validate(data);
 await req('members',{id:'short',name,role:'editor',password:six},a,400);
 await req('members',{id:'seven',name,role:'editor',password:seven},a);
 const {cookie:shortSession}=await req('login',{id:'seven',password:seven});
 const replacement=crypto.randomUUID().slice(0,7);
 await req('password',{old:seven,password:six},shortSession,400);
 await req('password',{old:seven,password:replacement},shortSession);
 await req('login',{id:'seven',password:replacement});
 console.log('PASS: 6 rejected, 7 accepted on setup, member creation and password change; login passed');
 await req('members',{id:'ed',name,role:'editor',password},a);
 await req('members',{id:'vu',name,role:'viewer',password},a);
 const {cookie:e}=await req('login',{id:'ed',password}),{cookie:v}=await req('login',{id:'vu',password});
 const orig=state.small[0],row={...orig,name:'검증용 업무'};
 const edit={type:'edit',rev:0,level:'small',row};
 await req('save',edit,v,400);
 const {state:p}=await req('save',edit,e);
 assert.equal(p.small[0].name,orig.name);assert.equal(p.pending.length,1);
 await req('save',edit,a,409);
 await req('save',{type:'approve',id:1,rev:1},e,400);
 const {state:s}=await req('save',{type:'approve',id:1,rev:1},a);
 assert.equal(s.small[0].name,row.name);assert.equal(s.pending.length,0);
 const {state:b}=await req('save',{type:'restore',id:2,rev:2},a);
 assert.equal(b.small[0].name,orig.name);
 const {state:t}=await req('save',{...edit,row:{...orig,dev:'진행 중',assignee:'FNJ 담당자'},rev:3},e);
 assert.equal(t.small[0].dev,'진행 중');
 await req('save',{...edit,rev:4,row:{...row,parent:'bad'}},a,400);
 await req('save',{type:'review',code:row.code,text:'검토',rev:4},e);
 // 마스터코드 설정: 조회자는 입력 못 함, 편집자 입력 → 검토 대기, 동기화 키로만 받아 가고 반영 여부를 정함
 await req('master',{kind:'값 추가',group:'강사 유형',value:'멘토'},v,403);
 await req('master',{kind:'모름',group:'강사 유형',value:'멘토'},e,400);
 await req('master',{kind:'값 추가',group:'',value:'멘토'},e,400);
 const {inputs}=await req('master',{kind:'값 추가',group:'강사 유형',value:'멘토',reason:'검증'},e);
 assert.equal(inputs.length,1);assert.equal(inputs[0].status,'검토 대기');assert.equal(inputs[0].byName,name);
 assert.equal((await req('master',null,v)).inputs.length,1);
 await req('masterinbox',null,'',401);
 const key=fs.readFileSync(path.join(tmp,'sync.key'),'utf8').trim(),sync=async(url,body,k=key)=>(await fetch(base+'api/'+url,{method:body?'POST':'GET',headers:{'X-FNJ-App':'erp-map','X-FNJ-Key':k,'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined})).status;
 assert.equal(await sync('masterinbox',null,'0'.repeat(64)),401);assert.equal(await sync('masterinbox'),200);
 assert.equal(await sync('masterdecide',{id:inputs[0].id,status:'반영',note:'좋음'},'x'),401);
 assert.equal(await sync('masterdecide',{id:inputs[0].id,status:'반영',note:'좋음'}),200);
 assert.equal(await sync('masterdecide',{id:inputs[0].id,status:'반려'}),409);
 assert.equal((await req('master',null,v)).inputs[0].status,'반영');
 // 확인할 것 응답: 조회자도 응답, 빈 응답·긴 키는 막음, 동기화 키로 받아 감
 await req('masteranswer',{key:'값 확인:계약 기간'},v,400);
 await req('masteranswer',{key:'x'.repeat(81),choice:'이대로'},v,400);
 const {answers}=await req('masteranswer',{key:'값 확인:계약 기간',choice:'고쳐서',answer:'일용은 따로'},v);
 assert.equal(answers.length,1);assert.equal(answers[0].choice,'고쳐서');
 assert.equal((await req('master',null,e)).answers.length,1);
 // 사내 결정 검토 의견: 조회자도 남김, 번호·의견·구분을 확인, 계정·권한을 함께 쌓고 동기화 키로 받아 감
 await req('decision',{no:'1',opinion:'의견'},v,400);
 await req('decision',{no:'001'},v,400);
 await req('decision',{no:'001',choice:'아무거나',opinion:'의견'},v,400);
 await req('decision',{no:'001',org:'x'.repeat(41),opinion:'의견'},v,400);
 await req('decision',{no:'001',choice:'다른 안',org:'재무팀',opinion:'입사일 기준이 낫다'},v);
 const {reviews}=await req('decision',{no:'001',opinion:'더 볼 것'},e);
 assert.equal(reviews.length,2);assert.equal(reviews[1].choice,'다른 안');assert.equal(reviews[1].byRole,'viewer');assert.equal(reviews[0].byRole,'editor');
 assert.equal((await req('decision',null,a)).reviews.length,2);await req('decision',null,'',401);
 // 검토가 끝났는지 판단(review.js): 두 화면이 같은 함수를 씀
 {const R=require('./review.js');let n=0;const L=(...a)=>a.map(([opinion,byId='a',choice=''])=>({id:++n,opinion,byId,choice})),J=(...a)=>R.judge(L(...a)),is=(j,s,k='')=>{assert.equal(j.s,s,JSON.stringify(j));assert.equal(j.kinds.join(),k)};
  is(J(),'');is(J(['제안에 동의합니다.']),'완료');is(J(['노무사 검토 필요']),'진행','노무사 확인');is(J(['모든 사업장이 같은 규칙을 적용해야하는지 노무사님께 검토 필요']),'진행','노무사 확인');
  is(J(['구간은 30km 이상\n유류비는 내부 검토 필요']),'진행','내부 검토');is(J(['이건 무슨 의미일까요?']),'진행','질문에 답하기');is(J(['포함되어있으면 포함. 그렇지 않으면 불포함']),'진행','조건 정하기');is(J(['좋습니다','a','추가 확인 필요']),'진행','추가 확인');
  is(J(['노무사 검토 필요'],['노무사 검토 완료. 1.5배로 적립','b']),'완료');is(J(['노무사 검토 완료되면 정함']),'진행','노무사 확인');is(J(['추가 검토 필요 없음']),'완료');is(J(['무슨 의미일까요?'],['본사는 회계연도 기준']),'완료');is(J(['무슨 의미일까요?'],['이런 뜻입니다','b']),'진행','질문에 답하기');
  is(J(['동의','a','제안 동의'],['이 안이 낫다','b','다른 안']),'진행','의견이 갈림');
  const l=L(['노무사 검토 필요']),m=[{id:1,state:'완료',last:l[0].id,note:'답 받음'}];is(R.judge(l,m),'완료');is(R.judge([...l,...L(['다시 확인 필요','b'])],m),'진행','노무사 확인,추가 확인');is(R.judge(l,[...m,{id:2,state:'',last:l[0].id}]),'진행','노무사 확인');
  assert.equal(R.state('미결',R.judge(l)),'검토 중');assert.equal(R.state('확정',R.judge(l)),'확정');assert.equal(R.state('미결',R.judge([])),'미결')}
 // 사람이 바꾼 판단: 조회자는 못 바꿈, 완료에는 이유, 의견 없는 결정·그사이 새 의견은 막음
 {const last=reviews[0].id;await req('decisionmark',{no:'001',state:'완료',last,note:'답 받음'},v,403);
  for(const b of [{no:'001',state:'완료',last},{no:'001',state:'끝',last,note:'x'},{no:'099',state:'완료',last,note:'x'}])await req('decisionmark',b,e,400);
  await req('decisionmark',{no:'001',state:'완료',last:last-1,note:'x'},e,409);const r=await req('decisionmark',{no:'001',state:'완료',last,note:'답 받음'},e);assert.equal(r.marks[0].state,'완료');assert.equal(r.reviews.length,2);assert.equal((await req('decision',null,v)).marks.length,1)}
 console.log('PASS: review judgement rules and manual mark (viewer blocked, reason needed, stale opinion blocked)');
 // 책임자·개발 담당 배정: 조회자는 보기만, 없는 분류·틀린 날짜·늦은 저장을 막고 이력은 쌓임
 await req('duty',{ref:'003',owner:'직원 A'},v,403);await req('duty',null,'',401);
 for(const b of [{ref:'3'},{ref:'ZZ'},{ref:'HR-99'},{ref:'HR-04-01'},{ref:'003',due:'2027-02-30'},{ref:'003',due:'내일'},{ref:'003',owner:'x'.repeat(41)}])await req('duty',b,e,400);
 let duty=(await req('duty',{ref:'003',owner:'직원 A',due:'2027-01-15'},e)).duties;assert.equal(duty.length,1);
 await req('duty',{ref:'003',owner:'직원 B'},e,409);
 await req('duty',{ref:'003',owner:'직원 B',base:duty[0].id},e);await req('duty',{ref:'HR-04',dev:'직원 C'},e);await req('duty',{ref:'HR',owner:'직원 D'},a);
 duty=(await req('duty',null,v)).duties;assert.equal(duty.length,4);assert.equal(duty.find(x=>x.ref==='003').owner,'직원 B');
 console.log('PASS: duty assignment (viewer read only, bad ref and date, stale save, history)');
 // 공통코드(Dictionary): 조회자·편집자 모두 그룹·값을 더하고 고침(로그인은 필요). 마스터와 겹치는 그룹·중복·늦은 저장을 막고 이력을 남김
 const seedD=require('../master-code/common_code.json'),D0=await req('dict',null,v);
 await req('dict',null,'',401);
 assert.equal(D0.groups.length,seedD.groups.length);assert.equal(D0.codes.length,seedD.groups.reduce((n,g)=>n+g.codes.length,0));
 const G={op:'group',isNew:true,group:'TEST_KIND',name:'검증 구분',category:'종류·구분',owner:'',desc:'',sort:990,use:'Y'},C={op:'code',isNew:true,group:'TEST_KIND',code:'a1',name:'첫째',desc:'',sort:10,use:'Y'};
 for(const x of [{group:'EMP_STATUS'},{name:'재직 상태'},{name:' 재직·상태 '},{group:'GENDER'},{name:'성별'},{group:'한글'},{group:'1A'},{name:''},{category:'모름'},{category:'업무 분류'},{sort:-1}])await req('dict',{...G,...x},e,400);
 for(const r of seedD.reserved)assert.match((await req('dict',{...G,name:r.names[0]},e,400)).error,/마스터코드/);
 await req('dict',G,v);   // 조회자가 그룹을 더함
 let D=await req('dict',C,e),c0=D.codes.find(x=>x.group==='TEST_KIND');
 assert.equal(c0.code,'A1');
 for(const x of [{},{code:'B1'},{code:'값',name:'둘째'},{code:'B1',name:''},{group:'NONE',code:'B1'}])await req('dict',{...C,...x},e,400);
 const up={...c0,op:'code',code:'A2',name:'고친 값',use:'N'};
 D=await req('dict',up,v);const c1=D.codes.find(x=>x.id===c0.id);   // 조회자가 값을 고침const c1=D.codes.find(x=>x.id===c0.id);
 assert.equal(c1.code,'A2');assert.equal(c1.use,'N');assert.equal(c1.ver,2);
 await req('dict',{...up,name:'늦은 저장'},a,409);
 await req('dict',{...up,ver:2,group:'GENDER'},a,400);
 assert.equal((await req('dict',{...up,ver:2},a)).codes.find(x=>x.id===c0.id).ver,2);
 const g0=D.groups.find(x=>x.group==='TEST_KIND');
 await req('dict',{...g0,op:'group',name:'결재 상태'},e,400);
 await req('dict',{...g0,op:'group',name:'검증 구분 2'},e);await req('dict',{...g0,op:'group',name:'또'},e,409);
 const {log}=await req('dict?log=TEST_KIND',null,v);
 assert.deepEqual(log.map(x=>x.action),['그룹 수정','값 수정','값 추가','그룹 추가']);assert.equal(log[1].before.code,'A1');assert.equal(log[1].after.code,'A2');assert.equal(log[1].byName,name);
 // 누가 입력·수정했나: 값에 입력한 사람·시각, 이력에 아이디. 이력의 바뀐 내용에는 누가 칸이 섞이지 않음
 assert.equal(c1.createdBy,name);assert.ok(c1.createdAt);assert.equal(log[1].byId,'vu');assert.equal(log[2].byId,'ed');
 assert.ok(!('createdBy' in log[1].before)&&!('createdBy' in log[1].after));
 console.log('PASS: common code seed, edit, master conflict, duplicates, stale save, history');
 // 코드 반영 분포도(/match): 로그인 없으면 401, 조회자도 열림
 assert.equal((await fetch(base+'match')).status,401);
 {const r=await fetch(base+'match',{headers:{Cookie:v}});assert.equal(r.status,200);assert.match(await r.text(),/운영 시스템 매칭/)}
 // 전체 시스템 ERD(/erd)도 로그인 필요, 조회자도 열림
 assert.equal((await fetch(base+'erd')).status,401);
 {const r=await fetch(base+'erd',{headers:{Cookie:v}});assert.equal(r.status,200);assert.match(await r.text(),/전체 시스템 ERD/)}
 // 설계 산출물(/design)도 로그인 필요, 조회자도 열림. 문서 안 링크는 모두 화면 안 문서로 이어짐
 assert.equal((await fetch(base+'design')).status,401);
 {const r=await fetch(base+'design',{headers:{Cookie:v}});assert.equal(r.status,200);const t=await r.text();assert.match(t,/설계 산출물/);assert(!t.includes('/*DATA*/'));
  const D=require('./design.cjs').load(),ids=new Set(D.map(x=>x.id));assert.equal(ids.size,D.length);assert(!ids.has('016'));
  for(const d of D)for(const m of d.html.matchAll(/href="([^"]+)"/g))assert(/^https?:/.test(m[1])||['erd','match','#policy','#flow','#menu','#codes'].includes(m[1])||ids.has(decodeURIComponent(m[1].slice(1))),d.id+' 링크 '+m[1])}
 console.log('PASS: code match, ERD and design pages needs login, viewer can open');
 // 현행화 요청: 조회자도 남김, 대기 중이면 하나만, 사내 PC는 동기화 키로 받아 완료 처리
 await req('matchreq',{},'',401);
 let R=(await req('matchreq',{},v)).requests;assert.equal(R.length,1);assert.equal(R[0].status,'대기');
 R=(await req('matchreq',{},e)).requests;assert.equal(R.length,1);
 assert.equal(await sync('matchinbox',null,'x'),401);
 assert.equal(await sync('matchinbox'),200);
 assert.equal(await sync('matchdone',{id:R[0].id,status:'아무거나'}),400);
 assert.equal(await sync('matchdone',{id:R[0].id,status:'완료',note:'PG 기준 테스트'},'x'),401);
 assert.equal(await sync('matchdone',{id:R[0].id,status:'완료',note:'PG 기준 테스트'}),200);
 assert.equal(await sync('matchdone',{id:R[0].id,status:'완료'}),409);
 R=(await req('matchreq',null,v)).requests;assert.equal(R[0].status,'완료');assert.equal(R[0].note,'PG 기준 테스트');
 assert.equal((await req('matchreq',{},v)).requests[0].status,'대기');
 console.log('PASS: match refresh request (viewer can ask, one pending, sync key marks done)');
 console.log('PASS: master code input (viewer blocked, editor saved), answers (viewer allowed), sync key inbox and decision, decision reviews');
 const {state:u}=await req('save',{type:'batch',rows:[{level:'small',row:{...row,code:'MG-01-84'}}],rev:5},a);
 assert.equal(u.small.length,data.small.length+1);
 await req('access',{id:'ed',disabled:true},a);
 await req('state',null,e,401);
 assert.equal((await req('state',null,v)).state.rev,6);
 assert.equal((await req('state?rev=6',null,v)).state,null);
 await req('logout',{},a);await req('state',null,a,401);
 const S=require('./db.cjs'),db=S.open(tmp),n=t=>db.prepare('SELECT count(*) AS n FROM '+t).get().n;
 assert.equal(n('ERP_SMALL'),data.small.length+1);assert.equal(n('ERP_LOG'),6);assert.equal(S.rev(db),6);
 assert.equal(db.prepare("SELECT dev FROM ERP_SMALL WHERE code=?").get(orig.code).dev,'진행 중');
 assert.deepEqual(S.load(db),(await req('state',null,v)).state);
 // 처음 값에 새 그룹이 생기면 이미 쓰던 DB에도 그 그룹만 더하고, 화면에서 고친 그룹·값은 그대로 둠
 const Dict=require('./dict.cjs'),last=seedD.groups.at(-1),codes=n('ERP_CODE');
 db.prepare('DELETE FROM ERP_CODE WHERE group_code=?').run(last.code);db.prepare('DELETE FROM ERP_CODE_GROUP WHERE group_code=?').run(last.code);
 Dict.fill(db,S.tx);Dict.fill(db,S.tx);
 assert.equal(n('ERP_CODE'),codes);assert.equal(n('ERP_CODE_GROUP'),seedD.groups.length+1);
 assert.equal(db.prepare("SELECT group_name AS x FROM ERP_CODE_GROUP WHERE group_code='TEST_KIND'").get().x,'검증 구분 2');
 assert(db.prepare("SELECT 1 FROM ERP_CODE WHERE group_code='TEST_KIND' AND code='A2'").get());
 console.log('PASS: common code new seed groups added to an existing DB without touching edited ones');
 // 일괄 수정 v1.0: 새 DB에는 바꿀 것이 없어야 하고(처음 값이 이미 새 값), 옛 값이 남은 DB만 바꾸며 화면에서 고친 칸은 둠
 const mark=()=>db.prepare("SELECT after_json AS a FROM ERP_CODE_LOG WHERE group_code='_PATCH' AND action='v1.0'").all().map(r=>JSON.parse(r.a).applied);
 assert.deepEqual(mark(),[0]);
 const run=(q,...x)=>db.prepare(q).run(...x),get=(q,...x)=>db.prepare(q).get(...x);
 run("UPDATE ERP_CODE SET code='LEAVE' WHERE group_code='HR_CHANGE_TYPE' AND code='RESIGN'");
 run("UPDATE ERP_CODE SET use_yn='Y',description='' WHERE group_code='SIDO' AND code='29'");
 run("DELETE FROM ERP_CODE WHERE group_code='SIDO' AND code='12'");
 run("UPDATE ERP_CODE_GROUP SET category='업무 분류' WHERE group_code='PLACE_TYPE'");
 run("UPDATE ERP_CODE_GROUP SET group_name='참여 판정 · 실무 의견',category='업무 분류' WHERE group_code='BID_OPINION'");
 run("UPDATE ERP_CODE_GROUP SET group_name='사람이 고친 이름' WHERE group_code='SITE_OPEN_TYPE'");
 run("UPDATE ERP_CODE_GROUP SET use_yn='Y' WHERE group_code='DUAL_JOB'");
 run("DELETE FROM ERP_CODE_LOG WHERE group_code='_PATCH'");
 Dict.fill(db,S.tx);Dict.fill(db,S.tx);
 assert.deepEqual(mark(),[6]);
 assert(get("SELECT 1 FROM ERP_CODE WHERE group_code='HR_CHANGE_TYPE' AND code='RESIGN'")&&!get("SELECT 1 FROM ERP_CODE WHERE group_code='HR_CHANGE_TYPE' AND code='LEAVE'"));
 assert.equal(get("SELECT use_yn AS x FROM ERP_CODE WHERE group_code='SIDO' AND code='29'").x,'N');
 assert.equal(get("SELECT code_name AS x FROM ERP_CODE WHERE group_code='SIDO' AND code='12'").x,'전남광주통합특별시');
 assert.equal(get("SELECT category AS x FROM ERP_CODE_GROUP WHERE group_code='PLACE_TYPE'").x,'종류·구분');
 assert.deepEqual({...get("SELECT group_name AS n,category AS c FROM ERP_CODE_GROUP WHERE group_code='BID_OPINION'")},{n:'입찰 참여 의견',c:'판정·등급'});
 assert.equal(get("SELECT group_name AS x FROM ERP_CODE_GROUP WHERE group_code='SITE_OPEN_TYPE'").x,'사람이 고친 이름');
 assert.equal(get("SELECT use_yn AS x FROM ERP_CODE_GROUP WHERE group_code='DUAL_JOB'").x,'N');
 assert(get("SELECT 1 FROM ERP_CODE_LOG WHERE group_code='HR_CHANGE_TYPE' AND by_name='공통코드 수정 v1.0' AND action='값 수정'"));
 console.log('PASS: common code patch v1.0 (no-op on a new DB, old values fixed once, edited values kept)');
 db.close();
 console.log('PASS: ERP_ tables hold the saved state');
 console.log('PASS: seed, login, permissions, database, version conflict, proposals, approval, restore, board, hierarchy checks, comments, batch, members, logout');
 process.exit(0)
})().catch(e=>{console.error(e);process.exit(1)});
