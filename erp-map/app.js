(()=>{
'use strict';
const {levels,names,states,phases,ways,devs,biz,zones,fields,init,changes,apply}=Model;
const $=q=>document.querySelector(q), $$=q=>Array.from(document.querySelectorAll(q)), dlg=$('#dlg');
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const attrs=obj=>Object.entries(obj).map(([k,v])=>' data-'+k+'="'+esc(v)+'"').join('');
const keys={tree:'분류 탐색',map:'전체 지도',viz:'시각화',matrix:'사업별 비교',board:'개발 관리',history:'변경 이력'};
const paths={viz:'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8M12 3v5M21 12h-5M5.6 18.4l3.6-3.6',tree:'M3 5h6v5H3zM15 3h6v5h-6zM15 16h6v5h-6zM9 7h3v12h3M12 6h3',map:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',board:'M3 4h18v16H3zM9 4v16M15 4v16M6 8v4M12 8v7M18 8v2',matrix:'M3 4h18v16H3zM3 10h18M3 15h18M9 4v16M15 4v16',history:'M3 11a9 9 0 1 1 2 7M3 4v7h6M12 7v6l4 2',add:'M12 5v14M5 12h14',edit:'m4 16 13-13 4 4-13 13-5 1zM14 6l4 4',search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15 15l6 6',close:'M5 5l14 14M19 5 5 19',refresh:'M4 10a8 8 0 0 1 14-4l2 3M20 3v6h-6M20 14a8 8 0 0 1-14 4l-2-3M4 21v-6h6',data:'M3 6c0-5 18-5 18 0s-18 5-18 0v12c0 5 18 5 18 0V6M3 12c0 5 18 5 18 0',user:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 5 0 0 1 16 0v2',link:'M8 11l-3 3a4 4 0 1 0 5 6l4-4M16 13l3-3a4 4 0 0 0-5-6l-4 4M9 15l6-6',comment:'M3 4h18v13H9l-6 4zM7 9h10M7 13h6',list:'M4 6h1M9 6h12M4 12h1M9 12h12M4 18h1M9 18h12',layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',work:'M3 7h18v13H3zM8 7V3h8v4M3 11l9 3 9-3',book:'M12 6Q7 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15',building:'M2 21h20M5 21V3h10v18M15 10h5v11M9 7h2M9 11h2M9 15h2',open:'M6 9l6 6 6-6',fold:'M6 15l6-6 6 6',people:'M14 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M2 21v-3a8 5 0 0 1 16 0v3M18 4q6 4 0 7M20 14q3 1 3 6'};
const ico=(name,size=18)=>paths[name]?`<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`:'';
const btn=(act,label,i='',cl='',a={})=>`<button type="button" class="${cl}" data-action="${act}"${attrs(a)}>${ico(i)}${label}</button>`;
const ib=(act,label,i,a={})=>`<button type="button" class="mini quiet" aria-label="${esc(label)}" title="${esc(label)}" data-action="${act}"${attrs(a)}>${ico(i)}</button>`;
const options=(list,val)=>list.map(p=>{const [v,t]=Array.isArray(p)?p:[p,p];return `<option value="${esc(v)}"${v===val?' selected':''}>${esc(t)}</option>`}).join('');
const code=x=>'<span class="code">'+esc(x)+'</span>',num=x=>'<span class="num">'+x+'</span>',tag=(x,c='')=>'<span class="tag '+c+'">'+esc(x)+'</span>',badge=r=>tag(r.state,'s'+states.indexOf(r.state)),nf=n=>n.toLocaleString('ko-KR');
const norm=x=>String(x||'').toLowerCase().replace(/[\s·_./-]/g,'');
const time=x=>new Date(x).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',dateStyle:'medium',timeStyle:'short'});
const offline=runtime==='offline',storageKey='fnj-erp-map-v4-local',roleName={admin:'관리자',editor:'편집자',viewer:'조회자'};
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
async function api(path='',body){
 const res=await fetch('api/'+path,{method:body?'POST':'GET',cache:'no-store',credentials:'same-origin',headers:{'Content-Type':'application/json','X-FNJ-App':'erp-map'},body:body?JSON.stringify(body):undefined});
 let data;try{data=await res.json()}catch{throw Error('서버 응답을 확인할 수 없습니다.')}
 if(res.status===401&&path!=='login'){location.reload();throw Error('로그인이 필요합니다.')}
 if(!res.ok)throw Error(data.error||'요청 처리에 실패했습니다.');return data
}
function readLocal(){let json=localStorage.getItem(storageKey);if(!json)return init(seed);let s=JSON.parse(json);Model.validate(s);return s}
function locate(c){
 if(S[c]){picked=c;bid=S[c].parent;aid=M[bid].parent}
 else if(M[c]){bid=c;aid=M[c].parent;picked=''}
 else if(B[c]){aid=c;bid='';picked=''}
}
function route(){const [v,c]=location.hash.slice(1).split('/');if(Object.hasOwn(keys,v))view=v;if(c)locate(c)}
function remember(){try{history.replaceState(null,'','#'+view+(view==='tree'?'/'+(picked||bid||aid):''))}catch{}}
async function reload(silent=false){
 if(dlg.open||busy||!db)return;
 const old=db.rev;let x;
 if(offline)x=readLocal();else{const payload=await api('state?rev='+old);if(payload.me)me=payload.me;x=payload.state}
 if(dlg.open||busy||db.rev!==old)return;
 if(x&&x.rev!==old){db=x;indices();draw();if(silent)notify('다른 사용자의 변경을 반영했습니다.')}
 if(!silent){draw();notify('최신 데이터를 확인했습니다.')}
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
function draw(){
 $('#nav').innerHTML=Object.entries(keys).map(([k,v])=>btn('view',v,k,view===k?'on':'',{view:k})).join('');
 $('#account').innerHTML=btn('data','데이터','data')+btn('account','<span>'+esc(offline?'내 PC':me.name)+'</span>','user','user');
 $('#filterbox').innerHTML=view==='viz'?'':filters();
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
 $('#heading').innerHTML=`<div><div class="row"><h1>${keys[view]}</h1><span class="version">v4.0</span></div><div class="stats">${stats}</div></div><div class="tools">${btn('reload','새로고침','refresh')}${view!=='history'?btn('xlsx','엑셀 내보내기','data'):''}${writer()&&['tree','map'].includes(view)?btn('new','분류 추가','add','primary'):''}</div>`;
 if(view==='viz'){if(!$('#vizframe'))$('#panel').innerHTML=vizView()}else $('#panel').innerHTML=view==='history'?logView():!BC.size?empty('조건에 맞는 업무가 없습니다.',btn('clear','검색 조건 초기화')):({tree,map:overview,board,matrix})[view]();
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
 case 'access':await api('access',{id:d.id,disabled:d.off==='1'});await account();break;
 case 'logout':if(runtime==='hosted')location.href='/signout-with-chatgpt?return_to=/';else{await api('logout',{});location.reload()}break;
 case 'password':modal('비밀번호 변경','<form id="password" class="form">'+fld('old','현재 비밀번호','',null,'full','password')+fld('password','새 비밀번호 (7자 이상)','',null,'full','password')+'</form>',ok('changePassword','저장'));break;
 case 'changePassword':await api('password',Object.fromEntries(new FormData($('#password'))));location.reload();break
 }
}
document.addEventListener('click',e=>{const target=e.target.closest('[data-action]');if(target)click(target.dataset).catch(error=>alertMsg(error.message))});
document.addEventListener('input',e=>{if(e.target.id==='keyword'){filter.q=e.target.value;boardMax={};paint()}});
document.addEventListener('change',e=>{
 const t=e.target;
 if(t.dataset.filter){filter[t.dataset.filter]=t.value;t.classList.toggle('picked',!!t.value);boardMax={};paint()}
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
