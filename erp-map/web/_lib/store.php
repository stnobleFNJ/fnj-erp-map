<?php
// ERP Map 데이터베이스(MySQL/MariaDB) — 표 이름과 열은 로컬 db.cjs(SQLite)와 같습니다. db.cjs를 고치면 여기도 고칩니다.
// 웹에만 있는 표: ERP_SESSIONS(로그인 세션), ERP_ATTEMPTS(로그인 실패 횟수) — 로컬 서버는 이 둘을 메모리에 둡니다. ERP_TK_REVIEW(근태 화면의 데이터 차이 처리 이력)도 웹에만 있습니다.
require_once __DIR__.'/dict.php';

class Store {
  const COLS=[
    'large'=>[['code','code'],['zone','zone'],['name','name'],['desc','description']],
    'middle'=>[['code','code'],['parent','parent'],['name','name'],['desc','description']],
    'small'=>[['code','code'],['parent','parent'],['name','name'],['desc','description'],['group','biz_group'],['state','state'],['phase','phase'],['way','way'],['usage','usage'],['source','source'],['dev','dev'],['assignee','assignee'],['note','note']],
  ];
  const TABLE=['large'=>'ERP_LARGE','middle'=>'ERP_MIDDLE','small'=>'ERP_SMALL'];

  static function schema(){
    $t=' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci';
    return array_merge(Dict::schema(),[
      "CREATE TABLE IF NOT EXISTS ERP_META(`key` VARCHAR(40) PRIMARY KEY, `value` TEXT)$t",
      "CREATE TABLE IF NOT EXISTS ERP_USERS(`id` VARCHAR(70) PRIMARY KEY, `name` VARCHAR(40) NOT NULL, `role` VARCHAR(10) NOT NULL, `pass` VARCHAR(255) NOT NULL, `disabled` TINYINT NOT NULL DEFAULT 0, `seq` INT NOT NULL AUTO_INCREMENT UNIQUE)$t",
      "CREATE TABLE IF NOT EXISTS ERP_LARGE(`code` VARCHAR(20) PRIMARY KEY, `zone` VARCHAR(140) NOT NULL, `name` VARCHAR(90) NOT NULL, `description` TEXT NOT NULL, `sort` INT NOT NULL)$t",
      "CREATE TABLE IF NOT EXISTS ERP_MIDDLE(`code` VARCHAR(20) PRIMARY KEY, `parent` VARCHAR(20) NOT NULL, `name` VARCHAR(90) NOT NULL, `description` TEXT NOT NULL, `sort` INT NOT NULL,
        KEY ERP_MIDDLE_PARENT(`parent`), CONSTRAINT ERP_MIDDLE_FK FOREIGN KEY(`parent`) REFERENCES ERP_LARGE(`code`))$t",
      // usage: 국가사업·CX·일반사업 3자리 — 2 핵심(●) 1 함께 씀(○) 0 없음
      "CREATE TABLE IF NOT EXISTS ERP_SMALL(`code` VARCHAR(20) PRIMARY KEY, `parent` VARCHAR(20) NOT NULL, `name` VARCHAR(90) NOT NULL, `description` TEXT NOT NULL,
        `biz_group` VARCHAR(140) NOT NULL, `state` VARCHAR(20) NOT NULL, `phase` VARCHAR(20) NOT NULL, `way` VARCHAR(20) NOT NULL, `usage` CHAR(3) NOT NULL,
        `usage_national` CHAR(1) AS (SUBSTRING(`usage`,1,1)) VIRTUAL, `usage_cx` CHAR(1) AS (SUBSTRING(`usage`,2,1)) VIRTUAL, `usage_general` CHAR(1) AS (SUBSTRING(`usage`,3,1)) VIRTUAL,
        `source` TEXT NOT NULL, `dev` VARCHAR(20) NOT NULL, `assignee` VARCHAR(80) NOT NULL, `note` TEXT NOT NULL, `sort` INT NOT NULL,
        KEY ERP_SMALL_PARENT(`parent`), CONSTRAINT ERP_SMALL_FK FOREIGN KEY(`parent`) REFERENCES ERP_MIDDLE(`code`))$t",
      "CREATE TABLE IF NOT EXISTS ERP_LOG(`id` INT PRIMARY KEY, `type` VARCHAR(20) NOT NULL, `by_name` VARCHAR(40), `time` VARCHAR(30), `level` VARCHAR(10), `code` VARCHAR(20), `entry` MEDIUMTEXT NOT NULL,
        KEY ERP_LOG_CODE(`code`))$t",
      "CREATE TABLE IF NOT EXISTS ERP_PENDING(`id` INT PRIMARY KEY, `sort` INT NOT NULL, CONSTRAINT ERP_PENDING_FK FOREIGN KEY(`id`) REFERENCES ERP_LOG(`id`))$t",
      // 마스터코드 설정 탭의 입력. 반영 여부는 저장소에서 정함(동기화 키로 status를 바꿈)
      "CREATE TABLE IF NOT EXISTS ERP_MASTER_INPUT(`id` INT AUTO_INCREMENT PRIMARY KEY, `kind` VARCHAR(10) NOT NULL, `grp` VARCHAR(60) NOT NULL, `value` TEXT NOT NULL,
        `area` VARCHAR(60) NOT NULL DEFAULT '', `codes` VARCHAR(80) NOT NULL DEFAULT '', `reason` TEXT NOT NULL, `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL,
        `created` VARCHAR(30) NOT NULL, `status` VARCHAR(10) NOT NULL DEFAULT '검토 대기', `decision` VARCHAR(500) NOT NULL DEFAULT '', `decided` VARCHAR(30) NOT NULL DEFAULT '')$t",
      "CREATE TABLE IF NOT EXISTS ERP_MASTER_ANSWER(`id` INT AUTO_INCREMENT PRIMARY KEY, `qkey` VARCHAR(80) NOT NULL, `choice` VARCHAR(20) NOT NULL DEFAULT '', `answer` TEXT NOT NULL,
        `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `created` VARCHAR(30) NOT NULL, KEY ERP_MASTER_ANSWER_KEY(`qkey`))$t",
      // 사내 결정 검토 의견. 지우거나 고치지 않고 쌓음
      "CREATE TABLE IF NOT EXISTS ERP_DECISION_REVIEW(`id` INT AUTO_INCREMENT PRIMARY KEY, `dno` CHAR(3) NOT NULL, `choice` VARCHAR(20) NOT NULL DEFAULT '', `org` VARCHAR(40) NOT NULL DEFAULT '',
        `opinion` TEXT NOT NULL, `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `by_role` VARCHAR(10) NOT NULL DEFAULT '', `created` VARCHAR(30) NOT NULL, KEY ERP_DECISION_REVIEW_NO(`dno`))$t",
      // 결정마다 검토가 끝났는지 사람이 바꾼 판단(자동 판단은 review.js). last = 그때 마지막 의견 번호, 뒤에 새 의견이 오면 풀림
      "CREATE TABLE IF NOT EXISTS ERP_DECISION_MARK(`id` INT AUTO_INCREMENT PRIMARY KEY, `dno` CHAR(3) NOT NULL, `state` VARCHAR(10) NOT NULL DEFAULT '', `last` INT NOT NULL,
        `note` VARCHAR(500) NOT NULL DEFAULT '', `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `created` VARCHAR(30) NOT NULL, KEY ERP_DECISION_MARK_NO(`dno`))$t",
      // 업무 책임자·개발 담당 배정(설계 산출물 화면). ref = 결정 번호·대분류·중분류 코드. 고치지 않고 쌓으며 지금 값은 ref마다 마지막 줄
      "CREATE TABLE IF NOT EXISTS ERP_DUTY(`id` INT AUTO_INCREMENT PRIMARY KEY, `ref` VARCHAR(5) NOT NULL, `owner` VARCHAR(40) NOT NULL DEFAULT '', `deputy` VARCHAR(40) NOT NULL DEFAULT '',
        `dev` VARCHAR(40) NOT NULL DEFAULT '', `due` VARCHAR(10) NOT NULL DEFAULT '', `note` VARCHAR(500) NOT NULL DEFAULT '', `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL,
        `created` VARCHAR(30) NOT NULL, KEY ERP_DUTY_REF(`ref`))$t",
      // 근태 화면(timekeeping.php) 데이터 차이의 확인·처리 방법·메모. 지우거나 고치지 않고 쌓음. 지금 값 = 항목·종류별 마지막 줄
      "CREATE TABLE IF NOT EXISTS ERP_TK_REVIEW(`id` INT AUTO_INCREMENT PRIMARY KEY, `item_key` VARCHAR(120) NOT NULL, `kind` VARCHAR(10) NOT NULL, `value` TEXT NOT NULL,
        `grp` VARCHAR(10) NOT NULL, `item` VARCHAR(200) NOT NULL, `val_a` TEXT NOT NULL, `val_b` TEXT NOT NULL,
        `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `created` VARCHAR(30) NOT NULL, KEY ERP_TK_REVIEW_KEY(`item_key`,`kind`))$t",
      // 코드 반영 분포도(match.php)의 '운영 PG 다시 읽기' 요청. 사내망 PC가 동기화 키로 받아 처리(대기 → 완료·실패)
      "CREATE TABLE IF NOT EXISTS ERP_MATCH_REQUEST(`id` INT AUTO_INCREMENT PRIMARY KEY, `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `created` VARCHAR(30) NOT NULL,
        `status` VARCHAR(10) NOT NULL DEFAULT '대기', `note` VARCHAR(500) NOT NULL DEFAULT '', `done` VARCHAR(30) NOT NULL DEFAULT '')$t",
      "CREATE TABLE IF NOT EXISTS ERP_SESSIONS(`token` CHAR(64) PRIMARY KEY, `user_id` VARCHAR(70) NOT NULL, `end_at` BIGINT NOT NULL, KEY ERP_SESSIONS_USER(`user_id`))$t",
      "CREATE TABLE IF NOT EXISTS ERP_ATTEMPTS(`user_id` VARCHAR(70) PRIMARY KEY, `count` INT NOT NULL, `until` BIGINT NOT NULL)$t",
      "CREATE OR REPLACE VIEW ERP_V_SMALL AS
        SELECT s.code AS `코드`, l.code AS `대분류코드`, l.name AS `대분류`, l.zone AS `영역`, m.code AS `중분류코드`, m.name AS `중분류`,
         s.name AS `세분류`, s.description AS `설명`, s.biz_group AS `적용사업군`, s.state AS `현재상태`, s.phase AS `권장단계`, s.way AS `교육방식`,
         CASE s.usage_national WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS `국가사업`,
         CASE s.usage_cx       WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS `CX`,
         CASE s.usage_general  WHEN '2' THEN '●' WHEN '1' THEN '○' ELSE '' END AS `일반사업`,
         s.source AS `현재처리처`, s.dev AS `개발상태`, s.assignee AS `담당자`, s.note AS `비고`
        FROM ERP_SMALL s JOIN ERP_MIDDLE m ON m.code=s.parent JOIN ERP_LARGE l ON l.code=m.parent
        ORDER BY l.sort, m.sort, s.sort",
    ]);
  }

  static function open($cfg){
    $db=new PDO('mysql:host='.$cfg['db_host'].';dbname='.$cfg['db_name'].';charset=utf8mb4',$cfg['db_user'],$cfg['db_pass'],[
      PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC,PDO::ATTR_EMULATE_PREPARES=>true]);
    $db->exec("SET time_zone='+00:00'");
    // 표·보기가 하나라도 없으면 schema 전체를 다시 실행(IF NOT EXISTS·OR REPLACE라 있는 것은 그대로)
    $have=$db->query("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN('ERP_META','ERP_USERS','ERP_LARGE','ERP_MIDDLE','ERP_SMALL','ERP_LOG','ERP_PENDING','ERP_SESSIONS','ERP_ATTEMPTS','ERP_V_SMALL','ERP_MASTER_INPUT','ERP_MASTER_ANSWER','ERP_DECISION_REVIEW','ERP_TK_REVIEW','ERP_CODE_GROUP','ERP_CODE','ERP_CODE_LOG','ERP_MATCH_REQUEST','ERP_DUTY','ERP_DECISION_MARK')")->fetchColumn();
    if((int)$have<20)foreach(self::schema() as $q)$db->exec($q);
    return $db;
  }

  static function meta($db,$key){$q=$db->prepare('SELECT `value` FROM ERP_META WHERE `key`=?');$q->execute([$key]);$v=$q->fetchColumn();return $v===false?null:$v;}
  static function setMeta($db,$key,$value){$db->prepare('INSERT INTO ERP_META(`key`,`value`) VALUES(?,?) ON DUPLICATE KEY UPDATE `value`=VALUES(`value`)')->execute([$key,(string)$value]);}
  static function rev($db){return (int)self::meta($db,'rev');}
  static function ready($db){return self::meta($db,'rev')!==null;}

  // 표 → 앱 상태 {large,middle,small,log,pending,rev}
  static function load($db){
    $s=[];
    foreach(Model::LEVELS as $level){
      $cols=self::COLS[$level];
      $names=implode(',',array_map(function($c){return '`'.$c[1].'`';},$cols));
      $s[$level]=[];
      foreach($db->query("SELECT $names FROM ".self::TABLE[$level].' ORDER BY `sort`') as $r){
        $row=[];foreach($cols as $c)$row[$c[0]]=(string)$r[$c[1]];
        $s[$level][]=$row;
      }
    }
    $s['log']=[];
    foreach($db->query('SELECT `entry` FROM ERP_LOG ORDER BY `id` DESC') as $r)$s['log'][]=json_decode($r['entry'],true);
    $s['pending']=array_map('intval',$db->query('SELECT `id` FROM ERP_PENDING ORDER BY `sort`')->fetchAll(PDO::FETCH_COLUMN));
    $s['rev']=self::rev($db);
    return $s;
  }

  // 앱 상태 → 표 (트랜잭션 안에서 부름). 분류는 통째로 다시 쓰고, 기록은 새 것만 더함
  static function write($db,$s){
    $db->exec('DELETE FROM ERP_PENDING');
    foreach(['small','middle','large'] as $level)$db->exec('DELETE FROM '.self::TABLE[$level]);
    foreach(Model::LEVELS as $level){
      $cols=self::COLS[$level];
      $ins=$db->prepare('INSERT INTO '.self::TABLE[$level].'('.implode(',',array_map(function($c){return '`'.$c[1].'`';},$cols)).',`sort`) VALUES('.implode(',',array_fill(0,count($cols)+1,'?')).')');
      foreach($s[$level] as $i=>$r){$v=[];foreach($cols as $c)$v[]=$r[$c[0]];$v[]=$i;$ins->execute($v);}
    }
    $last=(int)$db->query('SELECT MAX(`id`) FROM ERP_LOG')->fetchColumn();
    $ins=$db->prepare('INSERT INTO ERP_LOG(`id`,`type`,`by_name`,`time`,`level`,`code`,`entry`) VALUES(?,?,?,?,?,?,?)');
    foreach(array_reverse($s['log']) as $e)if($e['id']>$last){
      $g=function($k)use($e){return isset($e[$k])?$e[$k]:null;};
      $ins->execute([$e['id'],$e['type'],$g('by'),$g('time'),$g('level'),$g('code'),json_encode($e,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES)]);
    }
    $pin=$db->prepare('INSERT INTO ERP_PENDING(`id`,`sort`) VALUES(?,?)');
    foreach($s['pending'] as $i=>$id)$pin->execute([$id,$i]);
    self::setMeta($db,'rev',$s['rev']);
  }

  static function tx($db,$fn){
    $db->beginTransaction();
    try{$v=$fn();$db->commit();return $v;}catch(Exception $e){$db->rollBack();throw $e;}
  }

  // 처음 열 때 seed.json(현행 분류표)으로 채움. 이미 채워진 DB는 그대로 둠
  static function fill($db,$seedFile,$version){
    if(self::ready($db))return 'kept';
    $seed=json_decode(file_get_contents($seedFile),true);
    Model::validate($seed);$state=Model::init($seed);
    self::tx($db,function()use($db,$state,$version){
      $db->query("SELECT GET_LOCK('erp_map_fill',10)");
      if(self::ready($db))return;
      self::write($db,$state);
      self::setMeta($db,'version',$version);self::setMeta($db,'filled_from','seed');self::setMeta($db,'filled_at',gmdate('c'));
    });
    return 'seed';
  }
}
