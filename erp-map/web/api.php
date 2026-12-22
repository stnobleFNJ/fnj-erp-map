<?php
// ERP Map 웹 서버 API — 로컬 server.cjs의 /api/… 와 같은 요청·응답을 PHP로 처리합니다. server.cjs를 고치면 여기도 고칩니다.
// 주소: /erp_map/api/<동작>  (.htaccess가 api.php?a=<동작> 으로 넘김)
require __DIR__.'/_lib/boot.php';

function json_out($v,$status=200){
  http_response_code($status);header('Content-Type: application/json; charset=utf-8');
  echo json_encode($v,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);exit;
}
function fail($msg,$code=400){json_out(['error'=>$msg],$code);}
function token(){return bin2hex(random_bytes(32));}
function now_ms(){return (int)floor(microtime(true)*1000);}
// 비밀번호: 7~140자. bcrypt는 72바이트까지만 보므로 SHA-256으로 먼저 줄임
function protect($password){
  if(!is_string($password)||mb_strlen($password,'UTF-8')<7||mb_strlen($password,'UTF-8')>140)throw new UserError('비밀번호는 7~140자로 입력하세요.');
  return password_hash(base64_encode(hash('sha256',$password,true)),PASSWORD_DEFAULT);
}
function matches($row,$pass){
  return $row&&is_string($pass)&&password_verify(base64_encode(hash('sha256',$pass,true)),$row['pass']);
}
function q($db,$sql,$args=[]){$st=$db->prepare($sql);$st->execute($args);return $st;}
function add_user($db,$data,$role){
  $id=strtolower(trim((string)(isset($data['id'])?$data['id']:'')));$name=trim((string)(isset($data['name'])?$data['name']:''));
  if(!preg_match('/^[a-z0-9._@-]{2,70}$/D',$id)||$name===''||mb_strlen($name,'UTF-8')>40)throw new UserError('아이디는 영문·숫자 2~70자, 이름은 1~40자로 설정하세요.');
  if(q($db,'SELECT id FROM ERP_USERS WHERE id=?',[$id])->fetch())throw new UserError('이미 등록한 아이디입니다.');
  q($db,'INSERT INTO ERP_USERS(id,name,role,pass) VALUES(?,?,?,?)',[$id,$name,$role,protect(isset($data['password'])?$data['password']:null)]);return $id;
}
function first($db){return !q($db,'SELECT id FROM ERP_USERS LIMIT 1')->fetch();}
function revoke($db,$id){q($db,'DELETE FROM ERP_SESSIONS WHERE user_id=?',[$id]);}
// ---- 마스터코드 설정 — server.cjs와 같게 맞춤
function master_input($d){
  $kind=(string)(isset($d['kind'])?$d['kind']:'');if(!in_array($kind,['값 추가','고침','새 묶음'],true))throw new UserError('입력 종류를 고르세요.');
  $t=function($k,$max,$need,$label)use($d){$v=trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));$n=mb_strlen($v,'UTF-8');
    if(($need&&$n===0)||$n>$max)throw new UserError($label.'은(는) '.($need?'1~':'').$max.'자로 입력하세요.');return $v;};
  return [$kind,$t('group',60,true,'묶음'),$t('value',1000,true,'값'),$t('area',60,false,'영역'),$t('codes',80,false,'분류 코드'),$t('reason',1000,false,'이유·근거')];
}
function master_list($db){
  $rows=q($db,'SELECT id,kind,grp AS `group`,value,area,codes,reason,by_name AS byName,created,status,decision,decided FROM ERP_MASTER_INPUT ORDER BY id DESC')->fetchAll();
  foreach($rows as &$r)$r['id']=(int)$r['id'];return $rows;
}
function master_answer($d){
  $t=function($k,$max,$label)use($d){$v=trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));if(mb_strlen($v,'UTF-8')>$max)throw new UserError($label.'은(는) '.$max.'자까지 입력하세요.');return $v;};
  $key=$t('key',80,'질문');$choice=$t('choice',20,'선택');$answer=$t('answer',1000,'응답');
  if($key==='')throw new UserError('질문을 고르세요.');if($choice===''&&$answer==='')throw new UserError('선택하거나 응답을 적으세요.');
  return [$key,$choice,$answer];
}
// ---- 사내 결정 검토 의견 — server.cjs와 같게 맞춤. 고치거나 지우지 않고 쌓음
function decision_input($d){
  $t=function($k,$max,$label)use($d){$v=trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));if(mb_strlen($v,'UTF-8')>$max)throw new UserError($label.'은(는) '.$max.'자까지 입력하세요.');return $v;};
  $no=$t('no',3,'결정 번호');$choice=$t('choice',20,'의견 구분');$org=$t('org',40,'소속·직책');$opinion=$t('opinion',2000,'검토 의견');
  if(!preg_match('/^\d{3}$/D',$no))throw new UserError('결정을 고르세요.');
  if($choice!==''&&!in_array($choice,['제안 동의','다른 안','추가 확인 필요','기타'],true))throw new UserError('의견 구분을 다시 고르세요.');
  if($opinion==='')throw new UserError('검토 의견을 적으세요.');
  return [$no,$choice,$org,$opinion];
}
// 업무 책임자·개발 담당 배정 — 편집자 이상. server.cjs와 같게 맞춤
function duty_input($db,$d){
  $t=function($k,$max,$label)use($d){$v=trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));if(mb_strlen($v,'UTF-8')>$max)throw new UserError($label.'은(는) '.$max.'자까지 입력하세요.');return $v;};
  $ref=$t('ref',5,'배정할 곳');$due=$t('due',10,'기한');$row=[$ref,$t('owner',40,'업무 책임자'),$t('deputy',40,'대체자'),$t('dev',40,'개발 담당'),$due,$t('note',500,'메모')];
  if(!preg_match('/^(\d{3}|[A-Z]{2}(-\d{2})?)$/D',$ref)||(!ctype_digit($ref)&&!q($db,'SELECT code FROM '.(strlen($ref)===2?'ERP_LARGE':'ERP_MIDDLE').' WHERE code=?',[$ref])->fetch()))throw new UserError('배정할 결정이나 분류를 고르세요.');
  if($due!==''&&!(preg_match('/^(\d{4})-(\d{2})-(\d{2})$/D',$due,$m)&&checkdate((int)$m[2],(int)$m[3],(int)$m[1])))throw new UserError('기한을 날짜로 입력하세요.');
  return $row;
}
function duty_list($db){
  $rows=q($db,'SELECT id,ref,owner,deputy,dev,due,note,by_name AS byName,created FROM ERP_DUTY ORDER BY id DESC')->fetchAll();
  foreach($rows as &$r)$r['id']=(int)$r['id'];return $rows;
}
function review_list($db){
  $rows=q($db,'SELECT id,dno AS `no`,choice,org,opinion,by_id AS byId,by_name AS byName,by_role AS byRole,created FROM ERP_DECISION_REVIEW ORDER BY id DESC')->fetchAll();
  foreach($rows as &$r)$r['id']=(int)$r['id'];return $rows;
}
function decision_data($db){
  $marks=q($db,'SELECT id,dno AS `no`,state,`last`,note,by_name AS byName,created FROM ERP_DECISION_MARK ORDER BY id DESC')->fetchAll();
  foreach($marks as &$m){$m['id']=(int)$m['id'];$m['last']=(int)$m['last'];}
  return ['reviews'=>review_list($db),'marks'=>$marks];
}
// ---- 근태 화면 데이터 차이(웹에만 있음) — 확인(ok)·처리 방법(plan)·메모(memo)를 바꿀 때마다 한 줄씩 쌓음
function tk_input($d){
  if(!is_array($d))throw new UserError('요청 내용을 확인하세요.');
  $t=function($k,$max,$label)use($d){$v=trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));if(mb_strlen($v,'UTF-8')>$max)throw new UserError($label.'은(는) '.$max.'자까지 입력하세요.');return $v;};
  $key=$t('key',120,'항목');$k=$t('k',10,'종류');$v=$t('v',1000,$k==='memo'?'메모':'값');$grp=$t('grp',10,'묶음');$item=$t('item',200,'항목 이름');
  if($key===''||$item===''||!in_array($k,['ok','plan','memo'],true)||!in_array($grp,['SITE','MM','RAIM','CALC'],true)||($k==='ok'&&!in_array($v,['0','1'],true)))throw new UserError('요청 내용을 확인하세요.');
  return [$key,$k,$v,$grp,$item,$t('a',4000,'값 ①'),$t('b',4000,'값 ②')];
}
function tk_list($db){
  $rows=q($db,'SELECT id,item_key AS `key`,kind AS k,value AS v,grp,item,val_a AS a,val_b AS b,by_name AS `by`,created AS t FROM ERP_TK_REVIEW ORDER BY id')->fetchAll();
  foreach($rows as &$r)$r['id']=(int)$r['id'];return $rows;
}
// 코드 반영 분포도의 '운영 PG 다시 읽기' 요청(로컬 server.cjs matchList와 같음)
function match_list($db,$all){return q($db,'SELECT id,by_name AS byName,created,status,note,done FROM ERP_MATCH_REQUEST'.($all?'':" WHERE status='대기'").' ORDER BY id DESC LIMIT 20')->fetchAll();}
function answer_list($db){
  $rows=q($db,'SELECT id,qkey AS `key`,choice,answer,by_name AS byName,created FROM ERP_MASTER_ANSWER ORDER BY id DESC')->fetchAll();
  foreach($rows as &$r)$r['id']=(int)$r['id'];return $rows;
}
function key_ok(){global $CFG;$k=isset($_SERVER['HTTP_X_FNJ_KEY'])?(string)$_SERVER['HTTP_X_FNJ_KEY']:'';return !empty($CFG['sync_key'])&&$k!==''&&hash_equals((string)$CFG['sync_key'],$k);}
// 로그인 세션: 아무 조작이 없으면 2시간 뒤 풀림(server.cjs의 IDLE_MS와 같음). 자동 새로고침(X-FNJ-Idle: 1)은 연장하지 않음
const SESSION_IDLE_MS=7200000;
function cookie($key,$ttl){
  header('Set-Cookie: fnj_session='.$key.'; SameSite=Strict; Path='.APP_PATH.'; HttpOnly; Max-Age='.$ttl.(is_https()?'; Secure':''),false);
}

security_headers();
if(!host_ok())fail('등록된 서버 주소가 아닙니다.',403);
$action=isset($_GET['a'])?(string)$_GET['a']:'';
$method=$_SERVER['REQUEST_METHOD'];
$origin=isset($_SERVER['HTTP_ORIGIN'])?$_SERVER['HTTP_ORIGIN']:'';
if((isset($_SERVER['HTTP_X_FNJ_APP'])?$_SERVER['HTTP_X_FNJ_APP']:'')!=='erp-map'||($origin!==''&&$origin!==self_origin()))fail('사이트에서 다시 요청하세요.',403);

try{
  $db=open_db();
  q($db,'DELETE FROM ERP_SESSIONS WHERE end_at<?',[now_ms()]);
  $ticket=isset($_COOKIE['fnj_session'])&&preg_match('/^[a-f0-9]{64}$/D',$_COOKIE['fnj_session'])?$_COOKIE['fnj_session']:null;
  $me=null;
  if($ticket){
    $sess=q($db,'SELECT user_id FROM ERP_SESSIONS WHERE token=? AND end_at>?',[hash('sha256',$ticket),now_ms()])->fetch();
    if($sess)$me=q($db,'SELECT id,name,role FROM ERP_USERS WHERE id=? AND disabled=0',[$sess['user_id']])->fetch()?:null;
    if($me&&(isset($_SERVER['HTTP_X_FNJ_IDLE'])?$_SERVER['HTTP_X_FNJ_IDLE']:'')!=='1'){
      q($db,'UPDATE ERP_SESSIONS SET end_at=? WHERE token=?',[now_ms()+SESSION_IDLE_MS,hash('sha256',$ticket)]);cookie($ticket,SESSION_IDLE_MS/1000);
    }
  }
  // 첫 관리자 계정: 사용자가 하나도 없고, 설정 주소(index.php?setup=…)로 들어온 브라우저만
  $setupOk=function()use($db){return first($db)&&setup_cookie_ok();};

  if($method==='GET'){
    if($action==='session')json_out(['me'=>$me,'first'=>$setupOk()]);
    if($action==='matchinbox'&&key_ok())json_out(['requests'=>match_list($db,false)]);
    if($action==='masterinbox'&&key_ok())json_out(['inputs'=>master_list($db),'answers'=>answer_list($db)]+decision_data($db));
    if(!$me)fail('세션이 만료됐습니다.',401);
    if($action==='master')json_out(['inputs'=>master_list($db),'answers'=>answer_list($db)]);
    if($action==='decision')json_out(decision_data($db));
    if($action==='duty')json_out(['duties'=>duty_list($db)]);
    if($action==='matchreq')json_out(['requests'=>match_list($db,true)]);
    if($action==='dict')json_out(isset($_GET['log'])&&is_string($_GET['log'])?['log'=>Dict::history($db,$_GET['log'])]:Dict::rows($db));
    if($action==='tkreview')json_out(['me'=>$me['name'],'log'=>tk_list($db)]);
    if($action==='state'){
      $rev=Store::rev($db);
      json_out(['me'=>$me,'state'=>(isset($_GET['rev'])&&$_GET['rev']===(string)$rev)?null:Store::load($db)]);
    }
    if($action==='members'&&$me['role']==='admin'){
      $users=q($db,'SELECT id,name,role,disabled FROM ERP_USERS ORDER BY seq')->fetchAll();
      foreach($users as &$u)$u['disabled']=(int)$u['disabled'];
      json_out(['users'=>$users]);
    }
    fail('권한이 없습니다.',403);
  }
  if($method!=='POST'||strpos(isset($_SERVER['CONTENT_TYPE'])?$_SERVER['CONTENT_TYPE']:'','application/json')!==0)fail('요청 형식이 다릅니다.',405);
  $raw=file_get_contents('php://input',false,null,0,4000001);
  if(strlen($raw)>4000000)fail('변경 용량을 줄여 주세요.',413);
  $data=json_decode($raw,true);
  if(!is_array($data))throw new UserError('요청 내용을 확인하세요.');

  if($action==='setup'||$action==='login'){
    $setup=$action==='setup';if($setup&&!$setupOk())fail('최초 설정은 설정 주소로 들어와서만 가능합니다.',403);
    $id=$setup?add_user($db,$data,'admin'):strtolower(trim((string)(isset($data['id'])?$data['id']:'')));
    $account=q($db,'SELECT * FROM ERP_USERS WHERE id=?',[$id])->fetch();
    $rec=q($db,'SELECT `count`,`until` FROM ERP_ATTEMPTS WHERE user_id=?',[$id])->fetch();
    $now=now_ms();
    if($rec&&$rec['count']>=6&&$rec['until']>$now)fail('잠시 뒤 다시 시도하세요.',429);
    if(!matches($account,isset($data['password'])?$data['password']:null)||$account['disabled']){
      $count=$rec&&$rec['until']>$now?$rec['count']+1:1;
      q($db,'INSERT INTO ERP_ATTEMPTS(user_id,`count`,`until`) VALUES(?,?,?) ON DUPLICATE KEY UPDATE `count`=VALUES(`count`),`until`=VALUES(`until`)',[$id,$count,$now+60000]);
      fail('아이디 또는 비밀번호를 확인하세요.',401);
    }
    q($db,'DELETE FROM ERP_ATTEMPTS WHERE user_id=?',[$id]);
    if($setup)clear_setup_cookie();
    $k=token();q($db,'INSERT INTO ERP_SESSIONS(token,user_id,end_at) VALUES(?,?,?)',[hash('sha256',$k),$id,$now+SESSION_IDLE_MS]);
    cookie($k,SESSION_IDLE_MS/1000);json_out(['ok'=>true]);
  }
  if($action==='masterdecide'&&key_ok()){
    $status=(string)(isset($data['status'])?$data['status']:'');$note=trim((string)(isset($data['note'])?$data['note']:''));
    if(!in_array($status,['반영','반려'],true)||mb_strlen($note,'UTF-8')>500)fail('반영 또는 반려와 500자 이하 메모를 보내세요.');
    $n=q($db,"UPDATE ERP_MASTER_INPUT SET status=?,decision=?,decided=? WHERE id=? AND status='검토 대기'",[$status,$note,gmdate('c'),(int)(isset($data['id'])?$data['id']:0)])->rowCount();
    if(!$n)fail('이미 정했거나 없는 입력입니다.',409);
    json_out(['ok'=>true]);
  }
  if($action==='matchdone'&&key_ok()){
    $status=(string)(isset($data['status'])?$data['status']:'');$note=trim((string)(isset($data['note'])?$data['note']:''));
    if(!in_array($status,['완료','실패'],true)||mb_strlen($note,'UTF-8')>500)fail('완료 또는 실패와 500자 이하 메모를 보내세요.');
    $n=q($db,"UPDATE ERP_MATCH_REQUEST SET status=?,note=?,done=? WHERE status='대기' AND id<=?",[$status,$note,gmdate('c'),(int)(isset($data['id'])?$data['id']:0)])->rowCount();
    if(!$n)fail('대기 중인 요청이 없습니다.',409);
    json_out(['ok'=>true,'n'=>$n]);
  }
  if(!$me)fail('다시 로그인하세요.',401);
  if($action==='matchreq'){
    if(!q($db,"SELECT id FROM ERP_MATCH_REQUEST WHERE status='대기' LIMIT 1")->fetch())q($db,'INSERT INTO ERP_MATCH_REQUEST(by_id,by_name,created) VALUES(?,?,?)',[$me['id'],$me['name'],gmdate('c')]);
    json_out(['requests'=>match_list($db,true)]);
  }
  if($action==='master'){
    if($me['role']==='viewer')fail('편집자 이상만 입력할 수 있습니다.',403);
    q($db,'INSERT INTO ERP_MASTER_INPUT(kind,grp,value,area,codes,reason,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?,?)',array_merge(master_input($data),[$me['id'],$me['name'],gmdate('c')]));
    json_out(['inputs'=>master_list($db)]);
  }
  // 공통코드(Dictionary): 로그인한 사람 누구나(조회자 포함) 그룹·값을 바로 고침. 바꾼 내용은 ERP_CODE_LOG에 쌓임
  if($action==='dict'){
    if(Dict::save($db,$data,$me)==='stale')fail('다른 사용자가 먼저 고쳤습니다. 새로고침한 뒤 다시 저장하세요.',409);
    json_out(Dict::rows($db));
  }
  if($action==='decision'){
    q($db,'INSERT INTO ERP_DECISION_REVIEW(dno,choice,org,opinion,by_id,by_name,by_role,created) VALUES(?,?,?,?,?,?,?,?)',array_merge(decision_input($data),[$me['id'],$me['name'],$me['role'],gmdate('c')]));
    json_out(decision_data($db));
  }
  // 검토가 끝났는지 사람이 바꿈(편집자 이상). 완료로 바꿀 때는 이유를 남김. state가 비면 자동 판단으로 돌아감
  if($action==='decisionmark'){
    if($me['role']==='viewer')fail('편집자 이상만 검토 상태를 바꿀 수 있습니다.',403);
    $s=function($k)use($data){return isset($data[$k])&&is_scalar($data[$k])?trim((string)$data[$k]):'';};$no=$s('no');$state=$s('state');$note=$s('note');
    if(!in_array($state,['완료','진행',''],true)||mb_strlen($note,'UTF-8')>500)throw new UserError('검토 상태와 500자 이하 이유를 보내세요.');
    $last=(int)q($db,'SELECT MAX(id) FROM ERP_DECISION_REVIEW WHERE dno=?',[$no])->fetchColumn();
    if(!$last)throw new UserError('의견이 있는 결정만 바꿀 수 있습니다.');if($state==='완료'&&$note==='')throw new UserError('검토가 끝났다고 본 이유를 적으세요.');
    if($last!==(int)$s('last'))fail('그사이 새 의견이 들어왔습니다. 의견을 확인한 뒤 다시 바꾸세요.',409);
    q($db,'INSERT INTO ERP_DECISION_MARK(dno,state,`last`,note,by_id,by_name,created) VALUES(?,?,?,?,?,?,?)',[$no,$state,$last,$note,$me['id'],$me['name'],gmdate('c')]);
    json_out(decision_data($db));
  }
  if($action==='duty'){
    if($me['role']==='viewer')fail('편집자 이상만 배정할 수 있습니다.',403);
    $row=duty_input($db,$data);
    if((int)q($db,'SELECT MAX(id) FROM ERP_DUTY WHERE ref=?',[$row[0]])->fetchColumn()!==(int)(isset($data['base'])?$data['base']:0))fail('다른 사용자가 먼저 배정을 바꿨습니다. 창을 닫고 바뀐 값을 확인한 뒤 다시 저장하세요.',409);
    q($db,'INSERT INTO ERP_DUTY(ref,owner,deputy,dev,due,note,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?,?)',array_merge($row,[$me['id'],$me['name'],gmdate('c')]));
    json_out(['duties'=>duty_list($db)]);
  }
  if($action==='tkreview'){
    $list=isset($data['list'])&&is_array($data['list'])?$data['list']:[];
    if(!$list||count($list)>1000)throw new UserError('한 번에 1~1000건을 보내세요.');
    $rows=array_map('tk_input',array_values($list));$at=gmdate('c');
    Store::tx($db,function()use($db,$rows,$me,$at){
      foreach($rows as $r)q($db,'INSERT INTO ERP_TK_REVIEW(item_key,kind,value,grp,item,val_a,val_b,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?,?,?)',array_merge($r,[$me['id'],$me['name'],$at]));
    });
    json_out(['me'=>$me['name'],'log'=>tk_list($db)]);
  }
  if($action==='masteranswer'){
    q($db,'INSERT INTO ERP_MASTER_ANSWER(qkey,choice,answer,by_id,by_name,created) VALUES(?,?,?,?,?,?)',array_merge(master_answer($data),[$me['id'],$me['name'],gmdate('c')]));
    json_out(['answers'=>answer_list($db)]);
  }
  if($action==='logout'){q($db,'DELETE FROM ERP_SESSIONS WHERE token=?',[hash('sha256',$ticket)]);cookie('',0);json_out(['ok'=>true]);}
  if($action==='password'){
    if(!matches(q($db,'SELECT pass FROM ERP_USERS WHERE id=?',[$me['id']])->fetch(),isset($data['old'])?$data['old']:null))fail('현재 비밀번호가 일치하지 않습니다.');
    q($db,'UPDATE ERP_USERS SET pass=? WHERE id=?',[protect(isset($data['password'])?$data['password']:null),$me['id']]);revoke($db,$me['id']);cookie('',0);json_out(['ok'=>true]);
  }
  if($action==='members'&&$me['role']==='admin'){add_user($db,$data,isset($data['role'])&&$data['role']==='editor'?'editor':'viewer');json_out(['ok'=>true]);}
  if($action==='access'&&$me['role']==='admin'){
    $uid=(string)(isset($data['id'])?$data['id']:'');
    q($db,"UPDATE ERP_USERS SET disabled=? WHERE id=? AND role!='admin'",[!empty($data['disabled'])?1:0,$uid]);revoke($db,$uid);json_out(['ok'=>true]);
  }
  if($action==='save'){
    $state=Store::tx($db,function()use($db,$data,$me){
      $db->query("SELECT `value` FROM ERP_META WHERE `key`='rev' FOR UPDATE");
      $current=Store::load($db);
      if(!isset($data['rev'])||$current['rev']!==$data['rev'])return null;
      $next=Model::apply($current,$data,$me);Store::write($db,$next);return $next;
    });
    if(!$state)fail('다른 사용자가 변경했습니다. 닫은 뒤 새로고침하세요.',409);
    json_out(['state'=>$state]);
  }
  fail('작업 권한이 없습니다.',403);
}catch(UserError $e){fail($e->getMessage());}
catch(Throwable $e){error_log('erp_map: '.$e->getMessage());fail('서버에서 처리하지 못했습니다. 잠시 뒤 다시 시도하세요.',500);}
