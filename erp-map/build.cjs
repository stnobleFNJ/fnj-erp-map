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
function page(mode){
 const parts={THEME:read('style.css'),MODEL:read('core.js'),EXCEL:read('excel.js'),MODE:JSON.stringify(mode),APP:app(),SEED:mode==='offline'?read('seed.json').replaceAll('<','\\u003c'):'null'};
 return read('index.html').replace(/\/\*([A-Z]+)\*\//g,(_,k)=>parts[k]);
}
if(require.main===module){
 const out=process.argv[2]||path.join(__dirname,'..','viz','ERP_map.html');
 fs.writeFileSync(out,page('offline'));
 console.log(ver+' → '+out);
}
module.exports={page};
