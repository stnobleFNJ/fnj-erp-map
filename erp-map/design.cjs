// 설계 산출물 화면(/design) — docs/설계·docs/결정·사업별 메뉴·사업 운영 흐름을 읽어 한 페이지로 만듦
// 서버는 요청받을 때마다 원본 문서를 다시 읽으므로 문서를 고치면 새로고침만 하면 됨(만든 파일을 저장소에 두지 않음).
// 분류·공통코드 이름과 검토 의견은 화면이 ERP Map DB(api/state·dict·decision)에서 받아 25초마다 맞춤.
// node erp-map/design.cjs <출력 경로>   서버 없이 볼 사본(이름은 seed.json 기준)
'use strict';
const fs=require('fs'),path=require('path'),{marked}=require('./vendor/marked.cjs');
const root=path.join(__dirname,'..'),docs=path.join(root,'docs'),read=f=>fs.readFileSync(f,'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n');
// 물결표 하나는 범위 표시(월~일)라 취소선으로 바꾸지 않음
marked.use({tokenizer:{del(src){return src.startsWith('~~')?false:undefined}}});
const SKIP=['016','017'];   // scripts/make_decision_list.py의 SKIP과 같게 맞춤
function split(text){
 const m=text.match(/^---\n([\s\S]*?)\n---\n/),meta={};
 if(m)for(const l of m[1].split('\n')){const x=l.match(/^([^:]+):\s*(.*)$/);if(x)meta[x[1].trim()]=x[2].replace(/\s+#.*$/,'').replace(/^#.*$/,'').trim()}
 return {meta,body:m?text.slice(m[0].length):text}
}
function files(){
 const list=(dir,re)=>fs.readdirSync(dir).filter(f=>re.test(f)).sort().map(f=>path.join(dir,f)),D=path.join(docs,'설계');
 const row=(kind,file,id)=>({kind,file,id});
 return [row('전사 산출물',path.join(D,'전사','README.md'),'home'),
  ...list(path.join(D,'전사'),/^[ABC]\d_.*\.md$/).map(f=>row('전사 산출물',f,path.basename(f).slice(0,2))),
  ...list(D,/^[A-Z]{2}_.*\.md$/).map(f=>row('파트 설계',f,path.basename(f).slice(0,2))),
  ...list(path.join(docs,'결정'),/^\d{3}_.*\.md$/).map(f=>row('결정 기록',f,path.basename(f).slice(0,3))).filter(x=>!SKIP.includes(x.id))]
}
function load(){
 const all=files(),ids=new Map(all.map(x=>[path.resolve(x.file),x.id]));
 const pages={'erd.html':'erd','match.html':'match'};
 return all.map(({kind,file,id})=>{
  const {meta,body}=split(read(file));
  // 문서끼리의 링크는 화면 안 이동으로, 화면에 없는 저장소 문서는 글자로만 남김
  const src=body.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g,(all,t,href)=>{
   if(/^(https?:|#)/.test(href))return all;
   const p=path.resolve(path.dirname(file),decodeURI(href.split('#')[0])),to=ids.get(p);
   if(to)return `[${t}](#${to})`;
   return pages[path.basename(p)]?`[${t}](${pages[path.basename(p)]})`:t
  });
  // 결정 기록의 '적용과 개발' 칸 → 정책 결정대장
  const part=h=>{const sec=kind==='결정 기록'&&body.match(new RegExp('^## '+h+'\\n([\\s\\S]*?)(?=^## )','m'));return sec?Object.fromEntries([...sec[1].matchAll(/^- ([^:\n]+): *(.*)$/gm)].map(m=>[m[1],m[2].trim()])):undefined},apply=part('적용과 개발'),taken=part('검토 의견 반영');
  // 전사 산출물의 '단계' 표(B1 Work Flow 등) → 단계 번호마다 칸을 모음. B1 화면의 사업 17단계 보기가 씀
  let steps;if(kind==='전사 산출물')for(const t of marked.lexer(body).filter(t=>t.type==='table'&&t.header[0]?.text==='단계'))for(const r of t.rows){const k=r[0].text.trim();steps??={};steps[k]??={};t.header.slice(1).forEach((h,i)=>{steps[k][h.text]=(r[i+1]?.text||'').replace(/\[([^\]]+)\]\([^)]*\)/g,'$1').trim()})}
  // 파트 설계 3장 '업무 흐름' → 모듈(중분류)마다 한 덩어리. 업무 흐름 화면의 '모듈별'이 씀
  let mods,link3;const s3=kind==='파트 설계'&&src.match(/^## 3\. 업무 흐름\n([\s\S]*?)(?=^## 4)/m);
  if(s3)for(const c of s3[1].split(/^### /m).slice(1)){const h=c.split('\n')[0].trim(),rest=c.slice(h.length+1);
   if(/^모듈 사이 흐름/.test(h))link3=marked.parse(rest);else{const x=h.match(/^([A-Z]{2}-\d\d) (.*)$/);if(x&&/^\| 순서 \|/m.test(rest)){
    // 단계 표를 줄 단위로도 넘김 → 화면이 역할별 업무흐름도(스윔레인)를 그림
    const plain=s=>(s||'').replace(/\[([^\]]+)\]\([^)]*\)/g,'$1').replace(/[`*]/g,'').trim(),t=marked.lexer(rest).find(t=>t.type==='table'&&t.header[0]?.text==='순서'),li=k=>plain(rest.match(new RegExp('^- '+k+': (.*)$','m'))?.[1]);
    const H=t?t.header.map(h=>h.text.trim()):[],col=(r,n)=>{const i=H.indexOf(n);return i<0?'':plain(r[i]?.text)};
    const rows=t?t.rows.map(r=>({no:col(r,'순서'),job:col(r,'하는 일'),codes:col(r,'세분류'),master:col(r,'마스터코드').replace(/^[—-]$/,''),who:col(r,'하는 사람'),tool:col(r,'화면·도구'),rec:col(r,'남는 기록'),go:col(r,'다음으로 가는 조건')})):[];
    const ct=marked.lexer(rest).find(t=>t.type==='table'&&t.header[0]?.text==='경우'),cases=ct?ct.rows.length:0;
    (mods??=[]).push({code:x[1],name:x[2],start:li('시작'),end:li('끝'),master:li('마스터코드'),cases,rows,html:marked.parse(rest)})}}}
  return {id,kind,apply,taken,steps,mods,link3,title:meta['제목']||meta['산출물']||(meta['파트']?meta['코드']+' '+meta['파트']:'산출물 진행표'),state:meta['상태']||'',meta,html:marked.parse(src)}
 })
}
const json=v=>JSON.stringify(v).replaceAll('<','\\u003c');
function page(mode='local'){
 const {csv}=require('./build.cjs'),seed=JSON.parse(read(path.join(__dirname,'seed.json')));
 const menus=csv(read(path.join(root,'data','04_사업별메뉴.csv'))).map(r=>[r['메뉴 코드'],r['분류'],r['중분류'],r['세부'],r['주요 입력 항목'],r['산출물'],r['연결 기능 코드']]);
 const dict=JSON.parse(read(path.join(root,'master-code','common_code.json'))).groups.map(g=>({code:g.code,name:g.name,codes:g.codes.map(c=>[c.code,c.name,c.use||'Y']),owner:g.owner,ref:g.ref,use:g.use||'Y'}));
 const link={};   // 운영 연결 판정 — docs/시스템현황/05-코드매칭.md 3절 표
 for(const m of read(path.join(docs,'시스템현황','05-코드매칭.md')).matchAll(/^\| `(\w+)` \| .*? \| .*? \| \d+ \| (.*?) \| .*? \|$/gm))link[m[1]]=m[2];
 const master={};
 try{for(const g of JSON.parse(read(path.join(root,'master-code','FNJ_ERP_마스터코드_검토.html')).match(/id="data">([\s\S]*?)<\/script>/)[1]).groups)master[g.id]=g.name}catch(e){console.error('design 마스터 이름:',e.message)}
 // 확인 질문(답은 ERP Map DB)과 근태 모듈의 미결정 D1~D9
 const ask=[...csv(read(path.join(root,'master-code','check_questions.csv'))).map(r=>[r['키'],r['질문'],r['지금 안']]),...JSON.parse(read(path.join(root,'module-dev','attendance.json'))).open.map(o=>['근태 모듈 '+o.id,o.item,o.default])];
 // 업무 흐름(B1): 분류표 '사업 운영 흐름'·'연동 목록'·'현장 요청' 시트
 const sheet=f=>csv(read(path.join(root,'data',f)));
 const flow=sheet('08_사업운영흐름.csv').filter(r=>/^(\d+|공통)$/.test(r['순서'])).map(r=>[r['순서'],r['단계'],r['하는 일'],r['지금 하는 곳(기존 시스템)'],r['막히는 점'],r['ERP에 필요한 것'],r['분류 코드'],r['현재 ERP'],r['이관'],r['우선']]);
 const links=sheet('09_연동목록.csv').map(r=>[r['#'],r['연동 대상'],r['방향(ERP 기준)'],r['주고받는 데이터'],r['권장 방식'],r['분류 코드']]);
 const field=sheet('10_현장요청.csv').map(r=>[r['구분'],r['요청·문제'],r['출처'],r['우선'],r['반영한 세분류']]);
 const ver=read(path.join(__dirname,'version.txt')).trim();
 return read(path.join(__dirname,'design.html')).replace('/*DATA*/',()=>`${read(path.join(__dirname,'review.js'))}
const MODE=${json(mode)},VER=${json(ver)},BASE=${json(seed)},DOCS=${json(load())},MENUS=${json(menus)},DICT=${json(dict)},LINK=${json(link)},MASTER=${json(master)},ASK=${json(ask)},FLOW=${json(flow)},LINKS=${json(links)},FIELD=${json(field)};`)
}
// 그림 도구(Mermaid)만 CDN에서 받음. web/design.php와 같게 맞춤
const csp="default-src 'none'; script-src 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'unsafe-inline'; img-src data:; font-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'";
module.exports={page,csp,load};
if(require.main===module){
 if(!process.argv[2]){console.error('사용법: node erp-map/design.cjs <출력 경로>');process.exit(1)}
 fs.writeFileSync(process.argv[2],page('offline'));console.log('→ '+process.argv[2])
}
