// ERP Map 페이지 만들기 — 저장소용(원본 v4.0 build.cjs를 판 번호·출력 경로를 받게 고침)
// node erp-map/build.cjs [출력 경로]   기본: viz/ERP_map.html
const fs=require('fs'),path=require('path');
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8');
const ver=(()=>{try{return read('version.txt').trim()}catch{return 'v7.0'}})();   // 예: v7.0
const key=ver.replace(/\.0$/,'').replace('.','_');                               // 예: v7
function app(){
 return read('app.js')
  .replace('v4.0</span>',ver+'</span>')
  .replace("'fnj-erp-map-v4-local'","'fnj-erp-map-"+key+"-local'")
  .replaceAll("'FNJ_ERP_v4_","'FNJ_ERP_"+key+"_");
}
// 마스터 코드(master-code/master_code.csv) → 화면에 넣을 배열. 따옴표 칸 안의 쉼표·줄바꿈을 지킴
function csv(text){
 const rows=[];let row=[],f='',q=false;
 for(let i=0;i<text.length;i++){const c=text[i];
  if(q){if(c==='"'){if(text[i+1]==='"'){f+='"';i++}else q=false}else f+=c}
  else if(c==='"')q=true;else if(c===','){row.push(f);f=''}
  else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(f);rows.push(row);row=[];f=''}else f+=c}
 if(f||row.length){row.push(f);rows.push(row)}
 const [h=[],...body]=rows;return body.filter(r=>r.some(Boolean)).map(r=>Object.fromEntries(h.map((k,j)=>[k,r[j]||''])))
}
// master_code.csv(묶음) · check_questions.csv(확인할 것 — scripts/master_questions.py가 만듦)
function master(file='master_code.csv'){
 try{return JSON.stringify(csv(fs.readFileSync(path.join(__dirname,'..','master-code',file),'utf8').replace(/^\uFEFF/,''))).replaceAll('<','\\u003c')}catch{return '[]'}
}
// 모듈개발(module-dev/<id>.json, 있으면 <id>.schema.sql을 sql로 붙임) → 화면에 넣을 배열
function modules(){
 const dir=path.join(__dirname,'..','module-dev');
 try{return JSON.stringify(fs.readdirSync(dir).filter(f=>/^[a-z0-9_-]+\.json$/.test(f)).sort().map(f=>{
  const m=JSON.parse(fs.readFileSync(path.join(dir,f),'utf8')),sql=path.join(dir,f.replace(/\.json$/,'.schema.sql'));
  if(fs.existsSync(sql))m.sql=fs.readFileSync(sql,'utf8');return m})).replaceAll('<','\\u003c')}catch(e){console.error('module-dev:',e.message);return '[]'}
}
// 마스터코드 검토본(master-code/FNJ_ERP_마스터코드_검토.html — scripts/build_master_review.py가 만듦) → 문자열 하나.
// '마스터코드 검토' 탭이 iframe에 그대로 띄우고, '마스터코드 설정'은 그 안의 데이터(<script id="data">)를 읽어 카드에 붙임
function review(){
 try{return JSON.stringify(fs.readFileSync(path.join(__dirname,'..','master-code','FNJ_ERP_마스터코드_검토.html'),'utf8')).replaceAll('<','\\u003c')}catch{return '""'}
}
// 사내 결정 목록(docs/결정/결정_목록.json — scripts/make_decision_list.py가 만듦) → '검토의견 입력' 화면
function decisions(){
 try{return JSON.stringify(JSON.parse(fs.readFileSync(path.join(__dirname,'..','docs','결정','결정_목록.json'),'utf8'))).replaceAll('<','\\u003c')}catch{return 'null'}
}
// 공통코드(master-code/common_code.json — scripts/build_common_code.py가 만듦): 내 PC판에 보일 처음 값과 마스터 충돌 목록
function common(){
 try{const {patches,...c}=JSON.parse(fs.readFileSync(path.join(__dirname,'..','master-code','common_code.json'),'utf8'));return JSON.stringify(c).replaceAll('<','\\u003c')}catch{return '{"categories":[],"groups":[],"reserved":[]}'}   // 일괄 수정 목록(patches)은 서버만 씀
}
function page(mode){
 const parts={THEME:read('style.css'),MODEL:read('core.js')+'\n'+read('review.js'),EXCEL:read('excel.js'),MODE:JSON.stringify(mode),APP:app(),SEED:mode==='offline'?read('seed.json').replaceAll('<','\\u003c'):'null',MASTER:master(),MASTERQ:master('check_questions.csv'),MODULES:modules(),REVIEW:review(),DECISIONS:decisions(),COMMON:common()};
 return read('index.html').replace(/\/\*([A-Z]+)\*\//g,(_,k)=>parts[k]);
}
if(require.main===module){
 const out=process.argv[2]||path.join(__dirname,'..','viz','ERP_map.html');
 fs.writeFileSync(out,page('offline'));
 console.log(ver+' → '+out);
}
module.exports={page,csv};
