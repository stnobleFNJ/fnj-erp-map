// 검토의견 판단 — 의견 내용을 읽어 결정마다 검토가 끝났는지 정함. '검토의견 입력'(app.js)과 '정책 결정대장'(design.html)이 이 파일을 함께 씀
// 검토 완료: 답이 나와 더 물을 것이 없음. 확정(정할 사람이 결정함)과는 다름 / 검토 중: 노무사·내부 검토, 질문, 조건이 남음
const Review=(()=>{
 const NEED=/(검토|확인|논의|협의|문의|상의|결정|조율|회신)[^.\n]{0,10}?(필요(?!\s*(없|하지))|요망|예정|요청|해야|중(?=[\s.,)]|$|이|입))/,DONE=/(검토|확인|회신)\s*(완료|마침|끝남|끝냄)(?!\s*(되면|하면|후|전|예정|되지|하지|필요|안))/;
 // 의견 하나에 남은 일의 갈래. 남은 것이 없으면 ''
 function left(r){
  const t=String(r.opinion||'');if(DONE.test(t)&&!NEED.test(t))return '';
  const wait=/(검토|확인|회신|답변?)[^.\n]{0,6}(완료\s*)?(되면|하면|받으면|나오면|후에|후\s|전까지|안\s*됨|되지\s*않|하지\s*않|않음|못\s*함)/.test(t);   // '검토 완료되면 정함'은 아직 안 끝난 것
  if(NEED.test(t)||wait||r.choice==='추가 확인 필요')return /노무사|노무\s*(검토|확인)/.test(t)?'노무사 확인':/내부/.test(t)?'내부 검토':'추가 확인';
  if(/[?？]|까요|인가요|나요(?=\s|$)|무슨 의미/.test(t))return '질문에 답하기';
  if(/그렇지\s*않으면|아니라면|여부에\s*따라|경우에\s*따라/.test(t))return '조건 정하기';
  return /미정|보류|추후|모르겠/.test(t)?'추가 확인':''
 }
 // list: 그 결정의 의견(순서 상관없음), marks: 사람이 바꾼 판단. 새 의견이 오면 사람이 바꾼 판단은 풀리고 다시 읽음
 function judge(list,marks=[]){
  const all=[...list].sort((a,b)=>a.id-b.id);if(!all.length)return {s:'',left:[],kinds:[]};
  const last=all[all.length-1].id,mark=marks.reduce((a,m)=>!a||m.id>a.id?m:a,null);
  // '검토 완료'라고 적은 의견이 있으면 그 앞의 의견은 답을 받은 것으로 봄
  let from=0;all.forEach((r,i)=>{if(DONE.test(r.opinion)&&!left(r))from=i});
  // 같은 사람이 다시 쓴 의견은 마지막 것만 봄
  const now=[...new Map(all.slice(from).map(r=>[r.byId,r])).values()],rest=now.map(r=>({r,kind:left(r)})).filter(x=>x.kind);
  if(!rest.length&&now.some(r=>r.choice==='다른 안')&&now.some(r=>r.choice!=='다른 안'))rest.push({r:now.find(r=>r.choice==='다른 안'),kind:'의견이 갈림'});
  const out={left:rest,kinds:[...new Set(rest.map(x=>x.kind))],last};
  if(mark&&mark.state&&mark.last>=last)return {...out,s:mark.state,mark,...(mark.state==='완료'?{left:[],kinds:[]}:out.kinds.length?{}:{kinds:['추가 확인']})};
  return {...out,s:rest.length?'진행':'완료'}
 }
 // 화면에 보일 상태: 문서에서 확정·보류·바뀜이면 그대로, 의견이 있으면 판단, 없으면 문서 상태
 const state=(doc,j)=>/^(확정|보류|바뀜)/.test(doc)||!j.s?doc:j.s==='완료'?'검토 완료':'검토 중';
 return {judge,left,state}
})();
if(typeof module!=='undefined')module.exports=Review;
