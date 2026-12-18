<?php
// 공통 준비: 설정 읽기, 보안 머리글, 주소 확인, DB 열기
require __DIR__.'/model.php';
require __DIR__.'/store.php';
$CFG=require __DIR__.'/config.php';   // config.sample.php를 복사해 만듦(Git에 안 올림)
define('APP_PATH',rtrim(dirname($_SERVER['SCRIPT_NAME']),'/\\').'/');   // 예: /erp_map/

function is_https(){return (!empty($_SERVER['HTTPS'])&&$_SERVER['HTTPS']!=='off')||(isset($_SERVER['HTTP_X_FORWARDED_PROTO'])&&$_SERVER['HTTP_X_FORWARDED_PROTO']==='https');}
function self_origin(){return (is_https()?'https://':'http://').$_SERVER['HTTP_HOST'];}
function host_ok(){global $CFG;return in_array(strtolower(isset($_SERVER['HTTP_HOST'])?$_SERVER['HTTP_HOST']:''),$CFG['hosts'],true);}
function security_headers(){
  header('Cache-Control: no-store');
  header('X-Content-Type-Options: nosniff');
  header("Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; frame-src 'self'; frame-ancestors 'none'; form-action 'self'");
  header('Referrer-Policy: same-origin');
}
function setup_cookie_ok(){
  global $CFG;
  return !empty($CFG['setup_key'])&&isset($_COOKIE['fnj_setup'])&&is_string($_COOKIE['fnj_setup'])&&hash_equals($CFG['setup_key'],$_COOKIE['fnj_setup']);
}
function clear_setup_cookie(){header('Set-Cookie: fnj_setup=; SameSite=Strict; Path='.APP_PATH.'; HttpOnly; Max-Age=0'.(is_https()?'; Secure':''),false);}
function open_db(){
  global $CFG;
  $db=Store::open($CFG);
  Store::fill($db,__DIR__.'/seed.json',trim((string)@file_get_contents(__DIR__.'/version.txt')));
  Dict::fill($db);
  return $db;
}
