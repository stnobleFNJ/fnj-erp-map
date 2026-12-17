<?php
// 근태·급여 목업 — 실명과 개인별 급여가 들어 있어 로그인한 사람에게만 본문(_lib/timekeeping.html, deploy.cjs가 올림)을 줍니다.
// 예전 주소 timekeeping.html은 이 파일로 넘기는 안내 쪽(timekeeping.stub.html)입니다.
require __DIR__.'/_lib/boot.php';
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('X-Robots-Tag: noindex, nofollow');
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
header("Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src data: blob:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'");
if(!$me){
  http_response_code(401);
  exit('<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>로그인이 필요합니다</title><body style="font-family:sans-serif;max-width:480px;margin:15vh auto;padding:0 20px;line-height:1.7"><h1 style="font-size:1.4rem">로그인한 뒤 볼 수 있습니다</h1><p>이 화면에는 직원 급여 정보가 있습니다. ERP Map에 로그인한 다음 이 쪽을 새로 고치세요.</p><p><a href="./" target="_blank" rel="noopener">ERP Map 로그인 열기</a></p></body></html>');
}
$file=__DIR__.'/_lib/timekeeping.html';
if(!is_file($file)){http_response_code(404);exit('근태 화면 파일이 없습니다. deploy.cjs로 다시 올리세요.');}
// data-server=1 이면 화면이 데이터 차이 이력을 브라우저가 아니라 api/tkreview(ERP_TK_REVIEW)에 저장함
echo str_replace('<body data-server="0">','<body data-server="1">',file_get_contents($file));
