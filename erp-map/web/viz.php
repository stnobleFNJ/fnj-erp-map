<?php
// 시각화 탭 — 로컬 server.cjs의 GET /viz 와 같음. 로그인한 사람에게만 viz 단독 사본(_lib/viz.html, deploy.cjs가 올림)을 줍니다.
require __DIR__.'/_lib/boot.php';
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: same-origin');
if(!host_ok()){http_response_code(403);exit('등록된 서버 주소가 아닙니다.');}
if(!is_https()){header('Location: https://'.$_SERVER['HTTP_HOST'].$_SERVER['REQUEST_URI'],true,301);exit;}
$db=open_db();
$ticket=isset($_COOKIE['fnj_session'])&&preg_match('/^[a-f0-9]{64}$/D',$_COOKIE['fnj_session'])?$_COOKIE['fnj_session']:null;
$me=null;
if($ticket){
  $q=$db->prepare('SELECT u.id FROM ERP_SESSIONS s JOIN ERP_USERS u ON u.id=s.user_id WHERE s.token=? AND s.end_at>? AND u.disabled=0');
  $q->execute([hash('sha256',$ticket),(int)floor(microtime(true)*1000)]);$me=$q->fetch();
}
header('Content-Type: text/html; charset=utf-8');
if(!$me){http_response_code(401);exit('로그인한 뒤 볼 수 있습니다.');}
$file=__DIR__.'/_lib/viz.html';
if(!is_file($file)){http_response_code(404);exit('시각화 사본이 없습니다. deploy.cjs로 다시 올리세요.');}
header("Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline' https://cdnjs.cloudflare.com; style-src 'unsafe-inline' https://cdn.jsdelivr.net; font-src https://cdn.jsdelivr.net; img-src data: blob:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'");
readfile($file);
