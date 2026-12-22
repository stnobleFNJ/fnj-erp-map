(()=>{
'use strict';
const {levels,names,states,phases,ways,devs,biz,zones,fields,init,changes,apply}=Model;
const $=q=>document.querySelector(q), $$=q=>Array.from(document.querySelectorAll(q)), dlg=$('#dlg');
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const attrs=obj=>Object.entries(obj).map(([k,v])=>' data-'+k+'="'+esc(v)+'"').join('');
const keys={tree:'분류 탐색',map:'전체 지도',viz:'시각화',matrix:'사업별 비교',board:'개발 관리',master:'마스터코드 설정',review:'마스터코드 검토',decision:'검토의견 입력',dict:'공통코드(Dictionary) 관리',module:'모듈개발',history:'변경 이력',members:'회원관리'};
const paths={dict:'M5 3h13v18H7a2 2 0 0 1-2-2zM5 18a2 2 0 0 1 2-2h11M9 7h5M9 11h5',decision:'M5 4h14v12H9l-4 4zM8 8h8M8 12h5',members:'M9 11a4 4 0 1 0 0-8a4 4 0 1 0 0 8M2 21v-1a7 7 0 0 1 14 0v1M17 8v6M14 11h6',review:'M4 5h10M4 10h7M4 15h5M4 20h7M13 16l3 3 5-6',module:'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM16.5 13v7M13 16.5h7',master:'M4 6h16M4 12h16M4 18h10M18 16l2 2-2 2M7 3v6M13 9v6M10 15v6',viz:'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8M12 3v5M21 12h-5M5.6 18.4l3.6-3.6',tree:'M3 5h6v5H3zM15 3h6v5h-6zM15 16h6v5h-6zM9 7h3v12h3M12 6h3',map:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',board:'M3 4h18v16H3zM9 4v16M15 4v16M6 8v4M12 8v7M18 8v2',matrix:'M3 4h18v16H3zM3 10h18M3 15h18M9 4v16M15 4v16',history:'M3 11a9 9 0 1 1 2 7M3 4v7h6M12 7v6l4 2',add:'M12 5v14M5 12h14',edit:'m4 16 13-13 4 4-13 13-5 1zM14 6l4 4',search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15 15l6 6',close:'M5 5l14 14M19 5 5 19',refresh:'M4 10a8 8 0 0 1 14-4l2 3M20 3v6h-6M20 14a8 8 0 0 1-14 4l-2-3M4 21v-6h6',data:'M3 6c0-5 18-5 18 0s-18 5-18 0v12c0 5 18 5 18 0V6M3 12c0 5 18 5 18 0',user:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 5 0 0 1 16 0v2',link:'M8 11l-3 3a4 4 0 1 0 5 6l4-4M16 13l3-3a4 4 0 0 0-5-6l-4 4M9 15l6-6',comment:'M3 4h18v13H9l-6 4zM7 9h10M7 13h6',list:'M4 6h1M9 6h12M4 12h1M9 12h12M4 18h1M9 18h12',layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',work:'M3 7h18v13H3zM8 7V3h8v4M3 11l9 3 9-3',book:'M12 6Q7 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15',building:'M2 21h20M5 21V3h10v18M15 10h5v11M9 7h2M9 11h2M9 15h2',open:'M6 9l6 6 6-6',fold:'M6 15l6-6 6 6',people:'M14 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M2 21v-3a8 5 0 0 1 16 0v3M18 4q6 4 0 7M20 14q3 1 3 6'};
const ico=(name,size=18)=>paths[name]?`<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`:'';
const btn=(act,label,i='',cl='',a={})=>`<button type="button" class="${cl}" data-action="${act}"${attrs(a)}>${ico(i)}${label}</button>`;
const ib=(act,label,i,a={})=>`<button type="button" class="mini quiet" aria-label="${esc(label)}" title="${esc(label)}" data-action="${act}"${attrs(a)}>${ico(i)}</button>`;
const options=(list,val)=>list.map(p=>{const [v,t]=Array.isArray(p)?p:[p,p];return `<option value="${esc(v)}"${v===val?' selected':''}>${esc(t)}</option>`}).join('');
const code=x=>'<span class="code">'+esc(x)+'</span>',num=x=>'<span class="num">'+x+'</span>',tag=(x,c='')=>'<span class="tag '+c+'">'+esc(x)+'</span>',badge=r=>tag(r.state,'s'+states.indexOf(r.state)),nf=n=>n.toLocaleString('ko-KR');
const norm=x=>String(x||'').toLowerCase().replace(/[\s·_./-]/g,'');
const time=x=>new Date(x).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',dateStyle:'medium',timeStyle:'short'});
const offline=runtime==='offline',storageKey='fnj-erp-map-v4-local',roleName={admin:'관리자',editor:'편집자',viewer:'조회자'};
let minputs=null,manswers=[],mf={},draft={};
const asking=()=>mf.tab==='ask'||mf.tab==='hr',hrSub={'결정':'결정 14가지','근태 법':'법이 바뀌어 고칠 곳','근태 급함':'가장 급한 것'},subOf=r=>r['키'].startsWith('결정:')?'결정':r['키'].split(':')[0],askPool=()=>mf.tab==='hr'?masterAsk.filter(r=>r['종류']==='근태'):masterAsk;   // draft: 다시 그려도 쓰던 값 추가·응답이 남게
let db,me,view='tree',picked='ED-05-02',aid='ED',bid='ED-05',filter={},rows=[],B={},M={},S={},BC,MC,boardMax={},dialogRev=0,dialogRecord,drag='',noticeTimer,busy=false,historyLimit=35,activeProposal=false,openedTask,scrollToRow=false;
const admin=()=>me.role==='admin',writer=()=>me.role!=='viewer';
const indices=()=>{[B,M,S]=levels.map(l=>Object.fromEntries(db[l].map(r=>[r.code,r])))};
const full=r=>[B[M[r.parent].parent].name,M[r.parent].name,r.name].join('  /  ');
function notify(msg){$('#toast').textContent=msg;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('#toast').textContent='',3500)}
function alertMsg(msg){if(dlg.open&&$('#error')){$('#error').textContent=msg;$('#error').scrollIntoView({block:'nearest'})}else notify(msg)}
function modal(title,body,foot=''){
 dialogRev=db.rev;
 dlg.innerHTML=`<div class="dialoghead"><h2 id="dlgtitle">${esc(title)}</h2>${ib('cancel','닫기','close')}</div><div class="dialogbody">${body}<div class="err" id="error" role="alert"></div></div>${foot?'<div class="dialogfoot">'+foot+'</div>':''}`;
 if(!dlg.open)dlg.showModal();$('.dialogbody').scrollTop=0
}
const close=()=>dlg.close();
const ok=(a,t,d={})=>btn('cancel','취소','','quiet')+btn(a,t,'','primary',d);
// 로그인 세션은 아무 조작이 없으면 2시간 뒤 풀림. 자동 새로고침은 최근 30초 안에 클릭·입력·스크롤이 없으면 idle로 보내 세션을 늘리지 않음
let lastAct=Date.now();for(const t of ['pointerdown','keydown','wheel','touchstart'])addEventListener(t,()=>{lastAct=Date.now()},{capture:true,passive:true});
async function api(path='',body,idle=false){
 const res=await fetch('api/'+path,{method:body?'POST':'GET',cache:'no-store',credentials:'same-origin',headers:{'Content-Type':'application/json','X-FNJ-App':'erp-map',...(idle?{'X-FNJ-Idle':'1'}:{})},body:body?JSON.stringify(body):undefined});
 let data;try{data=await res.json()}catch{throw Error('서버 응답을 확인할 수 없습니다.')}
 if(res.status===401&&path!=='login'){location.reload();throw Error('로그인이 풀렸습니다. 다시 로그인하세요.')}
 if(!res.ok)throw Error(data.error||'요청 처리에 실패했습니다.');return data
}
function readLocal(){let json=localStorage.getItem(storageKey);if(!json)return init(seed);let s=JSON.parse(json);Model.validate(s);return s}
function locate(c){
 if(S[c]){picked=c;bid=S[c].parent;aid=M[bid].parent}
 else if(M[c]){bid=c;aid=M[c].parent;picked=''}
 else if(B[c]){aid=c;bid='';picked=''}
}
function route(){const [v,c]=location.hash.slice(1).split('/');if(Object.hasOwn(keys,v))view=v;if(v==='decision'&&/^\d{3}$/.test(c||''))setTimeout(()=>click({action:'dgo',no:c}).catch(()=>{}),700);else if(c)locate(c)}
function remember(){try{history.replaceState(null,'','#'+view+(view==='tree'?'/'+(picked||bid||aid):''))}catch{}}
async function reload(silent=false){
 if(dlg.open||busy||!db)return;
 const old=db.rev;let x;
 if(offline)x=readLocal();else{const payload=await api('state?rev='+old,undefined,silent&&Date.now()-lastAct>30000);if(payload.me)me=payload.me;x=payload.state}
 if(dlg.open||busy||db.rev!==old)return;
 if(x&&x.rev!==old){db=x;indices();draw();if(silent)notify('다른 사용자의 변경을 반영했습니다.')}
 if(!silent){if(view==='master')minputs=null;if(view==='dict'){dict=null;dd={};clog=null}draw();notify('최신 데이터를 확인했습니다.')}
}
async function save(op,focus){
 if(busy)return;
 busy=true;
 try{
  op.rev=dlg.open?dialogRev:db.rev;
  let next;
  if(offline){
    const commit=()=>{let saved=readLocal();next=apply(saved,op,me);localStorage.setItem(storageKey,JSON.stringify(next))};
    if(navigator.locks)await navigator.locks.request(storageKey,commit);else commit()
  }else next=(await api('save',op)).state;
  db=next;indices();close();
  const last=db.log[0];
  if(focus&&last.type!=='proposal'){filter={};view='tree';locate(focus)}
  draw();notify(last.type==='proposal'?'관리자 검토 요청을 등록했습니다.':'저장했습니다. 변경 이력에서 확인할 수 있습니다.')
 }catch(e){alertMsg(e.message)}finally{busy=false}
}
function selectFilter(k,label,list){
 return `<select class="${filter[k]?'picked':''}" aria-label="${label}" data-filter="${k}">${options([['',label],...list],filter[k]||'')}</select>`
}
function filters(){
 const bizOpt=[...biz.map((b,i)=>[i+'2',b+' · 핵심']),...biz.map((b,i)=>[i+'1',b+' · 함께 사용']),...biz.map((b,i)=>[i+'0',b+' · 둘 다 포함'])];
 return `<div class="filters"><label class="search">${ico('search',20)}<input type="search" id="keyword" autocomplete="off" placeholder="${view==='history'?'변경 내용, 코드, 작성자 검색':'분류명, 코드, 설명, 담당자 검색'}" aria-label="검색" value="${esc(filter.q)}"></label>${view==='history'?btn('pending','승인 대기 '+db.pending.length,'',activeProposal?'primary':''):(
 (view==='matrix'?'':selectFilter('biz','사업 구분 전체',bizOpt))+
 selectFilter('way','교육 방식 전체',[...ways.slice(1),'미지정'])+selectFilter('state','상태 전체',states)+selectFilter('phase','권장 단계 전체',phases)+
 (view==='board'?selectFilter('large','대분류 전체',db.large.map(b=>[b.code,b.name])):'')
 )}<button class="clear" data-action="clear" aria-label="필터 초기화" title="필터 초기화">${ico('refresh')}</button></div>`
}
// 같은 cafe24 서버에 따로 올린 화면 — 로그인한 뒤 머리글 맨 위에 보이고 새 창으로 열림. 로그인이 이어지도록 접속한 주소(fnjdev·fnj.or.kr)를 그대로 씀
const site=location.protocol==='https:'?location.origin+'/':'https://fnjdev.cafe24.com/',links=[['코드 반영 분포도',offline?site+'erp_map/match':'match'],['전체 시스템 ERD',offline?site+'erp_map/erd':'erd'],['설계 산출물',offline?site+'erp_map/design':'design'],['B1 Work Flow',offline?site+'erp_map/design#B1':'design#B1'],['근태·급여 목업',site+'erp_map/timekeeping.html'],['ERP 구조도(ERD)',site+'erp_deck/']];   // 코드 반영 분포도는 같은 앱의 /match(웹판 match.php) — 로그인 필요
const navOk=k=>k!=='members'||(!offline&&admin());
function draw(){
 if(!navOk(view))view='tree';
 $('#nav').innerHTML=Object.entries(keys).filter(([k])=>k!=='decision'&&k!=='members').map(([k,v])=>btn('view',v,k,view===k?'on':'',{view:k})).join('');
 $('#links').innerHTML=links.map(([t,u])=>`<a href="${u}" target="_blank" rel="noopener" title="새 창으로 열기">${t} ↗</a>`).join('');
 $('#account').innerHTML=(navOk('members')&&!offline&&admin()?btn('view','회원관리','members',view==='members'?'on':'',{view:'members'}):'')+btn('data','데이터','data')+btn('account','<span>'+esc(offline?'내 PC':me.name)+'</span>','user','user');
 $('#filterbox').innerHTML=view==='viz'||view==='review'||view==='members'?'':view==='decision'?decisionFilters():view==='master'?masterFilters():view==='module'?modFilters():view==='dict'?dictFilters():filters();
 paint()
}
function paint(){
 const q=norm(filter.q);
 const active=Object.values(filter).some(Boolean);
 rows=db.small.filter(r=>{
   const m=M[r.parent],b=B[m.parent];
   if(filter.biz&&view!=='matrix'){const v=r.usage[filter.biz[0]];if(filter.biz[1]==='0'?v==='0':v!==filter.biz[1])return false}
   return (!filter.large||b.code===filter.large)&&(!filter.way||(r.way||'미지정')===filter.way)&&(!filter.state||r.state===filter.state)&&(!filter.phase||r.phase===filter.phase)&&(!q||norm([b.name,b.code,m.name,m.code,r.code,r.name,r.desc,r.assignee].join(' ')).includes(q))
 });
 BC=new Map();MC=new Map();
 if(!active){for(const b of db.large)BC.set(b.code,[]);for(const m of db.middle)MC.set(m.code,[])}
 for(const r of rows){for(const [map,key] of [[BC,M[r.parent].parent],[MC,r.parent]]){if(!map.has(key))map.set(key,[]);map.get(key).push(r)}}
 if(!BC.has(aid))aid=BC.keys().next().value||'';
 if(!MC.has(bid)||M[bid].parent!==aid)bid=mids(aid)[0]?.code||'';
 const ls=MC.get(bid)||[];if(!ls.some(l=>l.code===picked))picked=ls[0]?.code||'';
 let stats=view==='history'?`<span>전체 기록 <b>${db.log.length}</b></span><span>승인 대기 <b>${db.pending.length}</b></span>`:names.map((t,i)=>`<span>${t}<b>${nf([BC.size,MC.size,rows.length][i])}</b></span>`).join('');
 if(view==='board')stats+=`<span>개발 완료 <b>${rows.filter(r=>r.dev==='완료').length}</b></span>`;
 if(view==='master'){if(minputs===null)loadInputs();const ins=minputs||[];stats=asking()?(p=>`<span>질문 <b>${p.length}</b></span><span>응답 받은 질문 <b>${p.filter(r=>manswers.some(a=>a.key===r['키'])).length}</b></span><span>응답 <b>${manswers.filter(a=>p.some(r=>r['키']===a.key)).length}</b></span>`)(askPool()):(RV?`<span>전사 마스터 <b>${rvMasters().length}</b></span><span>값 <b>${rvMasters().reduce((a,g)=>a+rvVals(g).length,0)}</b></span>`:'')+`<span>원본 묶음 <b>${masterCodes.length}</b></span><span>웹 입력 <b>${ins.length}</b></span><span>검토 대기 <b>${ins.filter(x=>x.status==='검토 대기').length}</b></span>`}
 if(view==='review')stats=RV?(n=>`<span>기준 원장 <b>${n('기준 원장')}</b></span><span>공통 코드 <b>${n('공통 코드')}</b></span><span>파트·근태·계산 <b>${RV.groups.length-n('기준 원장')-n('공통 코드')}</b></span><span>값 <b>${RV.groups.reduce((a,g)=>a+rvVals(g).length,0)}</b></span>`)(k=>RV.groups.filter(g=>g.kind===k).length):'';
 if(view==='decision'){if(dreviews===null)loadReviews();const rv=dreviews||[],L=decisionList?decisionList.decisions:[];stats=`<span>결정 <b>${L.length}</b></span><span>의견 받은 결정 <b>${L.filter(d=>rv.some(x=>x.no===d.no)).length}</b></span><span>검토 완료 <b>${L.filter(d=>dstate(d)==='검토 완료').length}</b></span><span>검토 남음 <b>${L.filter(d=>dstate(d)==='검토 중').length}</b></span><span>검토 의견 <b>${rv.length}</b></span><span>검토자 <b>${new Set(rv.map(x=>x.byId)).size}</b></span>`}
 if(view==='dict'){if(dict===null)loadDict();stats=`<span>그룹 <b>${dict.groups.length}</b></span><span>값 <b>${dict.codes.length}</b></span><span>사용 안 하는 값 <b>${dict.codes.filter(c=>c.use==='N').length}</b></span>`}
 if(view==='members'){if(musers===null)loadUsers();const u=musers||[];stats=`<span>계정 <b>${u.length}</b></span>`+Object.entries(roleName).map(([k,v])=>`<span>${v} <b>${u.filter(x=>x.role===k).length}</b></span>`).join('')+`<span>사용 중지 <b>${u.filter(x=>x.disabled).length}</b></span>`}
 if(view==='module'){if(minputs===null)loadInputs();const m=curMod();stats=m?`<span>모듈 <b>${modules.length}</b></span><span>테이블 <b>${m.data.length}</b></span><span>마스터코드 연계 <b>${m.master.length}</b></span><span>미결정 <b>${m.open.length}</b></span>`:''}
 $('#heading').innerHTML=`<div><div class="row"><h1>${keys[view]}</h1><span class="version">v4.0</span></div><div class="stats">${stats}</div></div><div class="tools">${btn('reload','새로고침','refresh')}${view==='module'&&modules.length?btn('modmd','AI 개발 명세','data','',{id:curMod().id}):view==='review'?(masterReview?btn('reviewopen','새 창으로 열기','map'):''):view==='decision'?btn('view','마스터코드 검토로','review','',{view:'review'}):view==='members'||view==='dict'?'':view!=='history'?btn('xlsx','엑셀 내보내기','data'):''}${writer()&&['tree','map'].includes(view)?btn('new','분류 추가','add','primary'):''}${view==='master'&&asking()?btn('mprint','인쇄','list'):''}${view==='master'&&!asking()&&writer()&&!offline?btn('minput','새로 입력','add','primary'):''}${view==='dict'?btn('cxlsx','엑셀 내보내기','data'):''}${view==='dict'&&cEdit()?btn('cgroup','그룹 추가','add','primary'):''}</div>`;
 const keep=$('.dictgrid aside')?.scrollTop||0;   // 공통코드 그룹 목록의 스크롤 자리를 지킴
 if(view==='viz'){if(!$('#vizframe'))$('#panel').innerHTML=vizView()}else if(view==='review'){if(!$('#reviewframe')){$('#panel').innerHTML=reviewView();const f=$('#reviewframe');if(f)f.srcdoc=masterReview}}else $('#panel').innerHTML=view==='decision'?decisionView():view==='members'?memberView():view==='master'?masterView():view==='module'?modView():view==='dict'?dictView():view==='history'?logView():!BC.size?empty('조건에 맞는 업무가 없습니다.',btn('clear','검색 조건 초기화')):({tree,map:overview,board,matrix})[view]();
 if(keep&&$('.dictgrid aside'))$('.dictgrid aside').scrollTop=keep;
 remember();schedule()
}
const empty=(t,action='')=>`<div class="zero"><p>${esc(t)}</p>${action}</div>`;
const mids=a=>db.middle.filter(m=>m.parent===a&&MC.has(m.code));
const mainBy=z=>db.large.filter(b=>b.zone===z&&BC.has(b.code));
const head=(i,n,c,edit)=>`<div class="colhead">${ico(i)}${n}${num(c)}${edit&&writer()?btn('edit','편집','edit','mini link',{code:edit}):''}</div>`;
const nextCode=(parent,items)=>{for(let i=1;i<10000;i++){let c=parent+'-'+String(i).padStart(2,'0');if(!items[c])return c}return ''};
function tree(){
 const mid=mids(aid),leaves=MC.get(bid)||[];
 const groups=zones.map((z,i)=>{
   const group=mainBy(z);if(!group.length)return '';
   const on=B[aid]?.zone===z, label=ico(['building','people','work','book','layers'][i])+esc(z)+num(group.length);
   return `<div class="group">${on?'<div class="grouphead active">'+label+'</div>'+group.map(b=>btn('choose',code(b.code)+'<span>'+esc(b.name)+'</span>'+num(BC.get(b.code).length),'','node large '+(b.code===aid?'active':''),{code:b.code})).join(''):btn('choose',label+ico('open',16),'','grouphead',{code:group[0].code})}</div>`
 }).join('');
 const mobile=(list,v,i)=>`<label>${names[i]}<select data-choose aria-label="${names[i]}">${options(list.map(x=>[x.code,x.code+'  '+x.name]),v)}</select></label>`;
 return `<div class="tree"><svg class="wires" aria-hidden="true"></svg>
 <section class="desktop">${head('layers','대분류',BC.size,aid)}${groups}</section>
 <section class="desktop">${head('tree','중분류',mid.length,bid)}<div class="stack">${mid.map(m=>btn('choose',code(m.code)+'<span>'+esc(m.name)+'</span>'+num(MC.get(m.code).length),'','node middle '+(bid===m.code?'active':''),{code:m.code})).join('')||empty('등록된 중분류가 없습니다.')}</div></section>
 <div class="mobile">${mobile(db.large.filter(x=>BC.has(x.code)),aid,0)}${mid.length?mobile(mid,bid,1):''}${writer()?'<div class="row full">'+btn('edit','대분류 편집','edit','mini link',{code:aid})+(bid?btn('edit','중분류 편집','edit','mini link',{code:bid}):'')+'</div>':''}</div>
 <section>${head('list','소분류',leaves.length,'')}<div class="stack">${leaves.map(r=>btn('choose','<span>'+esc(r.name)+'</span>'+badge(r),'','node small '+(r.code===picked?'active':''),{code:r.code})).join('')||empty('등록된 소분류가 없습니다.',writer()?btn('new','분류 추가','add'):'')}</div>
 ${picked?detail(S[picked]):''}</section></div>`
}
function labels(r){
 return [2,1].map(n=>biz.filter((_,i)=>r.usage[i]===String(n)).join(' · '))
}
function detail(r,inside=false){
 const [core,shared]=labels(r),comments=db.log.filter(x=>x.type==='review'&&x.code===r.code);
 const values=[['권장 단계',r.phase],['핵심 사용',core],['함께 사용',shared],['교육 방식',r.way],['개발 상태',r.dev],['담당자',r.assignee||'미지정'],['현재 처리처',r.source],['비고',r.note]];
 return `<div class="leafdetail"><div class="sides">${code(r.code)}<div class="row">${inside?badge(r):''}${ib('copy','분류 경로 공유','link',{code:r.code})}</div></div><h2>${esc(r.name)}</h2><p class="desc">${esc(r.desc)}</p><dl class="details">${values.filter(x=>x[1]).map(([k,v])=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl><div class="row btm">${btn('review','검토 의견 '+comments.length,'comment','',{code:r.code})}${writer()?btn('edit','편집','edit','primary',{code:r.code}):''}</div></div>`
}
let frame;
function schedule(){cancelAnimationFrame(frame);frame=requestAnimationFrame(lines)}
function lines(){
 const svg=$('.wires');if(!svg||!svg.clientWidth)return;
 const box=svg.getBoundingClientRect(),p=(e,r)=>{const b=e.getBoundingClientRect();return[(r?b.right:b.left)-box.left,(b.top+b.bottom)/2-box.top]};
 function branch(from,to){
 const a=$(from),list=$$(to);if(!a||!list.length)return '';
 const [x,y]=p(a,true),pts=list.map(e=>p(e,false)),gap=(pts[0][0]-x)/2,center=x+gap;
 return [...pts.keys()].sort((i,j)=>Number(list[i].classList.contains('active'))-Number(list[j].classList.contains('active'))).map(i=>{
  const [u,v]=pts[i],on=list[i].classList.contains('active'),radius=Math.min(9,Math.abs(v-y)/2,gap),s=Math.sign(v-y);
  return `<path d="M${x} ${y}H${center-radius} Q${center} ${y} ${center} ${y+s*radius} V${v-s*radius} Q${center} ${v} ${center+radius} ${v} H${u}" fill="none" stroke="${on?'#0ca78f':'#bacbdb'}" stroke-width="${on?2.2:1.3}"/>`
 }).join('')+`<circle cx="${x}" cy="${y}" r="3.4" fill="#0ca78f"/>`
 }
 svg.innerHTML=branch('.large.active','.middle')+branch('.middle.active','.small')
}
function overview(){
 return `<div class="sheet"><div class="legend">${states.map((v,i)=>`<span><i class="c${i}"></i>${v} ${rows.filter(r=>r.state===v).length}</span>`).join('')}</div>${zones.map((z,i)=>{
 const group=mainBy(z);if(!group.length)return '';
 return `<div class="area"><h3>${ico(['building','people','work','book','layers'][i])}${z}</h3><div class="grid">${group.map(b=>{
   const list=BC.get(b.code),cnt=states.map(s=>list.filter(r=>r.state===s).length);
   return btn('choose',`<span>${code(b.code)} ${esc(b.name)}</span><small>중분류 ${mids(b.code).length} · 소분류 ${list.length}</small><span class="bar" title="${states.map((s,j)=>s+' '+cnt[j]).join(' / ')}">${cnt.map((n,j)=>n?`<i class="c${j}" style="flex:${n}"></i>`:'').join('')}</span>`,'','tile',{code:b.code})
 }).join('')}</div></div>`
 }).join('')}</div>`
}
function matrix(){
 return `<div class="sheet"><div class="legend">소분류 수 ${tag('핵심','s0')}${tag('함께 사용','s2')} <small>숫자를 선택하면 해당 업무가 열립니다.</small></div><div class="matrix"><table><thead><tr><th>대분류</th>${biz.map((b,i)=>'<th>'+b+' · '+rows.filter(r=>r.usage[i]==='2').length+' 핵심</th>').join('')}</tr></thead><tbody>${db.large.filter(b=>BC.has(b.code)).map(b=>{
 const group=BC.get(b.code);return '<tr><th>'+btn('choose',esc(b.name),'','link',{code:b.code})+'</th>'+biz.map((name,i)=>'<td><div class="dual">'+['2','1'].map(k=>{
 const n=group.filter(r=>r.usage[i]===k).length;
 return `<button class="heat ${k==='1'?'common':''}" aria-label="${esc(b.name)} ${name} ${k==='2'?'핵심':'함께 사용'} ${n}개" style="background:${k==='2'?'rgba(34,186,153,':'rgba(109,143,220,'}${n?.09+.38*n/group.length:0})" data-action="cell" data-code="${b.code}" data-key="${i+k}" ${!n?'disabled':''}>${n||'–'}</button>`
 }).join('')+'</div></td>').join('')+'</tr>'
 }).join('')}</tbody></table></div></div>`
}
function board(){
 return '<div class="board">'+devs.map((d,j)=>{
  const arr=rows.filter(r=>r.dev===d),max=boardMax[j]||12;
  return `<section class="column" data-lane="${j}"><h3>${d} ${num(arr.length)}</h3><div class="stack">${arr.slice(0,max).map(r=>`<button class="task" draggable="${writer()}" data-action="task" data-code="${r.code}"><span class="sides">${code(r.code)}${badge(r)}</span><span>${esc(r.name)}</span><small>${esc(M[r.parent].name)}</small><small>${esc(r.assignee||'담당자 미지정')} · ${r.phase.slice(0,3)}</small></button>`).join('')||'<div class="zero">업무 없음</div>'}</div>${arr.length>max?btn('more','더 보기 · '+(arr.length-max)+'개','','more',{idx:j}):''}</section>`
 }).join('')+'</div>'
}


/* ---------- 시각화: viz 구조도(구조도·마인드맵·원형·목록)를 그대로 띄움 ----------
   viz는 엑셀 원본을 읽고 ECharts·SheetJS를 인터넷에서 받으므로 따로 둔 페이지를 안에 엽니다.
   내 PC판: 웹서버(Live Server 등)로 열면 viz/index.html(엑셀 직접 읽기), 파일로 열면 viz/index_단독.html(엑셀을 넣어 둔 사본).
   서버판: server.cjs·web/viz.php가 로그인 확인 뒤 viz/index_단독.html(웹판은 _lib/viz.html)을 줌. */
function vizView(){
 // 서버판(로컬 server.cjs·cafe24 웹판)은 로그인한 사람에게만 'viz' 주소로 엑셀을 넣어 둔 사본을 줌
 const src=(!offline?'viz':location.protocol==='file:'?'index_단독.html':'index.html')+'?embed=1';
 return `<iframe id="vizframe" class="vizframe" title="분류체계 시각화 — 구조도·마인드맵·원형·목록" src="${src}"></iframe><p class="minor vizsrc">엑셀 원본(taxonomy/ 현행 판)을 읽어 그립니다. ERP Map에서 고친 검토 의견·개발 상태는 여기에 나오지 않습니다. <a href="${src.replace('?embed=1','')}" target="_blank" rel="noopener">새 창으로 열기</a></p>`
}

/* ---------- 마스터코드 검토: master-code/FNJ_ERP_마스터코드_검토.html(빌드 때 문자열로 넣음, scripts/build_master_review.py가 만듦)
   검토본을 iframe(srcdoc)에 그대로 띄움 — 내 PC판·로컬 서버·웹판 모두 같은 방식이라 따로 주소가 필요 없음.
   그 안의 데이터(<script id="data">)는 RV로 읽어 '마스터코드 설정'의 전사 마스터 카드(번호순 35개, 필드별 모든 값)를 그림 */
const RV=(()=>{try{const m=/<script type="application\/json" id="data">([\s\S]*?)<\/script>/.exec(masterReview||'');return m?JSON.parse(m[1]):null}catch{return null}})();
const rvVals=g=>g.fields.flatMap(f=>f.values),rvGroup=id=>RV&&RV.groups.find(g=>g.id===id);
const rvTargets=r=>{const c=RV&&RV.crosswalk.find(x=>x.name===r['묶음']);return c?c.targets.map(rvGroup).filter(Boolean):[]};
// 전사 마스터(기준 원장 M · 공통 코드 C) 35개를 번호순 한 목록으로. 기존·신규를 나누지 않음
const rvNum=g=>(g.id[0]==='M'?0:100)+parseInt(g.id.slice(1)),rvMasters=()=>RV?RV.groups.filter(g=>/^[MC]\d/.test(g.id)).sort((a,b)=>rvNum(a)-rvNum(b)):[];
const rvKey=g=>g.id+' '+g.name,rvSrc=g=>RV.crosswalk.filter(x=>x.targets.includes(g.id)).map(x=>x.name);
// 값 칩: 코드 + 표준값. 마우스를 올리면 사내 표기·근거·사례. 흐림 = 보류
const rvChip=v=>`<span class="rv${v.use==='보류'?' rvhold':''}" title="${esc([v.internal.raw&&v.internal.raw!==v.label?'내부 표기 '+v.internal.raw:'',v.internal.kind+(v.internal.ref?' '+v.internal.ref:''),v.case,v.use==='검토'?'':v.use].filter(Boolean).join(' · '))}"><b>${esc(v.code)}</b> ${esc(v.label)}</span>`;
function reviewView(){
 if(!masterReview)return empty('마스터코드 검토본이 없습니다. python scripts/build_master_review.py 로 만든 뒤 다시 빌드하세요.');
 return `<iframe id="reviewframe" class="vizframe" title="마스터코드 검토 — 기준 원장·공통 코드·파트 코드 옵션값과 내부값 대조"></iframe><p class="minor vizsrc">원본: master-code/FNJ_ERP_마스터코드_검토.html${RV?` (검토일 ${esc(RV.reviewDate)} · ${esc(RV.status)})`:''} — 검토 제안이며 회사 승인 전입니다. 값을 더하거나 고치자는 의견은 '마스터코드 설정'에서 입력합니다.</p>`
}
/* 마스터코드 설정 카드에 붙는 검토안 상자. 값 칩: 실선 = 내부 자료(기준코드·Campus·근태 명세 등)에 있던 값, 점선 = 신규 검토 값, 흐림 = 보류 */
function rvBox(gs,open=false){
 if(!gs.length)return '';
 const one=g=>`<div class="rvg"><p><b>${code(g.id)} ${esc(g.name)}</b> ${tag(g.stage+'차')} ${g.pending.length?tag('결정 '+g.pending.join('·'),'s2'):''}</p><p class="minor">${esc(g.rule)}</p>${g.fields.map(f=>`<div class="rvf"><small>${esc(f.title)} · ${esc(f.mode)} · ${f.values.length}</small><div class="chips">${f.values.map(rvChip).join('')}</div>${f.note?`<p class="minor">${esc(f.note)}</p>`:''}</div>`).join('')}${g.compare?`<p class="minor">대조: ${esc(g.compare)}</p>`:''}</div>`;
 const n=gs.reduce((a,g)=>a+rvVals(g).length,0);
 return `<details class="mreview"${open?' open':''}><summary>검토안 ${gs.map(g=>g.id).join(' · ')} — 값 ${n}개</summary>${gs.map(one).join('')}<p class="minor">${btn('view','마스터코드 검토 열기','review','mini',{view:'review'})} 값에 마우스를 올리면 사내 표기와 근거가 보입니다 · 흐림 = 보류</p></details>`
}
/* ---------- 마스터코드 설정: master-code/master_code.csv(빌드 때 넣음)를 보고, 편집자 이상이 값 추가·고침·새 묶음을 입력
   입력은 서버 DB(ERP_MASTER_INPUT)에 '검토 대기'로 저장. 반영 여부는 분류표 저장소에서 scripts/master_inbox.py로 정함 */
const mstate={'기준코드에 있음':'s0','고쳐야 함':'s1','분류표에만 있음':'s2'},istate={'검토 대기':'s1','반영':'s0','반려':''};
const splitVals=v=>String(v).split(/\s+·\s+/).filter(Boolean);
/* 마스터 구분(06_전사_마스터코드.md): 기준 원장·공통 코드가 전사 마스터. 필터 기본값('')은 마스터만, '전체'는 모든 묶음 */
const MKINDS=['기준 원장','공통 코드','파트 코드','합침','코드 아님'],isMaster=r=>r['마스터 구분']==='기준 원장'||r['마스터 구분']==='공통 코드';
const kstate={'기준 원장':'s0','공통 코드':'s0','합침':'s2','코드 아님':''};
const mkOk=r=>!mf.mk?isMaster(r):mf.mk==='전체'||r['마스터 구분']===mf.mk,unified=()=>!mf.mk&&!!RV;
const mOrder=r=>{const n=r['마스터 번호']||'',k=MKINDS.indexOf(r['마스터 구분']);return n?(n[0]==='M'?0:1)*100+parseInt(n.slice(1)):200+(k<0?9:k)};
function loadInputs(){
 if(offline){minputs=[];return}
 minputs=[];api('master').then(r=>{minputs=r.inputs;manswers=r.answers||[];if(view==='master')paint()}).catch(e=>notify(e.message))
}
function masterFilters(){
 const uniq=(k,list=masterCodes)=>[...new Set(list.map(r=>r[k]).filter(Boolean))];
 const tabs=`<div class="mtabs" role="tablist">${[['codes','마스터 '+(RV?rvMasters().length:masterCodes.filter(isMaster).map(r=>r['마스터 번호']).filter((v,i,a)=>a.indexOf(v)===i).length)+' · 묶음 '+masterCodes.length],['ask','확인할 것 '+masterAsk.length],['hr','근태 '+masterAsk.filter(r=>r['종류']==='근태').length]].map(([k,l])=>`<button type="button" role="tab" aria-selected="${(mf.tab||'codes')===k}" data-action="mtab" data-tab="${k}">${l}</button>`).join('')}</div>`;
 if(asking()){
  const sel=(k,label,list)=>`<select class="${mf[k]?'picked':''}" aria-label="${label}" data-mfilter="${k}">${options([['',label],...list],mf[k]||'')}</select>`;
  return tabs+`<div class="filters"><label class="search">${ico('search',20)}<input type="search" id="mkeyword" autocomplete="off" placeholder="질문, 묶음, 지금 안, 응답 검색" aria-label="검색" value="${esc(mf.q)}"></label>${mf.tab==='hr'?sel('sub','근태 전체',Object.entries(hrSub)):sel('kind','종류 전체',uniq('종류',masterAsk))}${sel('ans','응답 전체',[['없음','응답 없음'],['있음','응답 있음']])}<button class="clear" data-action="mclear" aria-label="필터 초기화" title="필터 초기화">${ico('refresh')}</button></div>`
 }
 const sel=(k,label,list)=>`<select class="${mf[k]?'picked':''}" aria-label="${label}" data-mfilter="${k}">${options([['',label],...list],mf[k]||'')}</select>`;
 return tabs+`<div class="filters"><label class="search">${ico('search',20)}<input type="search" id="mkeyword" autocomplete="off" placeholder="묶음, 값, 근거, 관련 결정 검색" aria-label="검색" value="${esc(mf.q)}"></label>${sel('mk','전사 마스터',[...(RV?MKINDS.slice(2):MKINDS).map(k=>[k,'원본 묶음 · '+k]),['전체','원본 묶음 전체']])}${sel('state','현재 상태 전체',uniq('현재 상태'))}${sel('area','영역 전체',uniq('주로 쓰는 영역'))}${sel('input','웹 입력 전체',[['있음','웹 입력 있음'],['대기','검토 대기 있음']])}<button class="clear" data-action="mclear" aria-label="필터 초기화" title="필터 초기화">${ico('refresh')}</button></div>`
}
function inputRow(x){
 return `<div class="minput"><div class="sides"><span>${tag(x.kind)} <b>${esc(x.group)}</b></span>${tag(x.status,istate[x.status])}</div><p>${esc(x.value)}</p>${x.reason?`<p class="minor">이유·근거: ${esc(x.reason)}</p>`:''}<p class="minor">${esc([x.area,x.codes].filter(Boolean).join(' · '))}${x.area||x.codes?' · ':''}${esc(x.byName)} · ${esc(time(x.created))}${x.decision?' · 결정 메모: '+esc(x.decision):''}</p></div>`
}
function masterView(){
 if(asking())return askView();
 const q=norm(mf.q),ins=minputs||[],by=g=>ins.filter(x=>x.group===g),known=new Set(masterCodes.map(r=>r['묶음']));
 const list=masterCodes.filter(r=>{const g=by(r['묶음']);return mkOk(r)&&(!mf.state||r['현재 상태']===mf.state)&&(!mf.area||r['주로 쓰는 영역']===mf.area)&&(!mf.input||(mf.input==='있음'?g.length:g.some(x=>x.status==='검토 대기')))&&(!q||norm(Object.values(r).join(' ')+' '+g.map(x=>x.value+' '+x.reason).join(' ')).includes(q))}).sort((a,b)=>mOrder(a)-mOrder(b));
 for(const g of rvMasters()){known.add(rvKey(g));known.add(g.name)}
 const fresh=ins.filter(x=>!known.has(x.group)&&(!q||norm(x.group+' '+x.value+' '+x.reason).includes(q)));
 // 기본 보기: 마스터코드 검토의 전사 마스터 35개. 카드마다 필드별 모든 값. 웹 입력의 묶음 이름은 '번호 이름'(예: C10 고용·지급 구분)
 const rvIns=g=>{const src=rvSrc(g);return ins.filter(x=>x.group===rvKey(g)||x.group===g.name||src.includes(x.group))};
 const masters=unified()?rvMasters().filter(g=>{const src=rvSrc(g),rows=masterCodes.filter(r=>src.includes(r['묶음'])),gi=rvIns(g);return (!mf.state||rows.some(r=>r['현재 상태']===mf.state))&&(!mf.area||rows.some(r=>r['주로 쓰는 영역']===mf.area))&&(!mf.input||(mf.input==='있음'?gi.length:gi.some(x=>x.status==='검토 대기')))&&(!q||norm([g.id,g.name,g.kind,g.owner,g.record,g.rule,g.example,g.rationale||'',src.join(' '),rvVals(g).map(v=>v.code+' '+v.label+' '+v.internal.raw).join(' '),gi.map(x=>x.value+' '+x.reason).join(' ')].join(' ')).includes(q))}):[];
 const rcard=g=>{const k=rvKey(g),src=rvSrc(g),gi=rvIns(g),have=new Set(rvVals(g).flatMap(v=>[v.label,v.code])),dl=[['주관 기능',g.owner],['관리 단위',g.record],['입력 원칙',g.rule],['공통으로 두는 이유',g.rationale],['사례',g.example],['원본 묶음',src.join(' · ')],['관련 결정',g.pending.join(' · ')],['근거',g.evidence]];
  const add=gi.filter(x=>x.kind==='값 추가'&&x.status!=='반려').flatMap(x=>splitVals(x.value).filter(v=>!have.has(v)).map(v=>`<span class="pend${x.status==='반영'?' ok':''}" title="${esc(x.status+' · '+x.byName)}">+ ${esc(v)}</span>`)).join('');
  return `<article class="mcard" id="m-${g.id}"><div class="sides"><h3>${code(g.id)} ${esc(g.name)}</h3><div class="row">${tag(g.kind,'s0')}${tag(g.stage+'차')}${g.pending.length?tag('결정 '+g.pending.join('·'),'s2'):''}</div></div>${g.fields.map(f=>`<div class="rvf"><small>${esc(f.title)} · ${esc(f.mode)} · ${f.values.length}개</small><div class="chips">${f.values.map(rvChip).join('')}</div>${f.note?`<p class="minor">${esc(f.note)}</p>`:''}</div>`).join('')}${add?`<div class="rvf"><small>웹 입력</small><div class="chips">${add}</div></div>`:''}${writer()&&!offline?`<div class="maddval"><input id="mv-${g.id}" data-addval="${g.id}" value="${esc(draft['mv-'+g.id]||'')}" maxlength="200" autocomplete="off" placeholder="더할 값 (여러 개는 ' · '로 나눔)" aria-label="${esc(k)}에 값 추가"><button type="button" class="mini" data-action="maddval" data-i="${g.id}">${ico('add')}추가</button></div>`:''}<dl class="details">${dl.filter(x=>x[1]).map(([t,v])=>'<dt>'+t+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl>${gi.length?'<div class="minputs">'+gi.map(inputRow).join('')+'</div>':''}${writer()&&!offline?'<div class="row btm">'+btn('minput','고침·자세히 입력','edit','mini',{group:k})+btn('view','검토에서 보기','review','mini',{view:'review'})+'</div>':''}</article>`};
 const note=offline?'내 PC판에서는 볼 수만 있습니다. 입력은 웹판(로그인)에서 하면 DB에 저장됩니다.':!writer()?'조회자는 볼 수만 있습니다. 입력은 편집자 이상이 합니다.':"입력한 내용은 '검토 대기'로 DB에 저장되고, 분류표 담당이 저장소에서 반영 여부를 정합니다. 반영되면 다음 배포 때 이 목록에 들어옵니다.";
 const card=r=>{const i=masterCodes.indexOf(r),g=by(r['묶음']),have=new Set(splitVals(r['값'])),dl=[['주인',r['주인']],['옮긴 곳',r['옮긴 곳']],['주로 쓰는 영역',r['주로 쓰는 영역']],['분류 코드',r['분류 코드']],['관련 결정',r['관련 결정']],['근거',r['근거']]];
  return `<article class="mcard"><div class="sides"><h3>${r['마스터 번호']?code(r['마스터 번호'])+' ':''}${esc(r['묶음'])}</h3><div class="row">${r['마스터 구분']?tag(r['마스터 구분'],kstate[r['마스터 구분']]||''):''}${tag(r['현재 상태'],mstate[r['현재 상태']]||'')}${r['확정 여부']?tag(r['확정 여부']):''}</div></div><div class="chips">${splitVals(r['값']).map(v=>'<span>'+esc(v)+'</span>').join('')}${g.filter(x=>x.kind==='값 추가'&&x.status!=='반려').flatMap(x=>splitVals(x.value).filter(v=>!have.has(v)).map(v=>`<span class="pend${x.status==='반영'?' ok':''}" title="${esc(x.status+' · '+x.byName)}">+ ${esc(v)}</span>`)).join('')}</div>${rvBox(rvTargets(r))}${writer()&&!offline?`<div class="maddval"><input id="mv-${i}" data-addval="${i}" value="${esc(draft['mv-'+i]||'')}" maxlength="200" autocomplete="off" placeholder="더할 값 (여러 개는 ' · '로 나눔)" aria-label="${esc(r['묶음'])}에 값 추가"><button type="button" class="mini" data-action="maddval" data-i="${i}">${ico('add')}추가</button></div>`:''}<dl class="details">${dl.filter(x=>x[1]).map(([k,v])=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl>${g.length?'<div class="minputs">'+g.map(inputRow).join('')+'</div>':''}${writer()&&!offline?'<div class="row btm">'+btn('minput','고침·자세히 입력','edit','mini',{group:r['묶음']})+'</div>':''}</article>`};
 return `<div class="sheet"><p class="hint">${note}</p>${fresh.length?`<h3 class="note">새 묶음 입력 ${num(fresh.length)}</h3><div class="minputs">${fresh.map(inputRow).join('')}</div>`:''}<div class="mgrid note">${(unified()?masters.map(rcard):list.map(card)).join('')||empty('조건에 맞는 묶음이 없습니다.',btn('mclear','검색 조건 초기화'))}</div></div>`
}
/* 확인할 것: master-code/check_questions.csv(scripts/master_questions.py가 만듦)의 질문을 보이고, 응답을 ERP_MASTER_ANSWER에 저장
   응답은 로그인한 사람 누구나(조회자 포함). 저장소로는 scripts/master_inbox.py answers --save 로 받아 감 */
function askView(){
 const q=norm(mf.q),ans=k=>manswers.filter(a=>a.key===k);
 const list=masterAsk.map((r,i)=>[r,i]).filter(([r])=>{const a=ans(r['키']);return (mf.tab!=='hr'||r['종류']==='근태')&&(!mf.sub||subOf(r)===mf.sub)&&(!mf.kind||r['종류']===mf.kind)&&(!mf.ans||(mf.ans==='있음'?a.length:!a.length))&&(!q||norm(Object.values(r).join(' ')+' '+a.map(x=>x.choice+' '+x.answer).join(' ')).includes(q))});
 const note=(mf.tab==='hr'?'근태·휴가 규정(docs/FNJ_통합ERP_근태규정정리_v1.0_요약.md)에서 정해야 할 결정 14가지, 법이 바뀌어 고칠 곳, 가장 급한 것입니다. 결정이 확정되기 전까지 근태 값(연차 일수·대휴 비율·수당 비율 등)은 확정값이 아니라 제안입니다. ':'')+(offline?'내 PC판에서는 질문을 보고 인쇄만 합니다. 응답은 웹판(로그인)에서 하면 DB에 저장됩니다.':'응답은 DB에 저장되고 누가 언제 답했는지 함께 남습니다. 같은 질문에 여러 번 답할 수 있고, 분류표 담당이 모아서 마스터코드와 결정 기록에 반영합니다.');
 const pool=askPool(),got=pool.filter(r=>ans(r['키']).length).length;
 const card=([r,i])=>{const a=ans(r['키']),vals=r['종류']==='값 확인'||r['종류']==='고칠 안';
  return `<article class="mcard ask" id="ask-${i}"><div class="sides"><div class="row"><span class="qno">${i+1}</span>${tag(r['종류']==='근태'?hrSub[subOf(r)]:r['종류'],r['종류']==='결정'||subOf(r)==='결정'?'s1':r['종류']==='고칠 안'||subOf(r)==='근태 법'?'s2':'')}${r['묶음']&&r['종류']!=='결정'&&r['종류']!=='근태'?'<b>'+esc(r['묶음'])+'</b>':''}</div>${tag(a.length?'응답 '+a.length+'건':'응답 없음',a.length?'s0':'')}</div><p class="qtext">${esc(r['질문'])}</p>${r['지금 안']?`<div class="qnow"><small>지금 안</small>${vals?'<div class="chips">'+splitVals(r['지금 안']).map(v=>'<span>'+esc(v)+'</span>').join('')+'</div>':'<p>'+esc(r['지금 안'])+'</p>'}</div>`:''}<dl class="details">${[['걸리는 묶음',r['종류']==='결정'||r['종류']==='근태'?r['묶음']:''],['관련 결정',r['관련 결정']],['관련 코드',r['관련 코드']],['물어볼 곳',r['물어볼 곳']],['고를 것',r['선택지']]].filter(x=>x[1]).map(([k,v])=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl>${a.length?'<div class="minputs">'+a.map(x=>`<div class="minput"><div class="sides"><span>${x.choice?tag(x.choice,'s0'):''} <b>${esc(x.byName)}</b></span><span class="minor">${esc(time(x.created))}</span></div>${x.answer?'<p>'+esc(x.answer)+'</p>':''}</div>`).join('')+'</div>':''}${offline?'':`<div class="qform"><div class="qchoice" role="radiogroup" aria-label="고를 것">${splitVals(r['선택지']).map(v=>`<label><input type="radio" name="qc-${i}" value="${esc(v)}"${draft['qc-'+i]===v?' checked':''}>${esc(v)}</label>`).join('')}</div><textarea id="qa-${i}" maxlength="1000" placeholder="응답·이유를 적어 주세요" aria-label="응답">${esc(draft['qa-'+i]||'')}</textarea><div class="row btm">${btn('manswer','응답 저장','comment','mini primary',{i})}</div></div>`}<div class="qprint">선택: ${esc(r['선택지'])}<br>응답: </div></article>`};
 return `<div class="sheet"><p class="hint">${note}</p><p class="hint printonly">${mf.tab==='hr'?'근태 확인할 것':'마스터코드 확인할 것'} · 질문 ${pool.length}개 · 응답 받은 질문 ${got}개 · ${esc(time(Date.now()))}</p><div class="mgrid asks note">${list.map(card).join('')||empty('조건에 맞는 질문이 없습니다.',btn('mclear','검색 조건 초기화'))}</div></div>`
}
/* ---------- 검토의견 입력: docs/결정/결정_목록.json(빌드 때 넣음, scripts/make_decision_list.py가 만듦)의 사내 결정마다 검토 의견을 받음
   '마스터코드 검토' > 근거등록 > 사내 결정의 '입력하기'로 들어옴. 의견은 DB(ERP_DECISION_REVIEW)에 검토자 계정·권한·시각과 함께 쌓고 고치거나 지우지 않음 */
let dreviews=null,dmarks=[],df={};
const djudge=no=>Review.judge((dreviews||[]).filter(x=>x.no===no),dmarks.filter(m=>m.no===no)),dstate=d=>Review.state(d.state,djudge(d.no)),dtag={'검토 완료':'s0','확정':'s0','검토 중':'s1'};
const dset=r=>{const same=JSON.stringify([dreviews,dmarks])===JSON.stringify([r.reviews,r.marks]);dreviews=r.reviews;dmarks=r.marks;return !same};
// 정책 결정대장이나 다른 사람이 바꾼 것을 25초마다 맞춤. 글을 쓰는 동안에는 화면을 다시 그리지 않음
setInterval(()=>{if(view==='decision'&&!offline&&me&&!document.hidden&&!dlg.open&&!/^(TEXTAREA|INPUT)$/.test(document.activeElement?.tagName||''))api('decision',null,true).then(r=>{if(dset(r))draw()}).catch(()=>{})},25000);
const DCHOICE=['제안 동의','다른 안','추가 확인 필요','기타'],dcls={'제안 동의':'s0','다른 안':'s1','추가 확인 필요':'s2'};
function loadReviews(){
 if(offline){dreviews=[];return}
 dreviews=[];api('decision').then(r=>{dset(r);if(view==='decision')draw()}).catch(e=>notify(e.message))
}
function decisionFilters(){
 const sel=(k,label,list)=>`<select class="${df[k]?'picked':''}" aria-label="${label}" data-dfilter="${k}">${options([['',label],...list],df[k]||'')}</select>`;
 return `<div class="filters"><label class="search">${ico('search',20)}<input type="search" id="dkeyword" autocomplete="off" placeholder="결정, 정할 사람, 마스터 코드, 의견 검색 (예: 노무사, C12)" aria-label="검색" value="${esc(df.q||'')}"></label>${sel('grp','묶음 전체',(decisionList?decisionList.groups:[]).map(g=>[g.name,g.name]))}${sel('st','검토 상태 전체',[['검토 중','검토 중(남은 것 있음)'],['검토 완료','검토 완료'],['미결','의견 없음'],['확정','확정']])}${sel('has','의견 전체',[['있음','의견 있음'],['없음','의견 없음'],['나','내가 의견 낸 결정']])}<button class="clear" data-action="dclear" aria-label="필터 초기화" title="필터 초기화">${ico('refresh')}</button></div>`
}
function decisionView(){
 if(!decisionList)return empty('결정 목록이 없습니다. python scripts/make_decision_list.py 를 실행한 뒤 다시 빌드하세요.');
 const rv=dreviews||[],by=n=>rv.filter(x=>x.no===n),q=norm(df.q||''),D=decisionList;
 const ok=d=>{const r=by(d.no);return (!df.grp||D.groups.find(g=>g.name===df.grp).nos.includes(d.no))&&(!df.st||dstate(d)===df.st)&&(!df.has||(df.has==='있음'?r.length:df.has==='없음'?!r.length:r.some(x=>x.byId===me.id)))&&(!q||norm(JSON.stringify(d)+' '+r.map(x=>x.opinion+' '+x.byName+' '+x.choice).join(' ')).includes(q))};
 const people=Object.values(rv.reduce((a,x)=>{const p=a[x.byId]||(a[x.byId]={id:x.byId,name:x.byName,role:x.byRole,n:0,last:x.created,nos:new Set()});p.n++;p.nos.add(x.no);if(x.created>p.last)p.last=x.created;return a},{})).sort((a,b)=>b.last.localeCompare(a.last));
 const hist=people.length?`<details class="note dhist"><summary>검토자 이력 ${people.length}명 · 의견 ${rv.length}건</summary><table class="dtable"><thead><tr><th>검토자</th><th>계정</th><th>권한</th><th>의견</th><th>의견 낸 결정</th><th>마지막 입력</th></tr></thead><tbody>${people.map(p=>`<tr><td><b>${esc(p.name)}</b></td><td>${esc(p.id)}</td><td>${esc(roleName[p.role]||p.role)}</td><td>${p.n}</td><td>${[...p.nos].sort().map(n=>`<button type="button" class="link" data-action="dgo" data-no="${n}">${n}</button>`).join(' ')}</td><td>${esc(time(p.last))}</td></tr>`).join('')}</tbody></table></details>`:'';
 const row=x=>`<div class="minput"><div class="sides"><span>${x.choice?tag(x.choice,dcls[x.choice]||''):''} <b>${esc(x.byName)}</b> <small class="minor">${esc(x.byId)} · ${esc(roleName[x.byRole]||x.byRole)}</small></span><span class="minor">${esc(time(x.created))}</span></div><p>${esc(x.opinion)}</p></div>`;
 const card=d=>{const r=by(d.no),j=djudge(d.no),st=dstate(d),dl=[['정할 것',d.ask],['지금 상황',d.now.join(' / ')],['제안',d.plan?d.plan+' (확정 전 제안)':''],['정할 사람',d.who+(d.due?' · 기한 '+d.due:'')],['걸리는 마스터',d.masters.map(m=>m.join(' ')).join(' · ')],['관련 분류',[d.part,d.codes].filter(Boolean).join(' · ')],['출처',d.src+' · docs/결정/'+d.file]];
  return `<article class="mcard ask" id="dec-${d.no}"><div class="sides"><div class="row"><span class="qno">${d.no}</span><b>${esc(d.title)}</b></div><div class="row">${tag(st,dtag[st]||'')}${j.kinds.map(k=>tag(k,'s2')).join('')}${tag(r.length?'의견 '+r.length+'건':'의견 없음',r.length?'s0':'')}</div></div><dl class="details">${dl.filter(x=>x[1]).map(([k,v])=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl>${d.note?`<p class="hint">${esc(d.note)}</p>`:''}${r.length?'<div class="minputs">'+r.map(row).join('')+'</div>':''}${j.s&&!/^(확정|보류|바뀜)/.test(d.state)?`<div class="row"><span class="minor">${j.mark?`${esc(j.mark.byName)} 판단 · ${esc(j.mark.note||'이유 없음')}`:j.s==='완료'?'의견을 읽어 판단: 더 묻거나 확인할 것이 없음':'의견을 읽어 판단: '+esc(j.kinds.join(' · '))+'이(가) 남음'}</span>${writer()&&!offline?btn('dmark',j.s==='완료'?'검토 중으로':'검토 완료로','','mini',{no:d.no,st:j.s==='완료'?'진행':'완료'})+(j.mark?btn('dmark','자동 판단으로','','mini quiet',{no:d.no,st:''}):''):''}</div>`:''}${offline?'':`<div class="qform"><div class="qchoice" role="radiogroup" aria-label="의견 구분">${DCHOICE.map(v=>`<label><input type="radio" name="dc-${d.no}" value="${v}"${draft['dc-'+d.no]===v?' checked':''}>${v}</label>`).join('')}</div><textarea id="dt-${d.no}" maxlength="2000" placeholder="검토 의견을 적어 주세요 (제안에 대한 찬반, 다른 안, 근거)" aria-label="검토 의견">${esc(draft['dt-'+d.no]||'')}</textarea><div class="row btm"><span class="minor">${esc(me.name)} (${esc(me.id)} · ${roleName[me.role]})로 저장됩니다</span>${btn('dsave','의견 저장','comment','mini primary',{no:d.no})}</div></div>`}</article>`};
 const note=offline?'내 PC판에서는 결정과 의견을 볼 수만 있습니다. 의견 입력은 웹판·로컬 서버에서 로그인한 뒤 합니다.':"로그인한 사람 누구나 의견을 남길 수 있습니다. 의견은 검토자 계정·권한·시각과 함께 DB에 쌓이고, 고치거나 지우지 않습니다. 생각이 바뀌면 새 의견을 더하세요. 의견 내용을 읽어 검토가 끝났는지 저절로 판단하고, 정책 결정대장에도 똑같이 보입니다. 노무사 답을 받았으면 '검토 완료'라고 쓰고 결과를 적으세요. '제안'은 출처 문서의 안일 뿐 확정값이 아닙니다.";
 const first=`<div class="hint">먼저 정하면 좋은 것: ${D.first.map(([n,t])=>`<b>${esc(n)}</b> ${esc(t)}`).join(' · ')}</div>`;
 const body=[['검토 중','검토가 남은 것','노무사 확인, 내부 검토, 답할 질문이 있어 따로 챙깁니다'],['미결','의견 없는 것','아직 의견이 없습니다'],['검토 완료','검토 완료','의견이 정리됐습니다. 정할 사람이 확정하면 끝납니다'],['','확정·보류','결정 기록에서 정했습니다']].map(([s,t,x])=>{const ds=D.decisions.filter(d=>s?dstate(d)===s:!['검토 중','미결','검토 완료'].includes(dstate(d))).filter(ok);return ds.length?`<h3 class="note">${t} ${ds.length} <small class="minor">${x}</small></h3><div class="mgrid asks note">${ds.map(card).join('')}</div>`:''}).join('');
 return `<div class="sheet"><p class="hint">${note}</p>${first}${hist}${body||empty('조건에 맞는 결정이 없습니다.',btn('dclear','검색 조건 초기화'))}</div>`
}
/* ---------- 공통코드(Dictionary) 관리: 그룹(ERP_CODE_GROUP)과 값(ERP_CODE)을 로그인한 사람 누구나(조회자 포함) 바로 고침. 바꾼 내용은 ERP_CODE_LOG에 쌓임
   전사 마스터(M·C)와 같은 그룹은 서버가 막음(master-code/common_code.json의 reserved). 지우기는 없고 '사용' 표시를 끔 */
let dict=null,cg='',cf={},clog=null,dd={};   // dd: 아직 저장하지 않은 줄 {값 번호 | 'new:그룹': {ver,code,name,desc,sort,use}}
const CCAT=commonCode.categories,CF=['code','name','desc','sort','use'];
const cEdit=()=>!offline,cCodes=g=>dict.codes.filter(c=>c.group===g),cGroup=()=>dict.groups.find(g=>g.group===cg);
function loadDict(){
 if(offline){let id=0;dict={groups:commonCode.groups.map((g,i)=>({...g,group:g.code,sort:(i+1)*10,use:g.use||'Y'})),codes:commonCode.groups.flatMap(g=>g.codes.map((c,j)=>({...c,id:++id,group:g.code,sort:(j+1)*10})))};return}
 dict={groups:[],codes:[],wait:true};api('dict').then(r=>{dict=r;if(view==='dict')paint()}).catch(e=>notify(e.message))
}
function dictFilters(){
 const sel=(k,label,list)=>`<select class="${cf[k]?'picked':''}" aria-label="${label}" data-cfilter="${k}">${options([['',label],...list],cf[k]||'')}</select>`;
 return `<div class="filters"><label class="search">${ico('search',20)}<input type="search" id="ckeyword" autocomplete="off" placeholder="그룹, 코드, 값 이름 검색 (예: 성별, GENDER, 반려)" aria-label="검색" value="${esc(cf.q||'')}"></label>${sel('cat','종류 전체',CCAT)}${sel('use','사용 여부 전체',[['Y','사용 중인 그룹'],['N','사용 안 하는 그룹']])}<button class="clear" data-action="cclear" aria-label="필터 초기화" title="필터 초기화">${ico('refresh')}</button></div>`
}
const cReserved=()=>[...new Map(commonCode.reserved.map(r=>[r.no,r])).values()];
const cMaster=r=>/^[MC]/.test(r.no)?btn('cmaster',code(r.no)+' '+esc(r.name),'','mini',{q:r.no+' '+r.name}):`<span class="cfix">${code(r.no)} ${esc(r.name)}</span>`;
// 마스터 한 칸의 값과 60% 이상(3개 이상) 겹치면 알림만 띄움
const cOverlap=cs=>{const have=new Set(cs.filter(c=>c.use==='Y').map(c=>norm(c.name)));return commonCode.reserved.filter(r=>{const n=r.values.filter(v=>have.has(norm(v))).length;return n>=3&&n>=.6*Math.min(have.size,r.values.length)})};
const cSame=(a,b)=>CF.every(k=>String(a[k])===String(b[k]));
// 값 표의 '입력'·'최근 수정' 칸: 누가 언제. 처음 값(common_code.json에서 넣은 줄)은 그대로 '처음 값'
const cWho=x=>x.id?`<td class="cwho">${esc(x.createdBy||'')}<br><small class="minor">${esc(time(x.createdAt))}</small></td><td class="cwho">${x.ver>1?esc(x.byName||'')+'<br><small class="minor">'+esc(time(x.updated))+'</small>':'<small class="minor">—</small>'}</td>`:'<td></td><td></td>';
const cNew=g=>({code:'',name:'',desc:'',use:'Y',sort:Math.max(0,...cCodes(g).map(c=>c.sort))+10});
function cType(el){
 const key=el.dataset.dc,k=el.dataset.f,old=dict.codes.find(c=>String(c.id)===key)||cNew(cg);
 const x=dd[key]||(dd[key]={ver:old.ver,...Object.fromEntries(CF.map(f=>[f,old[f]]))});
 x[k]=el.type==='checkbox'?(el.checked?'Y':'N'):el.value;
 if(cSame(x,old))delete dd[key];
 const tr=el.closest('tr');tr.classList.toggle('dirty',!!dd[key]);tr.querySelectorAll('button').forEach(b=>b.disabled=!dd[key])
}
function dictView(){
 if(dict.wait)return empty('공통코드를 불러오는 중입니다.');
 const q=norm(cf.q||''),hit=g=>!q||norm([g.group,g.name,g.desc,g.owner,g.ref,g.category].join(' ')).includes(q)||cCodes(g.group).some(c=>norm(c.code+' '+c.name).includes(q));
 const list=dict.groups.filter(g=>(!cf.cat||g.category===cf.cat)&&(!cf.use||g.use===cf.use)&&hit(g));
 if(!list.some(g=>g.group===cg))cg=list[0]?.group||'';
 const g=cGroup(),edit=cEdit(),inMaster=q?cReserved().filter(r=>commonCode.reserved.some(x=>x.no===r.no&&(x.names.some(n=>norm(n).includes(q))||x.codes.some(c=>norm(c).includes(q))))):[];
 const note=offline?'내 PC판에서는 처음 값을 볼 수만 있습니다. 고치기·입력은 웹판이나 로컬 서버에서 로그인한 뒤 합니다.':"칸을 바로 고치고 그 줄의 '저장'을 누르면 DB에 반영됩니다. 값은 지우지 않고 '사용'을 꺼서 새 입력에서만 뺍니다. 누가 언제 무엇을 바꿨는지는 변경 이력에 남습니다.";
 const side=CCAT.map(cat=>{const gs=list.filter(x=>x.category===cat);return gs.length?`<h3>${cat} ${num(gs.length)}</h3>`+gs.map(x=>btn('cpick',`<span>${esc(x.name)}<small>${esc(x.group)}</small></span>`+(cCodes(x.group).some(c=>dd[c.id])||dd['new:'+x.group]?tag('저장 전','s1'):x.use==='N'?tag('사용 안 함'):'')+num(cCodes(x.group).length),'','node '+(x.group===cg?'active':''),{g:x.group})).join(''):''}).join('');
 const cell=(key,x,k,label,max)=>`<input data-dc="${esc(key)}" data-f="${k}" aria-label="${label}"${label.startsWith('새 ')?` placeholder="${label}"`:''} value="${esc(x[k])}" ${k==='sort'?'type="number" min="0" max="99999"':`maxlength="${max}" autocomplete="off"`}>`;
 const row=(key,old)=>{const x=dd[key]||old,isNew=!old.id,dirty=!!dd[key];
  if(!edit)return `<tr class="${x.use==='N'?'off':''}"><td>${code(x.code)}</td><td><b>${esc(x.name)}</b></td><td>${esc(x.desc)}</td><td>${x.sort}</td><td>${x.use==='N'?tag('사용 안 함'):'사용'}</td>${cWho(old)}<td></td></tr>`;
  return `<tr class="${dirty?'dirty':''}${x.use==='N'?' off':''}${isNew?' cnew':''}"><td class="ccode">${cell(key,x,'code',isNew?'새 코드':'코드',40)}</td><td>${cell(key,x,'name',isNew?'새 값 이름':'값 이름',100)}</td><td>${cell(key,x,'desc','설명',500)}</td><td class="csort">${cell(key,x,'sort','순서')}</td><td><label class="cuse"><input type="checkbox" data-dc="${esc(key)}" data-f="use" ${x.use==='Y'?'checked':''}>사용</label></td>${cWho(old)}<td class="cact"><button type="button" class="mini primary" data-action="csave" data-k="${esc(key)}"${dirty?'':' disabled'}>${isNew?'추가':'저장'}</button><button type="button" class="mini quiet" data-action="cundo" data-k="${esc(key)}"${dirty?'':' disabled'}>되돌리기</button></td></tr>`};
 const cs=g?cCodes(g.group):[],over=cOverlap(cs);
 const main=!g?empty('조건에 맞는 그룹이 없습니다.',btn('cclear','검색 조건 초기화')):`<div class="sides"><div><h2>${esc(g.name)}</h2><p class="minor">${code(g.group)} · ${esc(g.category)}${g.owner?' · 관리 기능 '+esc(g.owner)+(S[g.owner]?' '+esc(S[g.owner].name):''):''}${g.ref?' · 원본 '+esc(g.ref):''}${g.use==='N'?' · 사용 안 함':''}</p></div>${edit?btn('cgroup','그룹 정보 고치기','edit','mini',{g:g.group}):''}</div>${g.desc?`<p>${esc(g.desc)}</p>`:''}${over.length?`<p class="warnbox">값이 마스터코드와 많이 겹칩니다: ${over.map(cMaster).join(' ')} 같은 뜻이면 마스터코드를 쓰세요.</p>`:''}<div class="mtablewrap"><table class="dtable ctable"><thead><tr><th>코드 (저장되는 값)</th><th>값 이름 (화면 표시)</th><th>설명</th><th>순서</th><th>사용</th><th>입력</th><th>최근 수정</th><th></th></tr></thead><tbody>${cs.map(c=>row(String(c.id),c)).join('')}${edit?row('new:'+g.group,cNew(g.group)):''}</tbody></table></div>${offline?'':`<div class="row note">${btn('clog',clog&&clog.group===g.group?'변경 이력 접기':'변경 이력 보기','history','mini')}</div>${clog&&clog.group===g.group?cLog(clog.rows):''}`}`;
 return `<div class="sheet"><p class="hint">${note} '마스터코드 설정'의 전사 마스터(M·C)는 여기서 관리하지 않으며, 같은 이름의 그룹은 만들 수 없습니다.</p>${inMaster.length?`<p class="warnbox">마스터코드에서 관리하는 항목: ${inMaster.map(cMaster).join(' ')}</p>`:''}<div class="dictgrid note"><aside>${side}</aside><section>${main}</section></div><details class="note"><summary>여기서 만들지 않는 항목 ${cReserved().length}개 (마스터코드·계산 설정)</summary><div class="row note">${cReserved().map(cMaster).join('')}</div></details></div>`
}
const cLabel={code:'코드',name:'이름',desc:'설명',sort:'순서',use:'사용',category:'종류',owner:'관리 기능'};
function cLog(rows){
 if(!rows)return '<p class="minor">불러오는 중입니다.</p>';
 if(!rows.length)return '<p class="minor">아직 바꾼 내용이 없습니다.</p>';
 return `<table class="dtable"><thead><tr><th>언제</th><th>누가 (아이디)</th><th>한 일</th><th>바뀐 내용</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(time(r.created))}</td><td>${esc(r.byName)}${r.byId&&r.byId!=='system'?`<br><small class="minor">${esc(r.byId)}</small>`:''}</td><td>${esc(r.action)}</td><td><b>${esc(r.codeId?r.after.code+' '+r.after.name:r.after.name)}</b>${r.before?Object.keys(cLabel).filter(k=>k in r.after&&r.before[k]!==r.after[k]).map(k=>`<br>${cLabel[k]}: ${esc(r.before[k]===''?'(빈칸)':r.before[k])} → ${esc(r.after[k]===''?'(빈칸)':r.after[k])}`).join(''):''}</td></tr>`).join('')}</tbody></table>`
}
function cForm(g){
 const x=g||{group:'',name:'',category:'종류·구분',owner:'',desc:'',sort:Math.max(0,...dict.groups.map(v=>v.sort))+10,use:'Y'};
 modal(g?'그룹 정보 고치기':'공통코드 그룹 추가',`${g?'':'<p class="hint">전사 마스터(M·C)에 있는 항목은 여기서 만들 수 없습니다. 같은 이름이면 저장할 때 알려 줍니다.</p>'}<form id="cform" class="form note">${g?'<div class="full">'+code(g.group)+' <small class="minor">그룹 코드는 프로그램이 찾는 이름이라 바꾸지 않습니다.</small></div>':fld('group','그룹 코드 (영문 대문자, 예: GENDER)')}${fld('name','그룹 이름',x.name)}${fld('category','종류',x.category,CCAT)}${fld('owner','관리 기능 (분류 코드, 예: HR-02-01)',x.owner)}${fld('sort','순서',x.sort,null,'','number')}${fld('use','사용',x.use,[['Y','사용'],['N','사용 안 함']])}<label class="full">설명<textarea name="desc" maxlength="500">${esc(x.desc)}</textarea></label></form>`,ok('cgsave','저장',{g:g?g.group:'',ver:g?g.ver:''}))
}
async function cSave(key){
 const x=dd[key];if(!x)return;
 const isNew=key.startsWith('new:'),group=isNew?key.slice(4):dict.codes.find(c=>String(c.id)===key).group;
 busy=true;
 try{dict=await api('dict',{op:'code',isNew,group,id:isNew?0:+key,ver:x.ver,code:x.code,name:x.name,desc:x.desc,sort:x.sort,use:x.use});delete dd[key]}finally{busy=false}
 close();clog=null;paint();notify(isNew?'값을 추가했습니다.':'저장했습니다.');
 if(isNew)$(`[data-dc="${key}"][data-f="code"]`)?.focus()
}
/* ---------- 회원관리: 관리자만(웹판·로컬 서버). 일반 회원(편집자·조회자) 계정 등록과 사용 중지·재개. 관리자 계정은 여기서 만들지 않음 */
let musers=null;
function loadUsers(){musers=[];api('members').then(r=>{musers=r.users;if(view==='members')paint()}).catch(e=>notify(e.message))}
function memberView(){
 const u=musers||[];
 const list=`<table class="dtable"><thead><tr><th>이름</th><th>아이디</th><th>권한</th><th>상태</th><th></th></tr></thead><tbody>${u.map(x=>`<tr><td><b>${esc(x.name)}</b>${x.id===me.id?' <small class="minor">(나)</small>':''}</td><td>${esc(x.id)}</td><td>${tag(roleName[x.role]||x.role,x.role==='admin'?'s1':x.role==='editor'?'s0':'')}</td><td>${x.disabled?tag('사용 중지','s2'):'사용 중'}</td><td>${x.role!=='admin'?btn('maccess',x.disabled?'사용 재개':'사용 중지','','mini',{id:x.id,off:x.disabled?'0':'1'}):''}</td></tr>`).join('')}</tbody></table>`;
 const form=`<form id="mmember" class="form note">${fld('id','아이디 (영문·숫자 2~70자)')+fld('name','이름')+fld('password','초기 비밀번호 (7자 이상)','',null,'','password')+fld('role','권한','viewer',[['viewer','조회자 — 보기·의견 입력'],['editor','편집자 — 분류·마스터코드 입력']])}</form><div class="row btm">${btn('muser','회원 등록','add','primary')}</div>`;
 return `<div class="sheet"><p class="hint">관리자만 보는 메뉴입니다. 일반 회원(편집자·조회자) 계정을 등록하고 사용을 멈추거나 다시 열 수 있습니다. 등록한 사람에게 아이디와 초기 비밀번호를 따로 알려 주고, 처음 로그인한 뒤 '내 비밀번호 변경'으로 바꾸게 하세요. 사용 중지하면 그 계정의 로그인이 바로 풀립니다.</p><h3 class="note">회원 등록</h3>${form}<h3 class="note">계정 ${u.length}개</h3>${list}</div>`
}
/* ---------- 모듈개발: module-dev/<id>.json(빌드 때 넣음)을 한 화면에. 마스터코드 연계는 masterCodes와 맞대어 보이고,
   개발자·AI 코딩 도구용 자료(명세 md · JSON · 테이블 초안 sql)를 같은 데이터에서 만들어 내려받게 함 */
let mod={id:''};
const curMod=()=>modules.find(x=>x.id===mod.id)||modules[0];
const mgName=g=>String(g||'').replace(/^\(새\)\s*/,'');
const mcRow=g=>masterCodes.find(r=>r['묶음']===mgName(g));
const mstat={'있음 — 그대로 씀':'s0','값 맞춤 필요':'s1','새로 채움':'s1','새 묶음 제안':'s2'};
const MSECS=[['m-over','개요'],['m-flow','프로세스'],['m-data','필수 데이터'],['m-master','마스터코드 연계'],['m-code','코드·계산'],['m-close','마감·검증'],['m-perm','권한·보안'],['m-io','입력·산출'],['m-open','미결정·단계'],['m-tax','분류 연결'],['m-ai','AI 개발 자료']];
function modFilters(){
 if(!modules.length)return '';
 const m=curMod();
 return `<div class="mtabs" role="tablist">${modules.map(x=>`<button type="button" role="tab" aria-selected="${x.id===m.id}" data-action="modpick" data-id="${esc(x.id)}">${esc(x.name)}</button>`).join('')}</div><div class="secnav" role="navigation" aria-label="모듈 내용">${MSECS.map(([id,t])=>`<button type="button" data-action="modjump" data-sec="${id}">${t}</button>`).join('')}</div>`
}
const mtbl=(cols,rows)=>`<div class="mtablewrap"><table class="mtable"><thead><tr>${cols.map(c=>'<th>'+esc(c)+'</th>').join('')}</tr></thead><tbody>${rows.map(r=>'<tr>'+r.map(c=>'<td>'+(c&&c.html!==undefined?c.html:esc(c??''))+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`;
const raw=h=>({html:h});
const msec=(id,t,body,sub='')=>`<section class="msec" id="${id}"><div class="sides"><h2>${t}</h2>${sub}</div>${body}</section>`;
function mgChip(g){if(!g)return '';const has=mcRow(g);return `<button type="button" class="mchip${has?'':' new'}" data-action="mgoto" data-group="${esc(mgName(g))}" title="${has?'마스터코드에서 보기':'마스터코드에 아직 없는 묶음'}">${esc(g)}</button>`}
/* 프로세스 단계별 적용 마스터코드(flow[].master): 번호 붙은 칩 — 전사 마스터(원장·공통 코드) / 파트 코드 / 새 묶음을 모양으로 나눔 */
const mgKind=g=>{const r=mcRow(g);return !r?'새 묶음':isMaster(r)?'전사 마스터':r['마스터 구분']==='합침'?'합침':'파트 코드'};
function fChip(g,use=''){const r=mcRow(g),k=mgKind(g),no=r&&r['마스터 번호'];return `<button type="button" class="mchip${k==='새 묶음'?' new':k==='전사 마스터'?' core':' part'}" data-action="mgoto" data-group="${esc(mgName(g))}" title="${esc((use?use+' · ':'')+k+(r?' — 마스터코드에서 보기':' — 마스터코드에 아직 없음'))}">${no?'<b>'+esc(no)+'</b> ':''}${esc(mgName(g))}</button>`}
function flowMatrix(m){
 const all=[...new Set(m.flow.flatMap(f=>(f.master||[]).map(x=>x.group)))];
 const ord=g=>{const r=mcRow(g);return r?mOrder(r)+(isMaster(r)?0:1000):5000};
 all.sort((a,b)=>ord(a)-ord(b)||a.localeCompare(b,'ko'));
 const rows=all.map(g=>[raw(fChip(g)),mgKind(g),...m.flow.map(f=>{const x=(f.master||[]).find(y=>y.group===g);return x?raw(`<span class="fdot" title="${esc(x.use)}">●</span>`):''}),String(m.flow.filter(f=>(f.master||[]).some(y=>y.group===g)).length)]);
 return `<h3 class="note">마스터코드 × 단계 대조</h3><p class="minor">● 위에 마우스를 올리면 그 단계에서 쓰는 곳이 보입니다. 단계: ${m.flow.map((f,i)=>(i+1)+' '+esc(f.step)).join(' · ')}</p>${mtbl(['마스터코드','구분',...m.flow.map((f,i)=>String(i+1)),'단계 수'],rows)}`
}
function modView(){
 if(!modules.length)return `<div class="sheet">${empty('등록된 모듈이 없습니다. module-dev/에 모듈 파일(JSON)을 더하고 다시 빌드하세요.')}</div>`;
 const m=curMod(),fields=m.data.reduce((n,t)=>n+t.fields.length,0),cnt=s=>m.master.filter(x=>x.status===s).length;
 const tiles=[['테이블',m.data.length],['필드',fields],['마스터코드 연계',m.master.length],['새 묶음 제안',cnt('새 묶음 제안')],['값 맞춤 필요',cnt('값 맞춤 필요')+cnt('새로 채움')],['검증 규칙',m.checks.length],['미결정',m.open.length]];
 const over=`<p class="lead">${esc(m.summary)}</p><div class="tiles">${tiles.map(([k,v])=>`<div><b>${v}</b><span>${k}</span></div>`).join('')}</div><dl class="details"><dt>목표</dt><dd>${esc(m.goal)}</dd><dt>완료 기준</dt><dd>${esc(m.done)}</dd><dt>대상 사업장</dt><dd>${esc(m.site)}</dd></dl><div class="two">${mtbl(['포함'],m.scope.in.map(x=>[x]))}${mtbl(['제외'],m.scope.out.map(x=>[x]))}</div>${mtbl(['역할','하는 일','볼 수 없는 것'],m.roles.map(r=>[r.role,r.does,r.cannot]))}`;
 const flow=`<ol class="flow">${m.flow.map((f,i)=>`<li><span class="qno">${i+1}</span><b>${esc(f.step)}</b><span class="tag">${esc(f.who)}</span><p>${esc(f.what)}</p><p class="minor"><span class="code">${esc(f.data)}</span></p><p class="minor">→ ${esc(f.out)}</p>${(f.master||[]).length?`<div class="fmaster"><small>적용 마스터코드 ${f.master.length}</small><ul>${f.master.map(x=>`<li>${fChip(x.group,x.use)}<span>${esc(x.use)}</span></li>`).join('')}</ul></div>`:''}</li>`).join('')}</ol><p class="minor flegend"><span class="mchip core">전사 마스터</span> <span class="mchip part">파트 코드</span> <span class="mchip new">새 묶음 제안</span> — 칩을 누르면 마스터코드 설정에서 그 묶음을 엽니다.</p>${m.flow.some(f=>(f.master||[]).length)?flowMatrix(m):''}`;
 const groups=[...new Set(m.data.map(t=>t.group))];
 const data=groups.map(g=>`<h3 class="note">${esc(g)}</h3>`+m.data.filter(t=>t.group===g).map(t=>`<details class="mtab" open><summary><span class="code">${esc(t.id)}</span> <b>${esc(t.name)}</b> <span class="minor">· 입력: ${esc(t.who)} · 필드 ${t.fields.length}</span></summary><p class="minor">${esc(t.desc)}</p>${mtbl(['필드','형식','필수','설명','마스터코드'],t.fields.map(f=>[raw('<span class="code">'+esc(f.name)+'</span>'),f.type,f.need,f.desc,raw(mgChip(f.master))]))}</details>`).join('')).join('');
 const mrows=m.master.map((x,i)=>{const r=mcRow(x.group),isNew=!r;
  return [raw(`<b>${esc(x.label)}</b><br><span class="code">${esc(x.field)}</span>`),raw(mgChip(x.group)+'<br>'+tag(x.status,mstat[x.status]||'')),x.values,raw(r?esc(r['값'])+'<br><span class="minor">'+esc([r['마스터 번호'],r['마스터 구분'],r['옮긴 곳']&&'→ '+r['옮긴 곳']].filter(Boolean).concat('').join(' · '))+esc(r['현재 상태'])+' · '+esc(r['확정 여부'])+'</span>':'<span class="minor">없음</span>'),x.use,x.action,
   raw(isNew&&x.status==='새 묶음 제안'?(writer()&&!offline?btn('mnew','마스터코드에 입력','add','mini',{i}):'<span class="minor">웹판에서 입력</span>'):btn('mgoto','보기','search','mini',{group:mgName(x.group)}))]});
 const master=`<div class="warnbox"><b>마스터코드 사용 원칙</b><ul>${m.master_rules.map(x=>'<li>'+esc(x)+'</li>').join('')}</ul></div>${mtbl(['모듈 항목','마스터코드 묶음 · 상태','모듈이 쓰는 값','마스터코드 지금 값','쓰는 곳','할 일',''],mrows)}`;
 const code=m.codes.map(c=>`<h3 class="note">${esc(c.name)}</h3>`+mtbl(c.cols,c.rows)).join('')+`<h3 class="note">계산 규칙</h3><div class="warnbox">${esc(m.calc_note)}</div>`+m.calc.map(a=>`<h4>${esc(a.area)}</h4>`+mtbl(['항목','규칙'],a.items)).join('');
 const close=mtbl(['상태','뜻'],m.close.states)+mtbl(['일정(권장)','할 일'],m.close.schedule)+`<h3 class="note">검증 규칙</h3>`+mtbl(['ID','점검','조건','등급','시점'],m.checks.map(r=>[r[0],r[1],r[2],raw(tag(r[3],r[3]==='ERROR'?'s1':'')),r[4]]));
 const perm=mtbl(['기능',...m.perms.roles],m.perms.rows)+`<ul class="plain">${m.security.map(x=>'<li>'+esc(x)+'</li>').join('')}</ul>`;
 const io=`<h3 class="note">현장에서 받는 자료</h3>`+mtbl(['자료','내용'],m.inputs)+`<h3 class="note">산출물</h3>`+mtbl(['산출물','내용'],m.outputs)+`<h3 class="note">먼저 정비할 것</h3>`+mtbl(['문제','조치'],m.fixes);
 const qs=m.ask?masterAsk.filter(r=>r['종류']===m.ask):[],got=k=>manswers.filter(a=>a.key===k).length;
 const open=mtbl(['번호','항목','설계 기본값','정할 사람','관련 확인 질문'],m.open.map(o=>[o.id,o.item,o.default,o.who,raw(o.link?`<button type="button" class="mchip" data-action="qgoto" data-key="${esc(o.link)}">${esc(o.link)}${got(o.link)?' · 응답 '+got(o.link):''}</button>`:'')]))+(qs.length?`<p class="minor">'마스터코드 설정 › ${esc(m.ask)}' 탭에 관련 질문 ${qs.length}개가 있습니다 (응답 받은 질문 ${qs.filter(r=>got(r['키'])).length}개). ${btn('qgoto','질문 보기','comment','mini',{key:''})}</p>`:'')+`<h3 class="note">개발 단계</h3>`+mtbl(['단계','내용'],m.phases)+`<h3 class="note">인수 시험</h3><p>${esc(m.test.summary)}</p><ul class="plain">${m.test.items.map(x=>'<li>'+esc(x)+'</li>').join('')}</ul>`;
 const tax=mtbl(['분류 코드','세분류','이 모듈에서'],m.taxonomy.map(t=>[raw(`<button type="button" class="mchip" data-action="choose" data-code="${esc(t.code)}">${esc(t.code)}</button>`),S[t.code]?S[t.code].name:'',t.why]))+`<h3 class="note">근거 자료</h3>`+mtbl(['자료','내용'],m.sources.map(s=>[s.name,s.note]));
 const ai=`<p>개발자가 AI 코딩 도구(Claude Code 등)에 바로 넣을 수 있게, 이 화면과 같은 데이터로 만든 자료입니다. <b>명세(.md)</b> 하나에 지시·규칙·데이터·마스터코드 지금 값·검증·인수 시험·테이블 초안이 모두 들어 있어, 그대로 붙여 넣거나 저장소에 두고 읽게 하면 됩니다.</p><div class="row dl">${btn('modmd','AI 개발 명세 (.md)','data','primary',{id:m.id})}${btn('modjson','명세 데이터 (.json)','data','',{id:m.id})}${m.sql?btn('modsql','테이블 초안 (.sql)','data','',{id:m.id}):''}</div><p class="minor">첫 지시 예: "이 명세(${esc(m.name)}_AI개발명세.md)를 읽고 1단계부터 개발 계획을 세워 줘. 미결정 값은 설정값으로 두고, 마스터코드 묶음은 master_code 표에서 읽어."</p>`;
 return `<div class="sheet mod"><div class="sides"><div><h2 class="mtitle">${esc(m.title)}</h2><p class="minor">${tag(m.status,'s1')} 고친 날 ${esc(m.updated)} · module-dev/${esc(m.id)}.json</p></div></div>${msec('m-over','개요',over)}${msec('m-flow','프로세스',flow,`<span class="minor">${m.flow.length}단계</span>`)}${msec('m-data','필수 데이터',data,`<span class="minor">테이블 ${m.data.length} · 필드 ${fields}</span>`)}${msec('m-master','마스터코드 연계·사용',master,`<span class="minor">${m.master.length}건</span>`)}${msec('m-code','코드·계산 규칙',code)}${msec('m-close','월 마감·검증',close)}${msec('m-perm','권한·보안·감사',perm)}${msec('m-io','입력 자료·산출물',io)}${msec('m-open','미결정·개발 단계·인수 시험',open)}${msec('m-tax','ERP 분류 연결·근거',tax)}${msec('m-ai','AI 개발 자료 받기',ai)}</div>`
}
// ---- AI용 자료: 화면과 같은 데이터로 만든 명세(md) · JSON
const mdc=v=>String(v??'').replace(/\|/g,'\\|').replace(/\r?\n/g,' ');
const mdt=(cols,rows)=>'| '+cols.map(mdc).join(' | ')+' |\n|'+cols.map(()=>'---').join('|')+'|\n'+rows.map(r=>'| '+r.map(c=>mdc(c&&c.html!==undefined?c.html.replace(/<[^>]+>/g,''):c)).join(' | ')+' |').join('\n')+'\n';
function modBundle(m){
 const {sql,...spec}=m,linked=[...new Set(m.master.map(x=>mgName(x.group)).concat(m.data.flatMap(t=>t.fields.map(f=>mgName(f.master))).filter(Boolean)))];
 return {format:'fnj-erp-module/1',generated:new Date().toISOString(),source:'FNJ ERP Map › 모듈개발',module:spec,
  masterCodes:linked.map(g=>{const r=mcRow(g);return r?{group:g,master_no:r['마스터 번호']||'',master_kind:r['마스터 구분']||'',moved_to:r['옮긴 곳']||'',owner:r['주인']||'',values:splitVals(r['값']),state:r['현재 상태'],confirmed:r['확정 여부'],codes:r['분류 코드'],decisions:r['관련 결정']}:{group:g,values:[],state:'없음(새 묶음 제안)'}}),
  taxonomy:m.taxonomy.map(t=>({code:t.code,name:S[t.code]?.name||'',description:S[t.code]?.desc||'',why:t.why})),
  questions:(m.ask?masterAsk.filter(r=>r['종류']===m.ask):[]).map(r=>({key:r['키'],question:r['질문'],proposal:r['지금 안'],choices:splitVals(r['선택지']),answers:manswers.filter(a=>a.key===r['키']).map(a=>({choice:a.choice,answer:a.answer,date:String(a.created).slice(0,10)}))})),
  sql:sql||''}
}
function modMarkdown(m){
 const b=modBundle(m),L=[];
 L.push(`# ${m.title} — AI 개발 명세`,'',`> FNJ ERP Map › 모듈개발 › ${m.name} · 상태: ${m.status} · 고친 날: ${m.updated} · 내려받은 때: ${b.generated.slice(0,10)}`,`> AI 코딩 도구(Claude Code 등)에 그대로 넣어 개발을 시작하도록 만든 문서입니다. 원본: 저장소 module-dev/${m.id}.json`,'');
 L.push('## 0. AI에게 주는 작업 지시','',`너는 FNJ 통합 ERP의 '${m.name}'을 만드는 개발자다. 아래 명세를 기준으로 설계·구현·테스트한다.`,'','**반드시 지킬 것**');
 [...m.master_rules,'미결정(11장)과 근태 규정 결정 14가지가 정해지기 전의 값·비율은 확정값이 아니다. 코드에 상수로 박지 말고 설정값(pay_rule·규칙표·사업장 설정)으로 두고 기본값만 넣는다.',...m.security,'테스트·예시 데이터에 실제 이름·주민번호·계좌를 쓰지 않는다(직원 A·B처럼 가린다).','명세에 없는 규칙이 필요하면 지어내지 말고 질문 목록으로 정리해 사람에게 묻는다.','모든 표에 site_id를 두어 다른 사업장으로 넓힐 수 있게 한다.'].forEach(x=>L.push('- '+x));
 L.push('','**작업 순서**','',...m.phases.map(([a,c],i)=>`${i+1}. ${a}: ${c}`),'','**완료 기준**: '+m.done,'');
 L.push('## 1. 개요','',m.summary,'','- 목표: '+m.goal,'- 대상 사업장: '+m.site,'',mdt(['포함'],m.scope.in.map(x=>[x])),mdt(['제외'],m.scope.out.map(x=>[x])),mdt(['역할','하는 일','볼 수 없는 것'],m.roles.map(r=>[r.role,r.does,r.cannot])));
 L.push('## 2. 프로세스','',mdt(['단계','누가','무엇을','데이터','결과','적용 마스터코드'],m.flow.map((f,i)=>[`${i+1}. ${f.step}`,f.who,f.what,f.data,f.out,(f.master||[]).map(x=>{const r=mcRow(x.group);return (r&&r['마스터 번호']?r['마스터 번호']+' ':'')+mgName(x.group)}).join(' · ')])));
 if(m.flow.some(f=>(f.master||[]).length)){L.push('','### 단계별 적용 마스터코드','','각 단계에서 아래 묶음의 값만 쓰고, 다른 값은 입력·검증에서 막는다.','');m.flow.forEach((f,i)=>{if(!(f.master||[]).length)return;L.push(`**${i+1}. ${f.step}**`,'',mdt(['마스터코드','구분','쓰는 곳'],f.master.map(x=>{const r=mcRow(x.group);return [(r&&r['마스터 번호']?r['마스터 번호']+' ':'')+mgName(x.group),mgKind(x.group),x.use]})),'')})}
 L.push('## 3. 필수 데이터','');m.data.forEach(t=>L.push(`### ${t.id} — ${t.name} (${t.group}, 입력: ${t.who})`,'',t.desc,'',mdt(['필드','형식','필수','설명','마스터코드 묶음'],t.fields.map(f=>[f.name,f.type,f.need,f.desc,f.master||'']))));
 L.push('## 4. 마스터코드 연계·사용','','코드 칸은 아래 마스터코드 묶음에서 값을 읽는다. "지금 값"은 내려받은 때의 ERP Map 마스터코드다.','',mdt(['모듈 항목','필드','마스터코드 묶음','상태','모듈이 쓰는 값','마스터코드 지금 값','쓰는 곳','할 일'],m.master.map(x=>{const r=mcRow(x.group);return [x.label,x.field,x.group,x.status,x.values,r?r['값']+' ('+[r['마스터 번호'],r['마스터 구분'],r['현재 상태'],r['확정 여부']].filter(Boolean).join(', ')+')':'없음',x.use,x.action]})));
 L.push('## 5. 코드 정의','');m.codes.forEach(c=>L.push('### '+c.name,'',mdt(c.cols,c.rows)));
 L.push('## 6. 계산 규칙','','> '+m.calc_note,'');m.calc.forEach(a=>L.push('### '+a.area,'',mdt(['항목','규칙'],a.items)));
 L.push('## 7. 월 마감','',mdt(['상태','뜻'],m.close.states),mdt(['일정(권장)','할 일'],m.close.schedule));
 L.push('## 8. 검증 규칙','','저장할 때(즉시)와 현장 확정할 때(일괄) 돈다. ERROR가 남으면 다음 마감 단계로 못 넘어간다. WARN은 해제 사유를 남기면 진행.','',mdt(['ID','점검','조건','등급','시점'],m.checks));
 L.push('## 9. 권한·보안·감사','',mdt(['기능',...m.perms.roles],m.perms.rows),...m.security.map(x=>'- '+x),'');
 L.push('## 10. 입력 자료·산출물','',mdt(['현장에서 받는 자료','내용'],m.inputs),mdt(['산출물','내용'],m.outputs),mdt(['먼저 정비할 것','조치'],m.fixes));
 L.push('## 11. 미결정 — 설정값으로 둘 것','',mdt(['번호','항목','설계 기본값','정할 사람','관련 확인 질문'],m.open.map(o=>[o.id,o.item,o.default,o.who,o.link])));
 if(b.questions.length){L.push(`### 관련 확인 질문 (ERP Map '마스터코드 설정 › ${m.ask}', ${b.questions.length}개)`,'');b.questions.forEach(q=>{L.push(`- [${q.key}] ${q.question}`+(q.proposal?` — 지금 안: ${q.proposal}`:''));q.answers.forEach(a=>L.push(`  - 응답 ${a.date} [${a.choice||'-'}] ${a.answer}`))});L.push('')}
 L.push('## 12. 인수 시험','',m.test.summary,'',...m.test.items.map(x=>'- '+x),'');
 L.push('## 13. ERP 분류 연결','',mdt(['분류 코드','세분류','설명','이 모듈에서'],b.taxonomy.map(t=>[t.code,t.name,t.description,t.why])));
 if(m.sql)L.push('## 14. 테이블 초안','','```sql',m.sql.trim(),'```','');
 L.push('## 15. 근거 자료','',...m.sources.map(s=>`- ${s.name} — ${s.note}`),'');
 return L.join('\n')
}
function masterForm(group='',preset=null){
 modal('마스터코드 입력',`<p class="hint">입력한 내용은 '검토 대기'로 저장되고, 분류표 담당이 저장소에서 반영 여부를 정합니다.</p><form id="mform" class="form note">${fld('kind','종류',group?'값 추가':'새 묶음',['값 추가','고침','새 묶음'])}${fld('group','묶음 (있는 이름을 고르거나 새 이름)',group)}<label class="full">값 <small>값 추가는 더할 값만, 고침·새 묶음은 전체 값을 ' · '로 나눠 적습니다.</small><textarea name="value" maxlength="1000"></textarea></label>${fld('area','주로 쓰는 영역')}${fld('codes','분류 코드 (예: HR-02-02)')}<label class="full">이유·근거<textarea name="reason" maxlength="1000"></textarea></label></form><datalist id="mgroups">${[...rvMasters().map(rvKey),...masterCodes.map(r=>r['묶음'])].map(n=>'<option value="'+esc(n)+'">').join('')}</datalist>`,ok('msubmit','저장'));
 $('#mform [name=group]').setAttribute('list','mgroups');$('#mform [name=group]').maxLength=60;$('#mform [name=area]').maxLength=60;$('#mform [name=codes]').maxLength=80;
 if(preset)for(const [k,v] of Object.entries(preset)){const f=$('#mform [name='+k+']');if(f)f.value=v}
}
const actionName={edit:'수정',add:'추가',proposal:'변경 제안',review:'검토 의견',approve:'승인',reject:'반려',restore:'이전 값 복원',batch:'일괄 반영'};
function diff(e){
 const display=(r,k)=>k==='usage'&&r?biz.map((b,i)=>b+' '+['해당 없음','함께 사용','핵심'][r.usage[i]]).join(' · '):r?.[k];
 return e.after?changes(e.before,e.after).filter(k=>k!=='code').map(k=>`<div class="diff"><span>${fields[k]}</span><span>${esc(display(e.before,k)||'–')}</span><b>${esc(display(e.after,k)||'–')}</b></div>`).join(''):''
}
function entry(e){
 const pending=db.pending.includes(e.id);
 const title=e.items?e.items.length+'개 분류':e.after?.name||e.title;
 return `<div class="entry"><div class="sides"><div class="row">${tag(pending?'승인 대기':actionName[e.type],pending?'s1':'')}${e.code?code(e.code):''}<b>${esc(title)}</b></div><span class="minor">${esc(e.by)} · ${time(e.time)} · #${e.id}</span></div>${e.text?'<p>'+esc(e.text)+'</p>':''}${e.items?'<details><summary>변경 내역 보기</summary>'+e.items.map(t=>code(t.code)+diff(t)).join('')+'</details>':diff(e)}
 ${pending&&admin()?'<div class="row btm">'+btn('approve','승인','','primary mini',{id:e.id})+btn('reject','반려','','mini danger',{id:e.id})+'</div>':''}
 ${admin()&&e.before&&e.type!=='proposal'?btn('restore','이전 값 복원','history','link',{id:e.id}):''}</div>`
}
function logView(){
 const list=db.log.filter(e=>(!activeProposal||db.pending.includes(e.id))&&(!filter.q||norm(JSON.stringify(e)).includes(norm(filter.q))));
 return '<div class="history">'+(list.slice(0,historyLimit).map(entry).join('')||empty(activeProposal?'승인 대기 중인 제안이 없습니다.':'표시할 변경 이력이 없습니다.'))+(list.length>historyLimit?btn('logmore','이전 기록 더 보기'):'')+'</div>'
}
const fld=(k,label,v='',opts=null,cl='',type='text')=>`<label class="${cl}">${esc(label)}${opts?'<select name="'+k+'">'+options(opts,v)+'</select>':type==='area'?'<textarea name="'+k+'" maxlength="'+(k==='note'?2000:1500)+'">'+esc(v)+'</textarea>':`<input name="${k}" maxlength="${({code:18,name:90,assignee:80,source:500}[k]||140)}" type="${type}" value="${esc(v)}">`}</label>`;
function editForm(level,ex=null,draft={}){
 const i=levels.indexOf(level),parent=i===2?bid:aid,source=i===2?db.middle:db.large;
 const r=ex||{name:'',desc:'',zone:B[aid]?.zone||zones[0],parent:parent||source[0]?.code,code:i?nextCode(parent||source[0]?.code,i===2?S:M):'',group:'',way:'',state:'신규',phase:phases[1],dev:devs[0],usage:'000',note:'',assignee:'',...draft};
 dialogRecord={level,ex};
 const form=(k,opts,wide,t)=>fld(k,fields[k],r[k],opts,wide?'full':'',t);
 const formBody=(!ex?fld('level','구분',level,levels.map((k,j)=>[k,names[j]])):'')+(ex?'<div class="full">'+code(r.code)+'</div>':form('code'))+
 (i?fld('parent','상위 '+names[i-1],r.parent,source.map(v=>[v.code,v.code+' · '+v.name]),'full'):form('zone',zones,true))+
 fld('name',names[i]+'명',r.name,null,'full')+form('desc',null,true,'area')+
 (i===2?form('state',states)+form('phase',phases)+form('dev',devs)+form('assignee')+form('way',[['','미지정'],...ways.slice(1)])+form('group')+
 '<div class="full three">'+biz.map((b,n)=>fld('u'+n,b,r.usage[n],[['0','해당 없음'],['1','함께 사용'],['2','핵심']])).join('')+'</div>'+form('source',null,true)+form('note',null,true,'area'):'');
 modal((ex?names[i]+' 편집':'분류 추가'),`<form class="form" id="edit">${!admin()?'<p class="hint full">개발 상태, 담당자, 비고는 바로 반영합니다. 분류 구조와 설명 등은 관리자 승인 후 반영합니다.</p>':''}${formBody}</form>`,ok('submitEdit','저장'));
}
function submitEdit(){
 const {level,ex}=dialogRecord,form=Object.fromEntries(new FormData($('#edit')));
 form.code=ex?.code||form.code.trim().toUpperCase();form.usage=[form.u0,form.u1,form.u2].join('');
 const row=Object.fromEntries(Model.levelKeys[levels.indexOf(level)].map(k=>[k,(form[k]||'').trim()]));
 save({type:ex?'edit':'add',level,row},view==='board'?null:row.code)
}
function dataModal(){
 const line=(name,desc,a,t)=>`<section class="dataop"><div><b>${name}</b><p>${desc}</p></div>${btn(a,t)}</section>`;
 modal('데이터 관리',`<div class="hint">${offline?'내 PC 모드 · 이 브라우저에 저장합니다. 다른 기기와 동기화되지 않습니다.':'공동 작업 모드 · 서버 데이터베이스에 저장합니다.'} 현재 변경 번호 #${db.rev}</div>`+
 line('엑셀 내보내기','전체 분류와 담당자, 개발 상태를 엑셀로 저장합니다.','allxlsx','전체 엑셀')+
 line('백업','모든 분류와 검토 의견, 변경 이력을 JSON으로 보관합니다.','backup','백업 받기')+
 (admin()?line('일괄 업데이트','엑셀의 전체 분류표 또는 백업의 분류 데이터를 대조합니다. 기존 이력은 유지하고 파일에 없는 항목은 삭제하지 않습니다.','import','파일 선택')+'<input hidden id="upload" type="file" accept=".xlsx,.json">':''))
}
let batch=[];
async function previewFile(f){
 if(!f)return;
 if(f.size>8000000)throw Error('8MB 이하의 파일을 선택하세요.');
 const from=f.name.toLowerCase().endsWith('.json')?JSON.parse(await f.text()):await Sheets.read(await f.arrayBuffer(),db);
 Model.validate(from);
 batch=[];
 levels.forEach((k,i)=>from[k].forEach(row=>{const old=[B,M,S][i][row.code];if(changes(old,row).length)batch.push({level:k,row})}));
 if(!batch.length)throw Error('현재 분류와 일치합니다. 변경할 항목이 없습니다.');
 apply(db,{type:'batch',rows:batch,rev:db.rev},me);
 modal('가져올 변경 '+batch.length+'건',`<p class="hint">분류 데이터만 반영합니다. 기존 의견과 이력은 유지됩니다.</p>`+batch.map(x=>'<div class="note">'+code(x.row.code)+' '+esc(x.row.name)+diff({before:[B,M,S][levels.indexOf(x.level)][x.row.code],after:x.row})+'</div>').join(''),ok('batch','일괄 반영'))
}
function download(name,data,type){
 const a=document.createElement('a'),u=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.href=u;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000)
}
async function account(){
 if(offline){modal('내 PC 저장 설정',`<div class="form"><div class="hint full">개인용 파일은 현재 브라우저에 변경을 보관합니다. 협업할 때는 서버 실행본을 사용하세요.</div>${fld('alias','변경 이력에 표시할 이름',me.name,null,'full')}</div>`,ok('alias','이름 저장'));return}
 let html=`<div class="sides"><b>${esc(me.name)} · ${roleName[me.role]}</b>${btn('logout','로그아웃')}</div>`;
 if(admin()&&runtime==='local'){
  const result=await api('members');
  html+='<div class="note">'+result.users.map(u=>`<div class="dataop"><div>${esc(u.name)} · ${roleName[u.role]} <small>${esc(u.id)}</small></div>${u.id!==me.id?btn('access',u.disabled?'사용 재개':'사용 중지','','mini',{id:u.id,off:u.disabled?'0':'1'}):''}</div>`).join('')+'</div>';
  html+=`<h3 class="note">사용자 등록</h3><form id="member" class="form note">${fld('id','아이디')+fld('name','이름')+fld('password','초기 비밀번호 (7자 이상)','',null,'','password')+fld('role','권한','editor',[['editor','편집자'],['viewer','조회자']])}</form>`;
 }
 if(runtime==='local')html+='<div class="row note">'+btn('password','내 비밀번호 변경','','mini')+'</div>';
 modal('사용자 관리',html,admin()&&runtime==='local'?ok('addUser','사용자 등록'):'')
}
function review(c){
 const r=S[c];
 modal('검토 의견',code(c)+'<h3>'+esc(r.name)+'</h3><div class="history note">'+(db.log.filter(e=>e.type==='review'&&e.code===c).map(entry).join('')||'<p class="minor">등록된 의견이 없습니다.</p>')+'</div>'+(writer()?'<label class="field note">의견 작성<textarea id="comment" maxlength="1000" placeholder="검토할 내용을 입력하세요."></textarea></label>':''),writer()?ok('addComment','등록',{code:c}):'')
}
async function click(d){
 const c=d.code,a=d.action;
 if(busy)return;
 switch(a){
 case 'view': view=d.view;filter={};activeProposal=false;boardMax={};draw();break;
 case 'choose': locate(c);view='tree';draw();break;
 case 'minput': if(offline||!writer())throw Error('입력은 웹판에서 편집자 이상이 합니다.');masterForm(d.group||'');break;
 case 'msubmit':{const r=await api('master',Object.fromEntries(new FormData($('#mform'))));minputs=r.inputs;close();paint();notify("저장했습니다. '검토 대기'로 올라갔습니다.");break}
 case 'mclear': mf={tab:mf.tab};draw();break;
 case 'modpick': mod.id=d.id;draw();window.scrollTo(0,0);break;
 case 'modjump': document.getElementById(d.sec)?.scrollIntoView({behavior:'smooth',block:'start'});break;
 case 'mgoto': view='master';mf={q:d.group,mk:'전체'};draw();window.scrollTo(0,0);break;
 case 'qgoto': view='master';mf={tab:curMod()?.ask==='근태'?'hr':'ask',q:d.key||''};draw();window.scrollTo(0,0);break;
 case 'mnew':{if(offline||!writer())throw Error('입력은 웹판에서 편집자 이상이 합니다.');const m=curMod(),x=m.master[+d.i];
  masterForm(mgName(x.group),{kind:'새 묶음',value:x.values,area:m.area||'',reason:`${m.name}: ${x.field} — ${x.use}`.slice(0,1000)});break}
 case 'modmd':{const m=modules.find(x=>x.id===d.id)||curMod();download(m.name+'_AI개발명세.md',modMarkdown(m),'text/markdown;charset=utf-8');notify('AI 개발 명세를 내려받았습니다.');break}
 case 'modjson':{const m=modules.find(x=>x.id===d.id)||curMod();download(m.name+'_명세.json',JSON.stringify(modBundle(m),null,2),'application/json');break}
 case 'modsql':{const m=modules.find(x=>x.id===d.id)||curMod();download(m.name+'_schema.sql',m.sql,'text/plain;charset=utf-8');break}
 case 'mtab': mf={tab:d.tab};draw();break;
 case 'reviewopen':{const u=URL.createObjectURL(new Blob([masterReview],{type:'text/html'}));window.open(u,'_blank','noopener');setTimeout(()=>URL.revokeObjectURL(u),60000);break}
 case 'mprint': window.print();break;
 case 'maddval':{
  if(offline||!writer())throw Error('값 추가는 웹판에서 편집자 이상이 합니다.');
  const rg=rvGroup(String(d.i)),r=rg?{'묶음':rvKey(rg),'값':rvVals(rg).map(v=>v.label).join(' · '),'주로 쓰는 영역':rg.owner,'분류 코드':rg.refs.join(' ').slice(0,80)}:masterCodes[+d.i],box=$('#mv-'+d.i),value=box.value.trim();
  if(!value)throw Error('더할 값을 적으세요. 예: 기간제');
  const have=new Set([...splitVals(r['값']),...(rg?rvVals(rg).map(v=>v.code):[])]);const dup=splitVals(value).filter(v=>have.has(v));
  if(dup.length)throw Error('이미 있는 값입니다: '+dup.join(', '));
  const res=await api('master',{kind:'값 추가',group:r['묶음'],value,area:r['주로 쓰는 영역'],codes:r['분류 코드'],reason:''});
  delete draft['mv-'+d.i];minputs=res.inputs;paint();notify(`「${r['묶음']}」에 '${value}'를 더했습니다. '검토 대기'로 올라갔습니다.`);break}
 case 'manswer':{
  if(offline)throw Error('응답은 웹판에서 로그인한 뒤 합니다.');
  const r=masterAsk[+d.i],choice=($(`[name="qc-${d.i}"]:checked`)||{}).value||'',answer=$('#qa-'+d.i).value.trim();
  if(!choice&&!answer)throw Error('고를 것을 선택하거나 응답을 적으세요.');
  const res=await api('masteranswer',{key:r['키'],choice,answer});delete draft['qc-'+d.i];delete draft['qa-'+d.i];manswers=res.answers;paint();notify('응답을 저장했습니다.');break}
 case 'clear': filter={};activeProposal=false;draw();break;
 case 'cell': view='tree';filter.biz=d.key;locate(c);draw();break;
 case 'reload':await reload();break;
 case 'cancel':close();break;
 case 'task':modal('개발 업무','<p class="path">'+esc(full(S[c]))+'</p>'+detail(S[c],true),btn('goto','분류에서 보기','tree','',{code:c}));break;
 case 'goto': close();view='tree';filter={};locate(c);draw();break;
 case 'new':editForm(bid?'small':aid?'middle':'large');break;
 case 'edit':editForm(S[c]?'small':M[c]?'middle':'large',S[c]||M[c]||B[c]);break;
 case 'submitEdit':submitEdit();break;
 case 'review':review(c);break;
 case 'addComment':await save({type:'review',code:c,text:$('#comment').value});break;
 case 'pending':activeProposal=!activeProposal;draw();break;
 case 'restore':case 'approve':case 'reject':{
   const e=db.log.find(v=>v.id===+d.id);
   modal(actionName[a]+' 확인',code(e.code)+diff(e),ok('decision',actionName[a],{id:d.id,kind:a}));break}
 case 'decision':await save({type:d.kind,id:+d.id});break;
 case 'more':boardMax[d.idx]=(boardMax[d.idx]||12)+30;paint();break;
 case 'logmore':historyLimit+=50;paint();break;
 case 'copy':{
  const v=offline?c+' · '+full(S[c]):location.origin+location.pathname+'#tree/'+c;
  try{await navigator.clipboard.writeText(v);if(dlg.open)alertMsg('복사했습니다.');else notify(offline?'분류 코드와 경로를 복사했습니다.':'로그인 사용자용 링크를 복사했습니다.')}catch{modal('분류 경로','<input id="sharevalue" style="width:100%" readonly value="'+esc(v)+'">');$('#sharevalue').select()}break}
 case 'data':dataModal();break;
 case 'backup':download('FNJ_ERP_v4_backup_'+db.rev+'.json',JSON.stringify(db),'application/json');break;
 case 'allxlsx':case 'xlsx':{const subset=a==='xlsx'?rows:db.small;if(!subset.length)throw Error('내보낼 소분류가 없습니다.');
 download('FNJ_ERP_v4_'+subset.length+'.xlsx',Sheets.write(db,subset),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');break}
 case 'import':$('#upload').click();break;
 case 'batch':filter={};await save({type:'batch',rows:batch});break;
 case 'account':await account();break;
 case 'alias':{const value=$('[name=alias]').value.trim();if(!value||value.length>40)throw Error('1~40자로 이름을 입력하세요.');localStorage.setItem(storageKey+'-name',value);me.name=value;close();notify('이름을 저장했습니다.');break}
 case 'addUser':await api('members',Object.fromEntries(new FormData($('#member'))));await account();break;
 case 'dsave':{
  if(offline)throw Error('의견은 웹판·로컬 서버에서 로그인한 뒤 남깁니다.');
  const no=d.no,choice=($(`[name="dc-${no}"]:checked`)||{}).value||'',opinion=$('#dt-'+no).value.trim();
  if(!opinion)throw Error('검토 의견을 적으세요.');
  const res=await api('decision',{no,choice,opinion});delete draft['dc-'+no];delete draft['dt-'+no];dset(res);draw();const st=dstate(decisionList.decisions.find(x=>x.no===no));notify(`결정 ${no}에 의견을 저장했습니다. 지금 상태: ${st}`);click({action:'dgo',no}).catch(()=>{});break}
 case 'dmark':{const j=djudge(d.no);modal(`결정 ${d.no} — ${d.st==='완료'?'검토 완료로':d.st?'검토 중으로':'자동 판단으로'} 바꾸기`,`<p>정책 결정대장에도 똑같이 바뀝니다. 새 의견이 들어오면 이 판단은 풀리고 의견을 다시 읽습니다.</p>${d.st?`<label>${d.st==='완료'?'검토가 끝났다고 본 이유':'남은 일'}<textarea id="mnote" rows="3" maxlength="500"></textarea></label>`:''}`,ok('dmarkok','바꾸기',{no:d.no,st:d.st,last:j.last}));break}
 case 'dmarkok':dset(await api('decisionmark',{no:d.no,state:d.st,last:+d.last,note:$('#mnote')?$('#mnote').value:''}));close();draw();notify(`결정 ${d.no}의 검토 상태를 바꿨습니다.`);break;
 case 'cpick': cg=d.g;clog=null;paint();break;
 case 'cclear': cf={};draw();break;
 case 'cmaster': view='master';mf={q:d.q};draw();window.scrollTo(0,0);break;
 case 'cundo': delete dd[d.k];paint();break;
 case 'cxlsx':{if(!dict||dict.wait)throw Error('공통코드를 불러오는 중입니다.');
  const G=Object.fromEntries(dict.groups.map(g=>[g.group,g])),yn=v=>v==='N'?'사용 안 함':'사용',who=x=>x.byName||'',when=x=>(x.updated||'').slice(0,16).replace('T',' ');
  const groups=[...dict.groups].sort((a,b)=>a.sort-b.sort||a.group.localeCompare(b.group)),order=Object.fromEntries(groups.map((g,i)=>[g.group,i]));
  const codes=[...dict.codes].sort((a,b)=>order[a.group]-order[b.group]||a.sort-b.sort||a.id-b.id);
  const day=new Date().toISOString().slice(0,10).replaceAll('-','');
  download('FNJ_ERP_공통코드_'+day+'.xlsx',Sheets.book([
   {name:'공통코드 값',columns:['그룹 코드','그룹 이름','코드','값 이름','설명','순서','사용','입력한 사람','입력한 때','고친 사람','고친 때'],width:[22,24,14,26,60,8,11,12,17,12,17],
    rows:codes.map(c=>[c.group,G[c.group]?.name,c.code,c.name,c.desc,c.sort,yn(c.use),c.createdBy||'',(c.createdAt||'').slice(0,16).replace('T',' '),who(c),when(c)])},
   {name:'그룹',columns:['그룹 코드','그룹 이름','종류','관리 기능','관리 기능 이름','원본','설명','값 수','사용 중인 값','순서','사용','고친 사람','고친 때'],width:[22,24,11,11,22,8,70,8,12,8,11,12,17],
    rows:groups.map(g=>{const cs=cCodes(g.group);return [g.group,g.name,g.category,g.owner,S[g.owner]?.name,g.ref,g.desc,cs.length,cs.filter(c=>c.use==='Y').length,g.sort,yn(g.use),who(g),when(g)]})},
   {name:'마스터에서 관리',columns:['마스터 번호','묶음','칸','막는 그룹 코드','막는 이름','값'],width:[11,20,22,30,36,70],
    rows:commonCode.reserved.map(r=>[r.no,r.name,r.field,r.codes.join(', '),r.names.join(', '),r.values.join(', ')])}
  ]),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
  notify(Object.keys(dd).length?'엑셀로 내려받았습니다. 아직 저장하지 않은 줄은 빠졌습니다.':'공통코드를 엑셀로 내려받았습니다.');break}
 case 'cgroup': if(!cEdit())throw Error('고치기는 웹판이나 로컬 서버에서 로그인한 뒤 합니다.');cForm(d.g&&dict.groups.find(x=>x.group===d.g));break;
 case 'cgsave':{const f=Object.fromEntries(new FormData($('#cform'))),isNew=!d.g,group=d.g||f.group.trim().toUpperCase();
  dict=await api('dict',{...f,op:'group',isNew,group,ver:+d.ver});if(isNew)cf={};cg=group;clog=null;close();draw();notify(isNew?'그룹을 추가했습니다. 아래 빈 줄에 값을 넣으세요.':'그룹 정보를 저장했습니다.');break}
 case 'csave':{const x=dd[d.k],old=dict.codes.find(c=>String(c.id)===d.k);
  if(x&&old&&x.code.trim().toUpperCase()!==old.code){modal('코드 값을 바꿀까요?',`<p>${code(old.code)} → ${code(x.code.trim().toUpperCase())}</p><p class="hint note">코드는 업무 자료에 저장되는 값입니다. 이미 이 코드로 저장한 자료가 있으면 이름을 찾지 못하게 됩니다. 화면에 보이는 말만 바꾸려면 '값 이름'을 고치세요.</p>`,ok('csaveok','코드 바꾸기',{k:d.k}));break}
  await cSave(d.k);break}
 case 'csaveok': await cSave(d.k);break;
 case 'clog':{if(clog&&clog.group===cg){clog=null;paint();break}const group=cg;clog={group,rows:null};paint();const r=await api('dict?log='+encodeURIComponent(group));if(clog&&clog.group===group){clog.rows=r.log;paint()}break}
 case 'dclear': df={};draw();break;
 case 'dgo': {const el=$('#dec-'+d.no);if(el)el.scrollIntoView({behavior:'smooth',block:'start'});break}
 case 'muser':{if(!admin())throw Error('관리자만 등록합니다.');const f=Object.fromEntries(new FormData($('#mmember')));if(!['viewer','editor'].includes(f.role))f.role='viewer';await api('members',f);musers=null;paint();notify(`「${f.name}」 계정을 등록했습니다.`);break}
 case 'maccess':await api('access',{id:d.id,disabled:d.off==='1'});musers=null;paint();break;
 case 'access':await api('access',{id:d.id,disabled:d.off==='1'});await account();break;
 case 'logout':if(runtime==='hosted')location.href='/signout-with-chatgpt?return_to=/';else{await api('logout',{});location.reload()}break;
 case 'password':modal('비밀번호 변경','<form id="password" class="form">'+fld('old','현재 비밀번호','',null,'full','password')+fld('password','새 비밀번호 (7자 이상)','',null,'full','password')+'</form>',ok('changePassword','저장'));break;
 case 'changePassword':await api('password',Object.fromEntries(new FormData($('#password'))));location.reload();break
 }
}
document.addEventListener('click',e=>{const target=e.target.closest('[data-action]');if(target)click(target.dataset).catch(error=>alertMsg(error.message))});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing&&e.target.dataset?.addval!==undefined){e.preventDefault();click({action:'maddval',i:e.target.dataset.addval}).catch(error=>alertMsg(error.message))}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing&&e.target.dataset?.dc!==undefined){e.preventDefault();click({action:'csave',k:e.target.dataset.dc}).catch(error=>alertMsg(error.message))}});
document.addEventListener('input',e=>{if(e.target.dataset.dc!==undefined)cType(e.target);if(e.target.id==='ckeyword'){cf.q=e.target.value;paint()}if(e.target.id==='keyword'){filter.q=e.target.value;boardMax={};paint()}if(e.target.id==='mkeyword'){mf.q=e.target.value;paint()}if(e.target.id==='dkeyword'){df.q=e.target.value;paint()}if(/^(qa-\d+|mv-(\d+|[MC]\d+)|d[to]-\d{3})$/.test(e.target.id))draft[e.target.id]=e.target.value});
document.addEventListener('change',e=>{
 const t=e.target;
 if(t.dataset.filter){filter[t.dataset.filter]=t.value;t.classList.toggle('picked',!!t.value);boardMax={};paint()}
 if(/^(qc-\d+|dc-\d{3})$/.test(t.name))draft[t.name]=t.value;
 if(t.dataset.dfilter){df[t.dataset.dfilter]=t.value;t.classList.toggle('picked',!!t.value);paint()}
 if(t.dataset.cfilter){cf[t.dataset.cfilter]=t.value;t.classList.toggle('picked',!!t.value);paint()}
 if(t.dataset.mfilter){mf[t.dataset.mfilter]=t.value;t.classList.toggle('picked',!!t.value);paint()}
 if(t.hasAttribute('data-choose')){locate(t.value);draw()}
 if(t.name==='level')editForm(t.value);
 if(t.name==='parent'&&dialogRecord&&!dialogRecord.ex)$('#edit [name=code]').value=nextCode(t.value,dialogRecord.level==='small'?S:M);
 if(t.id==='upload'){previewFile(t.files[0]).catch(e=>alertMsg(e.message));t.value=''}
});
document.addEventListener('dragstart',e=>{const task=e.target.closest('.task');if(task&&writer()){drag=task.dataset.code;e.dataTransfer.setData('text/plain',drag)}});
document.addEventListener('dragover',e=>{const lane=e.target.closest('.column');if(lane&&drag){e.preventDefault();$$('.over').forEach(x=>x.classList.remove('over'));lane.classList.add('over')}});
document.addEventListener('dragend',()=>{drag='';$$('.over').forEach(x=>x.classList.remove('over'))});
document.addEventListener('drop',e=>{const lane=e.target.closest('.column');if(drag&&lane){e.preventDefault();const r=S[drag],dev=devs[+lane.dataset.lane];if(dev!==r.dev)save({type:'edit',level:'small',row:{...r,dev}});drag=''}});
window.addEventListener('resize',schedule);
new ResizeObserver(schedule).observe($('#panel'));
window.addEventListener('message',e=>{const f=$('#reviewframe');if(f&&e.source===f.contentWindow&&e.data?.fnj==='view'&&e.data.view==='decision'){view='decision';filter={};draw();if(e.data.no)setTimeout(()=>click({action:'dgo',no:e.data.no}).catch(()=>{}),50)}});
window.addEventListener('hashchange',()=>{if(db){filter={};route();draw()}});
window.addEventListener('storage',e=>{if(offline&&e.key===storageKey)reload(true).catch(e=>notify(e.message))});
function sign(first){
 const el=$('#sign');el.hidden=false;$('#main').hidden=true;
 el.innerHTML=`<form class="sheet" id="signin"><h1>${first?'관리자 계정 만들기':'로그인'}</h1><p>${first?'이 PC에서 처음 사용할 관리자 계정을 설정하세요.':'등록한 사내 계정으로 로그인하세요.'}</p>${fld('id','아이디','',null,'field')}${first?fld('name','이름','',null,'field'):''}${fld('password',first?'비밀번호 (7자 이상)':'비밀번호','',null,'field','password')}<button class="primary">${first?'계정 만들기':'로그인'}</button><div id="signerror" class="err"></div></form>`;
 $('#signin').onsubmit=async e=>{e.preventDefault();try{await api(first?'setup':'login',Object.fromEntries(new FormData(e.target)));location.reload()}catch(err){$('#signerror').textContent=err.message}}
}
async function boot(){
 if(offline){db=readLocal();me={role:'admin',name:localStorage.getItem(storageKey+'-name')||'내 PC'}}
 else{
  const welcome=await api('session');if(!welcome.me){if(runtime==='hosted'){location.href='/signin-with-chatgpt?return_to=/';return}return sign(welcome.first)}
  const result=await api('state');db=result.state;me=result.me;
  setInterval(()=>{if(!document.hidden)reload(true).catch(e=>notify(e.message))},25000);
 }
 indices();route();draw()
}
boot().catch(err=>{$('#panel').innerHTML=empty('불러오지 못했습니다. '+err.message,btn('retry','다시 열기'));$('[data-action=retry]').onclick=()=>location.reload()})
})();
