const Model = (()=>{
  const levels=['large','middle','small'], names=['대분류','중분류','소분류'];
  const states=['운영 중','일부','신규'], phases=['1단계 통합','2단계 핵심','3단계 확장'], ways=['','온라인','오프라인','온·오프라인'], devs=['미지정','개발 예정','진행 중','검수','완료'], biz=['국가사업','CX','일반사업'];
  const zones=['경영지원','영업·고객','사업수행','협업·지식','공통 기반'];
  const fields={code:'코드',parent:'상위 코드',zone:'영역',name:'이름',desc:'설명',state:'현재 상태',phase:'권장 단계',way:'교육 방식',group:'적용 사업군',usage:'사업 구분',dev:'개발 상태',assignee:'담당자',note:'비고',source:'현재 처리처'};
  const levelKeys=[['code','name','desc','zone'],['code','parent','name','desc'],['code','parent','name','desc','group','state','phase','way','usage','source','dev','assignee','note']];
  const assert=(ok,msg)=>{if(!ok)throw new Error(msg)};
  function init(seed){return {...structuredClone(seed),log:[],pending:[],rev:0}}
  function validate(s){
    let prev=new Set();
    for(const [i,level] of levels.entries()){
      let seen=new Set(),titles=new Set();
      assert(Array.isArray(s[level])&&s[level].length<=5000,'분류 개수를 확인하세요.');
      for(const r of s[level]){
        assert(r && typeof r==='object'&&Object.keys(r).every(k=>levelKeys[i].includes(k)),'지원하지 않는 속성입니다.');
        for(const k of levelKeys[i])assert(typeof r[k]==='string'&&r[k].length<=({name:90,desc:1500,assignee:80,note:2000,source:500}[k]||140),r.code+'의 '+fields[k]+' 값을 확인하세요.');
        assert([/^[A-Z]{2,5}$/, /^[A-Z]{2,5}-[0-9]{2,4}$/, /^[A-Z]{2,5}-[0-9]{2,4}-[0-9]{2,4}$/][i].test(r.code),'코드 형식을 확인하세요. '+r.code);
        assert(!seen.has(r.code),'중복 코드입니다. '+r.code);seen.add(r.code);
        assert(r.name.trim().length&&r.name===r.name.trim(),'분류명을 입력하세요. '+r.code);
        const key=(r.parent||'')+'|'+r.name.toLowerCase();
        assert(!titles.has(key),'같은 단계에 이미 있는 이름입니다. '+r.name);titles.add(key);
        if(i)assert(prev.has(r.parent),'상위 분류가 없습니다. '+r.code);
        else assert(zones.includes(r.zone),'영역을 확인하세요.');
        if(i===2)assert(states.includes(r.state)&&phases.includes(r.phase)&&ways.includes(r.way)&&devs.includes(r.dev)&&/^[012]{3}$/.test(r.usage),'상태, 단계, 사업 구분 또는 교육 방식을 확인하세요. '+r.code);
      }
      prev=seen;
    }
    return true;
  }
  function changes(old,row){
    return Object.keys(row).filter(k=>!old||old[k]!==row[k]);
  }
  function apply(old,op,user){
    assert(user&&['admin','editor'].includes(user.role),'수정 권한이 없습니다.');
    assert(op&&op.rev===old.rev,'다른 변경이 있습니다. 새로고침 후 다시 시도하세요.');
    let s=structuredClone(old), e={id:old.rev+1,by:user.name,time:new Date().toISOString(),type:op.type};
    const admin=user.role==='admin';
    const found=(k,c)=>levels.includes(k)&&s[k].find(r=>r.code===c);
    const record=(k,row,add)=>{
      assert(levels.includes(k)&&row&&typeof row.code==='string','분류를 확인하세요.');
      const before=found(k,row.code);
      assert(add?!before:!!before,add?'이미 사용 중인 코드입니다.':'수정할 분류가 없습니다.');
      assert(changes(before,row).length,'변경된 내용이 없습니다.');
      if(add)s[k].push(row);else s[k][s[k].indexOf(before)]=row;
      return {level:k,code:row.code,before:before||null,after:row};
    };
    if(op.type==='review'){
      const r=found('small',op.code);
      assert(r&&typeof op.text==='string'&&op.text.trim()&&op.text.length<=1000,'검토 의견을 입력하세요.');
      Object.assign(e,{code:r.code,text:op.text.trim(),title:r.name});
    }else if(op.type==='edit'||op.type==='add'){
      const delta=record(op.level,op.row,op.type==='add');validate(s);
      Object.assign(e,delta);
      const proposal=!admin&&(op.type==='add'||op.level!=='small'||changes(delta.before,op.row).some(k=>!['dev','assignee','note'].includes(k)));
      if(proposal){
        s=structuredClone(old);e.type='proposal';s.pending.push(e.id);
      }
    }else if(op.type==='approve'||op.type==='reject'){
      assert(admin,'관리자만 승인할 수 있습니다.');
      const p=s.log.find(x=>x.id===op.id&&s.pending.includes(x.id));
      assert(p,'이미 처리된 제안입니다.');
      Object.assign(e,{proposal:p.id,code:p.code,title:p.after.name});
      if(op.type==='approve'){
        let data=p.after;
        if(p.before){
          const latest=found(p.level,p.code), keys=changes(p.before,p.after);
          assert(latest&&keys.every(k=>latest[k]===p.before[k]),'제안 이후 같은 항목이 변경됐습니다. 내용을 다시 검토하세요.');
          data={...latest};for(const k of keys)data[k]=p.after[k];
        }
        Object.assign(e,record(p.level,data,!p.before));
      }
      s.pending=s.pending.filter(id=>id!==p.id);
    }else if(op.type==='batch'){
      assert(admin&&Array.isArray(op.rows)&&op.rows.length>0&&op.rows.length<=5000,'일괄 반영 권한 또는 데이터가 없습니다.');
      const used=new Set();
      e.items=op.rows.map(x=>{
        assert(!used.has(x.row.code),'중복 코드입니다. '+x.row.code);used.add(x.row.code);
        return record(x.level,x.row,!found(x.level,x.row.code))
      });
    }else if(op.type==='restore'){
      const p=s.log.find(x=>x.id===op.id);
      assert(admin&&p?.before&&p.type!=='proposal','복원할 수 없는 변경입니다.');
      const current=found(p.level,p.code);
      assert(current&&changes(p.after,current).length===0,'이후에 추가로 수정되었습니다. 최신 변경부터 복원하세요.');
      Object.assign(e,record(p.level,p.before,false));
    }else throw new Error('지원하지 않는 요청입니다.');
    validate(s);s.log.unshift(e);s.rev=e.id;return s;
  }
  return {levels,names,fields,levelKeys,states,phases,ways,devs,biz,zones,init,validate,changes,apply};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Model;
