<?php
// core.js(Model)를 PHP로 옮긴 것 — 검사·반영 규칙은 core.js와 똑같이 유지합니다. core.js를 고치면 여기도 고칩니다.
// PHP 7.3 기준(화살표 함수·nullsafe 연산자 안 씀)

class Model {
  const LEVELS=['large','middle','small'];
  const STATES=['운영 중','일부','신규'];
  const PHASES=['1단계 통합','2단계 핵심','3단계 확장'];
  const WAYS=['','온라인','오프라인','온·오프라인'];
  const DEVS=['미지정','개발 예정','진행 중','검수','완료'];
  const ZONES=['경영지원','영업·고객','사업수행','협업·지식','공통 기반'];
  const FIELDS=['code'=>'코드','parent'=>'상위 코드','zone'=>'영역','name'=>'이름','desc'=>'설명','state'=>'현재 상태','phase'=>'권장 단계','way'=>'교육 방식','group'=>'적용 사업군','usage'=>'사업 구분','dev'=>'개발 상태','assignee'=>'담당자','note'=>'비고','source'=>'현재 처리처'];
  const LEVEL_KEYS=[['code','name','desc','zone'],['code','parent','name','desc'],['code','parent','name','desc','group','state','phase','way','usage','source','dev','assignee','note']];
  const MAX=['name'=>90,'desc'=>1500,'assignee'=>80,'note'=>2000,'source'=>500];

  static function assert($ok,$msg){if(!$ok)throw new UserError($msg);}
  static function trim($v){return preg_replace('/^\s+|\s+$/u','',$v);}
  static function isList($a){return is_array($a)&&($a===[]||array_keys($a)===range(0,count($a)-1));}
  static function isRow($r){return is_array($r)&&$r!==[]&&!self::isList($r);}

  static function init($seed){$s=$seed;$s['log']=[];$s['pending']=[];$s['rev']=0;return $s;}

  static function validate($s){
    $codeRe=['/^[A-Z]{2,5}$/D','/^[A-Z]{2,5}-[0-9]{2,4}$/D','/^[A-Z]{2,5}-[0-9]{2,4}-[0-9]{2,4}$/D'];
    $prev=[];
    foreach(self::LEVELS as $i=>$level){
      $seen=[];$titles=[];
      self::assert(isset($s[$level])&&self::isList($s[$level])&&count($s[$level])<=5000,'분류 개수를 확인하세요.');
      foreach($s[$level] as $r){
        self::assert(self::isRow($r)&&count(array_diff(array_keys($r),self::LEVEL_KEYS[$i]))===0,'지원하지 않는 속성입니다.');
        foreach(self::LEVEL_KEYS[$i] as $k){
          $max=isset(self::MAX[$k])?self::MAX[$k]:140;
          self::assert(isset($r[$k])&&is_string($r[$k])&&mb_strlen($r[$k],'UTF-8')<=$max,(isset($r['code'])&&is_string($r['code'])?$r['code']:'').'의 '.self::FIELDS[$k].' 값을 확인하세요.');
        }
        self::assert(preg_match($codeRe[$i],$r['code'])===1,'코드 형식을 확인하세요. '.$r['code']);
        self::assert(!isset($seen[$r['code']]),'중복 코드입니다. '.$r['code']);$seen[$r['code']]=true;
        self::assert(self::trim($r['name'])!==''&&$r['name']===self::trim($r['name']),'분류명을 입력하세요. '.$r['code']);
        $key=(isset($r['parent'])?$r['parent']:'').'|'.mb_strtolower($r['name'],'UTF-8');
        self::assert(!isset($titles[$key]),'같은 단계에 이미 있는 이름입니다. '.$r['name']);$titles[$key]=true;
        if($i)self::assert(isset($prev[$r['parent']]),'상위 분류가 없습니다. '.$r['code']);
        else self::assert(in_array($r['zone'],self::ZONES,true),'영역을 확인하세요.');
        if($i===2)self::assert(in_array($r['state'],self::STATES,true)&&in_array($r['phase'],self::PHASES,true)&&in_array($r['way'],self::WAYS,true)&&in_array($r['dev'],self::DEVS,true)&&preg_match('/^[012]{3}$/D',$r['usage'])===1,'상태, 단계, 사업 구분 또는 교육 방식을 확인하세요. '.$r['code']);
      }
      $prev=$seen;
    }
    return true;
  }

  // row의 속성 중 old와 다른 것(old가 없으면 전부)
  static function changes($old,$row){
    $out=[];
    foreach($row as $k=>$v)if(!$old||!array_key_exists($k,$old)||$old[$k]!==$v)$out[]=$k;
    return $out;
  }

  static function nowIso(){
    $t=microtime(true);
    return gmdate('Y-m-d\TH:i:s',(int)$t).sprintf('.%03dZ',(int)(($t-floor($t))*1000));
  }

  static function apply($old,$op,$user){
    self::assert($user&&in_array($user['role'],['admin','editor'],true),'수정 권한이 없습니다.');
    self::assert(is_array($op)&&isset($op['rev'])&&$op['rev']===$old['rev'],'다른 변경이 있습니다. 새로고침 후 다시 시도하세요.');
    $s=$old;
    $e=['id'=>$old['rev']+1,'by'=>$user['name'],'time'=>self::nowIso(),'type'=>isset($op['type'])?$op['type']:null];
    $admin=$user['role']==='admin';
    // s[k]에서 코드 c의 위치(없으면 -1)
    $find=function(&$s,$k,$c){
      if(!in_array($k,self::LEVELS,true))return -1;
      foreach($s[$k] as $i=>$r)if($r['code']===$c)return $i;
      return -1;
    };
    $record=function(&$s,$k,$row,$add)use($find){
      self::assert(is_string($k)&&in_array($k,self::LEVELS,true)&&self::isRow($row)&&isset($row['code'])&&is_string($row['code']),'분류를 확인하세요.');
      $at=$find($s,$k,$row['code']);$before=$at>=0?$s[$k][$at]:null;
      self::assert($add?$at<0:$at>=0,$add?'이미 사용 중인 코드입니다.':'수정할 분류가 없습니다.');
      self::assert(count(self::changes($before,$row))>0,'변경된 내용이 없습니다.');
      if($add)$s[$k][]=$row;else $s[$k][$at]=$row;
      return ['level'=>$k,'code'=>$row['code'],'before'=>$before,'after'=>$row];
    };
    $type=$e['type'];
    if($type==='review'){
      $at=$find($s,'small',isset($op['code'])?$op['code']:null);
      $text=isset($op['text'])?$op['text']:null;
      self::assert($at>=0&&is_string($text)&&self::trim($text)!==''&&mb_strlen($text,'UTF-8')<=1000,'검토 의견을 입력하세요.');
      $r=$s['small'][$at];
      $e['code']=$r['code'];$e['text']=self::trim($text);$e['title']=$r['name'];
    }elseif($type==='edit'||$type==='add'){
      $delta=$record($s,isset($op['level'])?$op['level']:null,isset($op['row'])?$op['row']:null,$type==='add');self::validate($s);
      $e=array_merge($e,$delta);
      $proposal=false;
      if(!$admin){
        if($type==='add'||$op['level']!=='small')$proposal=true;
        else foreach(self::changes($delta['before'],$op['row']) as $k)if(!in_array($k,['dev','assignee','note'],true))$proposal=true;
      }
      if($proposal){$s=$old;$e['type']='proposal';$s['pending'][]=$e['id'];}
    }elseif($type==='approve'||$type==='reject'){
      self::assert($admin,'관리자만 승인할 수 있습니다.');
      $p=null;
      foreach($s['log'] as $x)if(isset($op['id'])&&$x['id']===$op['id']&&in_array($x['id'],$s['pending'],true)){$p=$x;break;}
      self::assert($p,'이미 처리된 제안입니다.');
      $e['proposal']=$p['id'];$e['code']=$p['code'];$e['title']=$p['after']['name'];
      if($type==='approve'){
        $data=$p['after'];
        if($p['before']){
          $at=$find($s,$p['level'],$p['code']);$latest=$at>=0?$s[$p['level']][$at]:null;
          $keys=self::changes($p['before'],$p['after']);
          $same=(bool)$latest;
          if($latest)foreach($keys as $k)if(!array_key_exists($k,$latest)||!array_key_exists($k,$p['before'])||$latest[$k]!==$p['before'][$k])$same=false;
          self::assert($same,'제안 이후 같은 항목이 변경됐습니다. 내용을 다시 검토하세요.');
          $data=$latest;foreach($keys as $k)$data[$k]=$p['after'][$k];
        }
        $e=array_merge($e,$record($s,$p['level'],$data,!$p['before']));
      }
      $s['pending']=array_values(array_filter($s['pending'],function($id)use($p){return $id!==$p['id'];}));
    }elseif($type==='batch'){
      self::assert($admin&&isset($op['rows'])&&self::isList($op['rows'])&&count($op['rows'])>0&&count($op['rows'])<=5000,'일괄 반영 권한 또는 데이터가 없습니다.');
      $used=[];$items=[];
      foreach($op['rows'] as $x){
        self::assert(is_array($x)&&isset($x['row'])&&is_array($x['row'])&&isset($x['row']['code'])&&is_string($x['row']['code']),'분류를 확인하세요.');
        $c=$x['row']['code'];
        self::assert(!isset($used[$c]),'중복 코드입니다. '.$c);$used[$c]=true;
        $lv=isset($x['level'])?$x['level']:null;
        $items[]=$record($s,$lv,$x['row'],$find($s,$lv,$c)<0);
      }
      $e['items']=$items;
    }elseif($type==='restore'){
      $p=null;
      foreach($s['log'] as $x)if(isset($op['id'])&&$x['id']===$op['id']){$p=$x;break;}
      self::assert($admin&&$p&&!empty($p['before'])&&$p['type']!=='proposal','복원할 수 없는 변경입니다.');
      $at=$find($s,$p['level'],$p['code']);$current=$at>=0?$s[$p['level']][$at]:null;
      $diff=[];if($current)foreach($current as $k=>$v)if(!array_key_exists($k,$p['after'])||$p['after'][$k]!==$v)$diff[]=$k;
      self::assert($current&&count($diff)===0,'이후에 추가로 수정되었습니다. 최신 변경부터 복원하세요.');
      $e=array_merge($e,$record($s,$p['level'],$p['before'],false));
    }else throw new UserError('지원하지 않는 요청입니다.');
    self::validate($s);
    array_unshift($s['log'],$e);$s['rev']=$e['id'];
    return $s;
  }
}

// 사용자에게 그대로 보여 줄 오류
class UserError extends Exception {}
