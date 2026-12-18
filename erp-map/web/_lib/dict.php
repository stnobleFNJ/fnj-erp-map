<?php
// 공통코드(Dictionary) — 그룹·상세 2개 표 + 변경 이력. 로컬 dict.cjs와 같게 맞춤
// 지우지 않고 '사용 안 함'으로 둠. 전사 마스터(M·C)와 같은 그룹은 만들지 못하게 막음
class Dict {
  const CATEGORY=['진행 상태','판정·등급','사유','종류·구분','신고·외부 코드','공용값'];   // common_code.json categories와 같아야 함
  const GROUP='SELECT group_code AS `group`,group_name AS name,description AS `desc`,category,owner,ref_no AS ref,sort_order AS sort,use_yn AS `use`,created_by AS createdBy,created_at AS createdAt,updated_by AS byName,updated_at AS updated,ver FROM ERP_CODE_GROUP';
  const CODE='SELECT code_id AS id,group_code AS `group`,code,code_name AS name,description AS `desc`,sort_order AS sort,use_yn AS `use`,created_by AS createdBy,created_at AS createdAt,updated_by AS byName,updated_at AS updated,ver FROM ERP_CODE';

  static function schema(){
    $t=' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci';
    $who='`created_by` VARCHAR(40) NOT NULL, `created_at` VARCHAR(30) NOT NULL, `updated_by` VARCHAR(40) NOT NULL, `updated_at` VARCHAR(30) NOT NULL, `ver` INT NOT NULL DEFAULT 1';
    return [
      "CREATE TABLE IF NOT EXISTS ERP_CODE_GROUP(`group_code` VARCHAR(40) PRIMARY KEY, `group_name` VARCHAR(100) NOT NULL, `description` VARCHAR(500) NOT NULL DEFAULT '', `category` VARCHAR(20) NOT NULL, `owner` VARCHAR(20) NOT NULL DEFAULT '',
        `ref_no` VARCHAR(10) NOT NULL DEFAULT '', `sort_order` INT NOT NULL DEFAULT 0, `use_yn` CHAR(1) NOT NULL DEFAULT 'Y', $who)$t",
      "CREATE TABLE IF NOT EXISTS ERP_CODE(`code_id` INT AUTO_INCREMENT PRIMARY KEY, `group_code` VARCHAR(40) NOT NULL, `code` VARCHAR(40) NOT NULL, `code_name` VARCHAR(100) NOT NULL, `description` VARCHAR(500) NOT NULL DEFAULT '',
        `sort_order` INT NOT NULL DEFAULT 0, `use_yn` CHAR(1) NOT NULL DEFAULT 'Y', $who,
        UNIQUE KEY ERP_CODE_UNIQUE(`group_code`,`code`), CONSTRAINT ERP_CODE_FK FOREIGN KEY(`group_code`) REFERENCES ERP_CODE_GROUP(`group_code`))$t",
      "CREATE TABLE IF NOT EXISTS ERP_CODE_LOG(`id` INT AUTO_INCREMENT PRIMARY KEY, `group_code` VARCHAR(40) NOT NULL, `code_id` INT NULL, `action` VARCHAR(20) NOT NULL, `before_json` TEXT NOT NULL, `after_json` TEXT NOT NULL,
        `by_id` VARCHAR(70) NOT NULL, `by_name` VARCHAR(40) NOT NULL, `created` VARCHAR(30) NOT NULL, KEY ERP_CODE_LOG_GROUP(`group_code`))$t",
    ];
  }
  static function source(){return json_decode(file_get_contents(__DIR__.'/common_code.json'),true);}
  static function norm($s){return mb_strtolower(preg_replace('/[\s·_.\/()-]/u','',(string)$s),'UTF-8');}
  static function q($db,$sql,$args=[]){$st=$db->prepare($sql);$st->execute($args);return $st;}

  // 처음 값 넣기. 표에 없는 그룹만 통째로 더함(이미 있는 그룹·값은 화면에서 고친 값이 원본이라 건드리지 않음).
  // 같은 이름의 그룹을 누가 먼저 만들었으면 건너뜀. common_code.json이 바뀌었을 때만(크기·시각) 확인하고, 두 요청이 겹쳐도 한 번만
  static function fill($db){
    $f=__DIR__.'/common_code.json';$stamp=@filesize($f).'-'.@filemtime($f);
    if(Store::meta($db,'dict_seed')===$stamp)return;
    $db->query("SELECT GET_LOCK('erp_code_fill',10)")->fetchAll();
    try{
      Store::tx($db,function()use($db,$stamp){
        if(Store::meta($db,'dict_seed')===$stamp)return;
        $codes=[];$names=[];
        foreach(self::q($db,'SELECT group_code,group_name FROM ERP_CODE_GROUP FOR UPDATE')->fetchAll() as $r){$codes[$r['group_code']]=1;$names[self::norm($r['group_name'])]=1;}
        $at=gmdate('c');$by='처음 값';
        foreach(self::source()['groups'] as $i=>$x){
          if(isset($codes[$x['code']])||isset($names[self::norm($x['name'])]))continue;
          self::q($db,'INSERT INTO ERP_CODE_GROUP(group_code,group_name,description,category,owner,ref_no,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',[$x['code'],$x['name'],$x['desc'],$x['category'],$x['owner'],$x['ref'],($i+1)*10,isset($x['use'])?$x['use']:'Y',$by,$at,$by,$at]);
          foreach($x['codes'] as $j=>$v)self::q($db,'INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)',[$x['code'],$v['code'],$v['name'],$v['desc'],($j+1)*10,$v['use'],$by,$at,$by,$at]);
        }
        self::patch($db);
        Store::setMeta($db,'dict_seed',$stamp);
      });
    }finally{$db->query("SELECT RELEASE_LOCK('erp_code_fill')")->fetchAll();}
  }
  // 일괄 수정(common_code.json patches): DB마다 한 번만. 바꾸기 전 값이 그대로인 칸만 바꾸고(화면에서 고친 값은 둠), 바꾼 것은 이력에 남김.
  // 적용했다는 표시는 ERP_CODE_LOG에 group_code '_PATCH' 줄로 남김. fill의 잠금·트랜잭션 안에서 부름
  const GCOL=['name'=>'group_name','desc'=>'description','category'=>'category','owner'=>'owner','use'=>'use_yn','sort'=>'sort_order'];
  const CCOL=['code'=>'code','name'=>'code_name','desc'=>'description','use'=>'use_yn','sort'=>'sort_order'];
  static function patch($db){
    $done=array_column(self::q($db,"SELECT action FROM ERP_CODE_LOG WHERE group_code='_PATCH'")->fetchAll(),'action');
    $src=self::source();
    foreach(isset($src['patches'])?$src['patches']:[] as $p){
      if(in_array($p['id'],$done,true))continue;
      $at=gmdate('c');$by=$p['by'];$n=0;
      $one=function($sql,$args)use($db){$r=self::q($db,$sql,$args)->fetch();return $r?self::num($r):null;};
      $getG=function($g)use($one){return $one(self::GROUP.' WHERE group_code=?',[$g]);};
      $getC=function($g,$c)use($one){return $one(self::CODE.' WHERE group_code=? AND code=?',[$g,$c]);};
      $byId=function($id)use($one){return $one(self::CODE.' WHERE code_id=?',[$id]);};
      $log=function($g,$id,$action,$b,$a)use($db,$by,$at){$j=function($r){return json_encode(self::pub($r),JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);};
        self::q($db,'INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)',[$g,$id,$action,$b?$j($b):'',$j($a),'system',$by,$at]);};
      foreach($p['ops'] as $o){
        if($o['op']==='group'){
          $old=$getG($o['group']);if(!$old)continue;
          $f=[];
          foreach($o['set'] as $k=>$ab){
            if((string)$old[$k]!==(string)$ab[0])continue;
            if($k==='name'){$clash=false;foreach(self::q($db,'SELECT group_name FROM ERP_CODE_GROUP WHERE group_code<>?',[$o['group']])->fetchAll() as $x)if(self::norm($x['group_name'])===self::norm($ab[1]))$clash=true;if($clash)continue;}
            $f[$k]=$ab[1];
          }
          if(!$f)continue;
          self::q($db,'UPDATE ERP_CODE_GROUP SET '.implode(',',array_map(function($k){return self::GCOL[$k].'=?';},array_keys($f))).',updated_by=?,updated_at=?,ver=ver+1 WHERE group_code=?',array_merge(array_values($f),[$by,$at,$o['group']]));
          $log($o['group'],null,'그룹 수정',$old,$getG($o['group']));$n++;
        }elseif($o['op']==='code'){
          $old=$getC($o['group'],$o['code']);if(!$old)continue;
          $f=[];
          foreach($o['set'] as $k=>$ab){
            if((string)$old[$k]!==(string)$ab[0])continue;
            if($k==='code'&&$getC($o['group'],$ab[1]))continue;
            $f[$k]=$ab[1];
          }
          if(!$f)continue;
          self::q($db,'UPDATE ERP_CODE SET '.implode(',',array_map(function($k){return self::CCOL[$k].'=?';},array_keys($f))).',updated_by=?,updated_at=?,ver=ver+1 WHERE code_id=?',array_merge(array_values($f),[$by,$at,$old['id']]));
          $log($o['group'],$old['id'],'값 수정',$old,$byId($old['id']));$n++;
        }elseif($o['op']==='add'){
          if(!$getG($o['group']))continue;
          $cs=self::q($db,self::CODE.' WHERE group_code=?',[$o['group']])->fetchAll();$max=0;$dup=false;
          foreach($cs as $c){$max=max($max,(int)$c['sort']);if($c['code']===$o['code']||self::norm($c['name'])===self::norm($o['name']))$dup=true;}
          if($dup)continue;
          self::q($db,'INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)',[$o['group'],$o['code'],$o['name'],$o['desc'],$max+10,$o['use'],$by,$at,$by,$at]);
          $id=(int)$db->lastInsertId();$log($o['group'],$id,'값 추가',null,$byId($id));$n++;
        }
      }
      self::q($db,'INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)',['_PATCH',null,$p['id'],'',json_encode(['by'=>$by,'applied'=>$n],JSON_UNESCAPED_UNICODE),'system',$by,$at]);
    }
  }
  static function num($r){foreach(['id','sort','ver','codeId'] as $k)if(isset($r[$k]))$r[$k]=(int)$r[$k];return $r;}
  static function rows($db){
    return ['groups'=>array_map([self::class,'num'],self::q($db,self::GROUP.' ORDER BY sort_order,group_code')->fetchAll()),
      'codes'=>array_map([self::class,'num'],self::q($db,self::CODE.' ORDER BY group_code,sort_order,code_id')->fetchAll())];
  }
  static function history($db,$group){
    return array_map(function($r){$r=self::num($r);$r['before']=$r['before']===''?null:json_decode($r['before'],true);$r['after']=json_decode($r['after'],true);return $r;},
      self::q($db,'SELECT id,code_id AS codeId,action,before_json AS `before`,after_json AS `after`,by_name AS byName,by_id AS byId,created FROM ERP_CODE_LOG WHERE group_code=? ORDER BY id DESC LIMIT 200',[$group])->fetchAll());
  }
  static function clash($code,$name){
    $n=self::norm($name);
    foreach(self::source()['reserved'] as $r)if(in_array($code,$r['codes'],true)||in_array($n,array_map([self::class,'norm'],$r['names']),true))
      throw new UserError("이미 마스터코드 {$r['no']} {$r['name']}에서 관리하는 항목입니다. 여기서 따로 만들지 않고 마스터코드를 씁니다.");
  }
  static function pub($r){if(!$r)return $r;unset($r['byName'],$r['updated'],$r['ver'],$r['createdBy'],$r['createdAt']);return $r;}
  // 저장 한 건: {op:'group'|'code', isNew, ver, …}. 다른 사람이 먼저 고쳤으면 'stale'을 돌려줌
  static function save($db,$d,$me){
    $s=function($k)use($d){return trim((string)(isset($d[$k])&&!is_array($d[$k])?$d[$k]:''));};
    $t=function($k,$max,$need,$label)use($s){$v=$s($k);$n=mb_strlen($v,'UTF-8');if(($need&&$n===0)||$n>$max)throw new UserError($label.'은(는) '.($need?'1~':'').$max.'자로 입력하세요.');return $v;};
    if(!preg_match('/^\d{1,5}$/D',$s('sort')))throw new UserError('순서는 0~99999 사이 숫자로 입력하세요.');
    $new=['name'=>$t('name',100,true,'이름'),'desc'=>$t('desc',500,false,'설명'),'sort'=>(int)$s('sort'),'use'=>$s('use')==='N'?'N':'Y'];
    $isNew=!empty($d['isNew']);$group=strtoupper($s('group'));$ver=(int)$s('ver');$at=gmdate('c');
    return Store::tx($db,function()use($db,$d,$me,$s,$t,$new,$isNew,$group,$ver,$at){
      $one=function($sql,$args)use($db){$r=self::q($db,$sql,$args)->fetch();return $r?self::num($r):null;};
      $getG=function()use($one,$group){return $one(self::GROUP.' WHERE group_code=? FOR UPDATE',[$group]);};
      $getC=function($id)use($one,$group){return $one(self::CODE.' WHERE code_id=? AND group_code=? FOR UPDATE',[$id,$group]);};
      $log=function($id,$action,$b,$a)use($db,$group,$me,$at){$j=function($r){return json_encode(self::pub($r),JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);};
        self::q($db,'INSERT INTO ERP_CODE_LOG(group_code,code_id,action,before_json,after_json,by_id,by_name,created) VALUES(?,?,?,?,?,?,?,?)',[$group,$id,$action,$b?$j($b):'',$j($a),$me['id'],$me['name'],$at]);};
      $old=$getG();
      if($s('op')==='group'){
        $new['category']=$t('category',20,true,'종류');$new['owner']=$t('owner',20,false,'관리 기능');
        if(!in_array($new['category'],self::CATEGORY,true))throw new UserError('종류를 고르세요.');
        if(!preg_match('/^[A-Z][A-Z0-9_]{1,39}$/D',$group))throw new UserError('그룹 코드는 영문 대문자로 시작하고 대문자·숫자·밑줄(_)로 2~40자입니다.');
        foreach(self::q($db,'SELECT group_code,group_name FROM ERP_CODE_GROUP WHERE group_code<>?',[$group])->fetchAll() as $x)
          if(self::norm($x['group_name'])===self::norm($new['name']))throw new UserError("같은 이름의 그룹이 있습니다: {$x['group_code']} {$x['group_name']}");
        if($isNew){
          if($old)throw new UserError('이미 있는 그룹 코드입니다: '.$group);
          self::clash($group,$new['name']);
          self::q($db,'INSERT INTO ERP_CODE_GROUP(group_code,group_name,description,category,owner,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',[$group,$new['name'],$new['desc'],$new['category'],$new['owner'],$new['sort'],$new['use'],$me['name'],$at,$me['name'],$at]);
          $log(null,'그룹 추가',null,$getG());return 'ok';
        }
        if(!$old)throw new UserError('없는 그룹입니다.');
        if($old['ver']!==$ver)return 'stale';
        if(self::norm($old['name'])!==self::norm($new['name']))self::clash('',$new['name']);
        if(self::pub(array_merge($old,$new))===self::pub($old))return 'ok';
        self::q($db,'UPDATE ERP_CODE_GROUP SET group_name=?,description=?,category=?,owner=?,sort_order=?,use_yn=?,updated_by=?,updated_at=?,ver=ver+1 WHERE group_code=?',[$new['name'],$new['desc'],$new['category'],$new['owner'],$new['sort'],$new['use'],$me['name'],$at,$group]);
        $log(null,'그룹 수정',$old,$getG());return 'ok';
      }
      if($s('op')!=='code')throw new UserError('요청 내용을 확인하세요.');
      if(!$old)throw new UserError('없는 그룹입니다.');
      $new['code']=strtoupper($s('code'));$id=(int)$s('id');
      if(!preg_match('/^[A-Z0-9][A-Z0-9_-]{0,39}$/D',$new['code']))throw new UserError('코드는 영문 대문자·숫자·밑줄(_)·빼기(-)로 1~40자입니다.');
      foreach(self::q($db,'SELECT code,code_name FROM ERP_CODE WHERE group_code=? AND code_id<>?',[$group,$id])->fetchAll() as $x){
        if($x['code']===$new['code'])throw new UserError('이 그룹에 이미 있는 코드입니다: '.$new['code']);
        if(self::norm($x['code_name'])===self::norm($new['name']))throw new UserError("이 그룹에 같은 이름이 있습니다: {$x['code']} {$x['code_name']}");
      }
      if($isNew){
        self::q($db,'INSERT INTO ERP_CODE(group_code,code,code_name,description,sort_order,use_yn,created_by,created_at,updated_by,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)',[$group,$new['code'],$new['name'],$new['desc'],$new['sort'],$new['use'],$me['name'],$at,$me['name'],$at]);
        $n=(int)$db->lastInsertId();$log($n,'값 추가',null,$getC($n));return 'ok';
      }
      $was=$getC($id);if(!$was)throw new UserError('없는 값입니다.');
      if($was['ver']!==$ver)return 'stale';
      if(self::pub(array_merge($was,$new))===self::pub($was))return 'ok';
      self::q($db,'UPDATE ERP_CODE SET code=?,code_name=?,description=?,sort_order=?,use_yn=?,updated_by=?,updated_at=?,ver=ver+1 WHERE code_id=? AND group_code=?',[$new['code'],$new['name'],$new['desc'],$new['sort'],$new['use'],$me['name'],$at,$id,$group]);
      $log($id,'값 수정',$was,$getC($id));return 'ok';
    });
  }
}
