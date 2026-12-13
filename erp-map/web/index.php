<?php
// ERP Map 화면 — 로컬 server.cjs가 '/'에서 주는 페이지와 같은 파일(_lib/app.html, build.cjs --web 으로 만듦)을 줍니다.
require __DIR__.'/_lib/boot.php';
security_headers();
if(!host_ok()){http_response_code(403);exit('등록된 서버 주소가 아닙니다.');}
if(!is_https()){header('Location: https://'.$_SERVER['HTTP_HOST'].$_SERVER['REQUEST_URI'],true,301);exit;}
// 첫 관리자 계정 만들기: index.php?setup=<config의 setup_key> 로 한 번 들어오면 이 브라우저에서만 계정 만들기 화면이 열림
if(isset($_GET['setup'])){
  if(!empty($CFG['setup_key'])&&is_string($_GET['setup'])&&hash_equals($CFG['setup_key'],$_GET['setup']))
    header('Set-Cookie: fnj_setup='.$CFG['setup_key'].'; SameSite=Strict; Path='.APP_PATH.'; HttpOnly; Max-Age=3600; Secure',false);
  header('Location: '.APP_PATH,true,303);exit;
}
header('Content-Type: text/html; charset=utf-8');
readfile(__DIR__.'/_lib/app.html');
