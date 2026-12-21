// ERP Map 웹판(PHP+MySQL)을 cafe24에 올림
// node erp-map/web/deploy.cjs <계정 정보 파일> [원격 폴더=erp_map] [--only=timekeeping]
//   --only=timekeeping : 근태·급여 목업과 이력 저장 API를 올림(먼저 python scripts/build_timekeeping.py). 처음 열 때 ERP_TK_REVIEW 표가 생김
//   --only=timekeeping-page : 근태·급여 목업의 본문만 올림
//   --only=match : 코드 반영 분포도(match.php·_lib/match.html)만 올림(먼저 python scripts/build_match.py, 현행화는 scripts/refresh_match.py)
//   --only=erd   : 전체 시스템 ERD(erd.php·_lib/erd.html)만 올림(먼저 python scripts/build_erd.py)
//   --only=design : 설계 산출물(design.php·_lib/design.html·.htaccess)만 올림. 올릴 때 docs/설계·docs/결정에서 바로 만듦
//   계정 정보 파일 형식: "* host : …", "* id : …", "* password : …" 세 줄 (Git에 올리지 않는 곳에 둠)
// 하는 일: _lib/config.php가 없으면 만듦(DB = cafe24 기본값: localhost, DB 이름·아이디 = FTP 아이디, 비밀번호 = FTP 비밀번호)
//          → 화면(app.html)을 로컬 서버와 같은 내용으로 만듦 → seed.json·version.txt·시각화 사본(viz.html)과 함께 FTP로 올림
'use strict';
const fs=require('fs'),path=require('path'),os=require('os'),crypto=require('crypto'),{execFileSync}=require('child_process');
const {page}=require('../build.cjs'),Design=require('../design.cjs');
const here=__dirname,root=path.join(here,'..');
const args=process.argv.slice(2),only=(args.find(a=>a.startsWith('--only='))||'').slice(7),[credFile,remoteArg]=args.filter(a=>!a.startsWith('--'));
if(only&&!['timekeeping','timekeeping-page','match','erd','design'].includes(only)){console.error('--only에는 timekeeping, timekeeping-page, match, erd, design 중 하나를 씁니다.');process.exit(1)}
const remote=(remoteArg||'erp_map').replace(/^\/+|\/+$/g,'');
if(!credFile){console.error('사용법: node erp-map/web/deploy.cjs <계정 정보 파일> [원격 폴더]');process.exit(1)}
const cred={};
for(const line of fs.readFileSync(credFile,'utf8').split(/\r?\n/)){const m=line.match(/^\s*\*?\s*(host|id|password)\s*:\s*(.+?)\s*$/i);if(m)cred[m[1].toLowerCase()]=m[2]}
if(!cred.host||!cred.id||!cred.password){console.error('계정 정보 파일에서 host·id·password를 찾지 못했습니다.');process.exit(1)}

const php=v=>"'"+String(v).replace(/\\/g,'\\\\').replace(/'/g,"\\'")+"'";
const config=path.join(here,'_lib','config.php');
if(!fs.existsSync(config)){
 fs.writeFileSync(config,`<?php\n// deploy.cjs가 만든 설정 — Git에 올리지 않음\nreturn [\n  'db_host'=>'localhost',\n  'db_name'=>${php(cred.id)},\n  'db_user'=>${php(cred.id)},\n  'db_pass'=>${php(cred.password)},\n  'hosts'=>[${php(cred.host.toLowerCase())}],\n  'setup_key'=>${php(crypto.randomBytes(24).toString('hex'))},\n  'sync_key'=>${php(crypto.randomBytes(32).toString('hex'))},\n];\n`);
 console.log('만듦: '+config);
}else{
 // 예전에 만든 config.php에 마스터코드 동기화 키가 없으면 더함(값은 화면에 찍지 않음)
 const c=fs.readFileSync(config,'utf8');
 if(!/'sync_key'/.test(c)){fs.writeFileSync(config,c.replace(/\];\s*$/,`  'sync_key'=>${php(crypto.randomBytes(32).toString('hex'))},\n];\n`));console.log('더함: config.php sync_key')}
}
// 같은 cafe24 계정에 연결된 다른 도메인으로도 접속할 수 있게 hosts에 더함
const extraHosts=['fnj.or.kr','www.fnj.or.kr'];
{
 const c=fs.readFileSync(config,'utf8'),m=c.match(/'hosts'\s*=>\s*\[([^\]]*)\]/);
 if(m){
  const have=[...m[1].matchAll(/'([^']*)'/g)].map(x=>x[1].toLowerCase()),add=extraHosts.filter(h=>!have.includes(h));
  if(add.length){fs.writeFileSync(config,c.replace(m[0],`'hosts'=>[${[...have,...add].map(php).join(',')}]`));console.log('더함: config.php hosts '+add.join(', '))}
 }else console.error('config.php에서 hosts를 찾지 못했습니다.');
}

// 올릴 파일: [로컬 경로 또는 내용, 원격 경로]
// 근태·급여 목업: 본문은 막힌 _lib에 두고 timekeeping.php가 로그인 확인 뒤 줌. 본문을 만든 PC에서만 올라감
const tk=path.join(root,'..','timekeeping','timekeeping.html');
const tkFiles=fs.existsSync(tk)?[[tk,'_lib/timekeeping.html'],['timekeeping.php'],['timekeeping.stub.html','timekeeping.html']]:[];
const dict=[['_lib/dict.php'],[path.join(root,'..','master-code','common_code.json'),'_lib/common_code.json']];   // 공통코드(Dictionary) — store.php가 읽으므로 먼저 올림
const tkApi=[...dict,['_lib/store.php'],['api.php']];   // 데이터 차이 이력 저장(ERP_TK_REVIEW)
const matchFiles=[['match.php'],[path.join(root,'..','docs','시스템현황','match.html'),'_lib/match.html']];   // 코드 반영 분포도
const erdFiles=[['erd.php'],[path.join(root,'..','docs','시스템현황','erd.html'),'_lib/erd.html']];   // 전체 시스템 ERD
const designFiles=[[{text:Design.page()},'_lib/design.html'],['design.php'],['.htaccess']];   // 설계 산출물 — 지금 문서로 바로 만듦
if(only&&only.startsWith('timekeeping')&&!tkFiles.length){console.error('timekeeping/timekeeping.html이 없습니다. python scripts/build_timekeeping.py를 먼저 돌리세요.');process.exit(1)}
const files=only==='match'?matchFiles:only==='erd'?erdFiles:only==='design'?designFiles:only==='timekeeping-page'?tkFiles.slice(0,1):only?[...tkApi,...tkFiles]:[
 ...dict,
 ['.htaccess'],['index.php'],['api.php'],['viz.php'],
 ['_lib/.htaccess'],['_lib/boot.php'],['_lib/model.php'],['_lib/store.php'],['_lib/config.php'],
 [path.join(root,'seed.json'),'_lib/seed.json'],[path.join(root,'version.txt'),'_lib/version.txt'],
 [{text:page('local')},'_lib/app.html'],
 [path.join(root,'..','viz','index_단독.html'),'_lib/viz.html'],   // 시각화 탭(먼저 python scripts/build_viz.py)
 ...matchFiles,   // 코드 반영 분포도(먼저 python scripts/build_match.py)
 ...erdFiles,     // 전체 시스템 ERD(먼저 python scripts/build_erd.py)
 ...designFiles,  // 설계 산출물(지금 문서로 바로 만듦)
 ...tkFiles,
];
const stage=fs.mkdtempSync(path.join(os.tmpdir(),'erp-map-web-'));
try{
 for(const [src,dst0] of files){
  const dst=dst0||src,local=path.join(stage,dst);
  fs.mkdirSync(path.dirname(local),{recursive:true});
  if(typeof src==='object')fs.writeFileSync(local,src.text);else fs.copyFileSync(path.isAbsolute(src)?src:path.join(here,src),local);
  execFileSync('curl',['-sS','--fail','--ftp-create-dirs','--max-time','120','-u',cred.id+':'+cred.password,'-T',local,`ftp://${cred.host}/${remote}/${dst}`],{stdio:['ignore','ignore','inherit']});
  console.log('올림: '+remote+'/'+dst);
 }
}finally{fs.rmSync(stage,{recursive:true,force:true})}
console.log(`끝: https://${cred.host}/${remote}/`);
