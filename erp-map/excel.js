const Sheets=(()=>{
 const enc=new TextEncoder(),dec=new TextDecoder(),xml=s=>String(s??'').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 const columns=['코드','영역','대분류','중분류','세분류','설명','적용 사업군','현재 상태','지금 처리하는 곳','권장 단계','비고','국가사업','CX','일반사업','교육 방식','개발 상태','담당자','상위 코드'];
 function crc(bytes){let c=-1;for(let b of bytes){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^(c&1?0xedb88320:0)}return (c^-1)>>>0}
 function pack(files){
 const chunks=[],dir=[];let off=0,total=0;
 const mk=n=>new DataView(new ArrayBuffer(n));
 for(const [name,text] of Object.entries(files)){
  const file=enc.encode(name),data=enc.encode(text),sum=crc(data);
  const h=mk(30);h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(12,33,true);
  h.setUint32(14,sum,true);h.setUint32(18,data.length,true);h.setUint32(22,data.length,true);h.setUint16(26,file.length,true);
  const d=mk(46);d.setUint32(0,0x02014b50,true);d.setUint16(4,20,true);new Uint8Array(d.buffer,6,26).set(new Uint8Array(h.buffer,4,26));d.setUint32(42,off,true);
  chunks.push(h.buffer,file,data);dir.push(d.buffer,file);off+=30+file.length+data.length;total+=46+file.length;
 }
 const end=mk(22);end.setUint32(0,0x06054b50,true);end.setUint16(8,dir.length/2,true);end.setUint16(10,dir.length/2,true);end.setUint32(12,total,true);end.setUint32(16,off,true);
 return new Blob([...chunks,...dir,end.buffer])
 }
 const base='http://schemas.openxmlformats.org/',ss=base+'spreadsheetml/2006/main',rel=base+'officeDocument/2006/relationships',pRel=base+'package/2006/relationships';
 const STYLE=`<styleSheet xmlns="${ss}"><fonts count="2"><font><sz val="10"/><name val="맑은 고딕"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="맑은 고딕"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF193951"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf fontId="0" fillId="0" borderId="0" numFmtId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf><xf fontId="1" fillId="2" borderId="0" numFmtId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`;
 function write(db,rows){
 const B=Object.fromEntries(db.large.map(x=>[x.code,x])),M=Object.fromEntries(db.middle.map(x=>[x.code,x]));
 const list=rows.map(r=>{const m=M[r.parent],b=B[m.parent];return [r.code,b.zone,b.name,m.name,r.name,r.desc,r.group,r.state,r.source,r.phase,r.note,...[...r.usage].map(v=>['','○','●'][+v]),r.way,r.dev,r.assignee,m.code]});
 const data=[columns,...list],width=[16,14,26,31,35,64,25,15,42,18,38,14,12,14,18,15,18,16];
 const sheet=`<worksheet xmlns="${ss}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" xSplit="1" topLeftCell="B2" activePane="bottomRight" state="frozen"/></sheetView></sheetViews><cols>${width.map((w,i)=>`<col min="${i+1}" max="${i+1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>${data.map((row,i)=>`<row r="${i+1}" ht="${i?34:25}" customHeight="1">${row.map((v,j)=>`<c r="${String.fromCharCode(j+65)}${i+1}" s="${i?0:1}" t="inlineStr"><is><t xml:space="preserve">${xml(v)}</t></is></c>`).join('')}</row>`).join('')}</sheetData><autoFilter ref="A1:R${data.length}"/></worksheet>`;
 const f='application/vnd.openxmlformats-officedocument.spreadsheetml.';
 return pack({
 '[Content_Types].xml':`<Types xmlns="${base}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${f}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="${f}styles+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${f}worksheet+xml"/></Types>`,
 '_rels/.rels':`<Relationships xmlns="${pRel}"><Relationship Id="rId1" Type="${rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>`,
 'xl/workbook.xml':`<workbook xmlns="${ss}" xmlns:r="${rel}"><sheets><sheet name="전체 분류표" sheetId="1" r:id="rId1"/></sheets></workbook>`,
 'xl/_rels/workbook.xml.rels':`<Relationships xmlns="${pRel}"><Relationship Id="rId1" Type="${rel}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${rel}/styles" Target="styles.xml"/></Relationships>`,
 'xl/styles.xml':STYLE,
 'xl/worksheets/sheet1.xml':sheet})
 }
 // 시트 여러 개: [{name, columns, rows, width}] → xlsx. 값은 모두 글자로 넣음(은행 코드 002처럼 앞자리 0이 살아 있게)
 function book(sheets){
 const col=n=>{let s='';for(n++;n;n=(n-1)/26|0)s=String.fromCharCode(65+(n-1)%26)+s;return s};
 const one=t=>{const data=[t.columns,...t.rows],last=col(t.columns.length-1);
  return `<worksheet xmlns="${ss}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${t.width.map((w,i)=>`<col min="${i+1}" max="${i+1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>${data.map((row,i)=>`<row r="${i+1}">${row.map((v,j)=>`<c r="${col(j)}${i+1}" s="${i?0:1}" t="inlineStr"><is><t xml:space="preserve">${xml(v)}</t></is></c>`).join('')}</row>`).join('')}</sheetData><autoFilter ref="A1:${last}${data.length}"/></worksheet>`};
 const f='application/vnd.openxmlformats-officedocument.spreadsheetml.',n=sheets.map((_,i)=>i+1);
 return pack({
 '[Content_Types].xml':`<Types xmlns="${base}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${f}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="${f}styles+xml"/>${n.map(i=>`<Override PartName="/xl/worksheets/sheet${i}.xml" ContentType="${f}worksheet+xml"/>`).join('')}</Types>`,
 '_rels/.rels':`<Relationships xmlns="${pRel}"><Relationship Id="rId1" Type="${rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>`,
 'xl/workbook.xml':`<workbook xmlns="${ss}" xmlns:r="${rel}"><sheets>${sheets.map((t,i)=>`<sheet name="${xml(t.name)}" sheetId="${i+1}" r:id="rId${i+1}"/>`).join('')}</sheets></workbook>`,
 'xl/_rels/workbook.xml.rels':`<Relationships xmlns="${pRel}">${n.map(i=>`<Relationship Id="rId${i}" Type="${rel}/worksheet" Target="worksheets/sheet${i}.xml"/>`).join('')}<Relationship Id="rId${n.length+1}" Type="${rel}/styles" Target="styles.xml"/></Relationships>`,
 'xl/styles.xml':STYLE,
 ...Object.fromEntries(sheets.map((t,i)=>[`xl/worksheets/sheet${i+1}.xml`,one(t)]))})
 }
 async function read(buf,db){
 const v=new DataView(buf),uint=i=>v.getUint32(i,true),short=i=>v.getUint16(i,true),bytes=(i,n)=>new Uint8Array(buf,i,n);
 let end=buf.byteLength-22;while(end>0&&uint(end)!==0x06054b50)end--;
 if(!end)throw Error('엑셀 파일을 읽지 못했습니다.');
 const files=new Map();let off=uint(end+16);
 for(let j=0;j<short(end+10);j++){
   const name=dec.decode(bytes(off+46,short(off+28))),p=uint(off+42);
   const start=p+30+short(p+26)+short(p+28);
   files.set(name,{start,method:short(off+10),size:uint(off+20),out:uint(off+24)});
   off+=46+short(off+28)+short(off+30)+short(off+32)
 }
 async function parse(name){
   const f=files.get(name);if(!f||f.out>24000000)throw Error('지원하지 않는 파일 구성입니다.');
   let data=bytes(f.start,f.size);
   if(f.method===8){
     const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),res=[];let total=0;
     while(true){const {value,done}=await stream.read();if(done)break;total+=value.length;if(total>24000000){await stream.cancel();throw Error('시트 용량이 너무 큽니다.')}res.push(value)}
     data=await new Blob(res).arrayBuffer()
   }
   const text=dec.decode(data);if(text.includes('<!DOCTYPE'))throw Error('읽을 수 없는 문서입니다.');
   return new DOMParser().parseFromString(text,'application/xml')
 }
 const tags=(node,t)=>[...node.getElementsByTagNameNS('*',t)];
 const wb=await parse('xl/workbook.xml'),sh=tags(wb,'sheet').find(x=>x.getAttribute('name')==='전체 분류표');
 if(!sh)throw Error('전체 분류표 시트가 필요합니다.');
 const relation=tags(await parse('xl/_rels/workbook.xml.rels'),'Relationship').find(r=>r.getAttribute('Id')===sh.getAttributeNS(rel,'id'));
 const file=new URL(relation.getAttribute('Target'),'https://example.invalid/xl/workbook.xml').pathname.slice(1);
 const strings=files.has('xl/sharedStrings.xml')?tags(await parse('xl/sharedStrings.xml'),'si').map(el=>el.textContent):[];
 const table=tags(await parse(file),'row').map(el=>{
   const row=[];for(const c of tags(el,'c')){
     const col=c.getAttribute('r').match(/^[A-Z]+/)[0];if(col.length>1)continue;
     const raw=tags(c,'v')[0]?.textContent||'',type=c.getAttribute('t');
     row[col.charCodeAt(0)-65]=(type==='s'?strings[+raw]:type==='inlineStr'?tags(c,'is')[0]?.textContent:raw)||''
   }return row
 });
 const top=table.findIndex(r=>r[0]==='코드'&&r[4]==='세분류');
 if(top<0||columns.slice(0,15).some((v,i)=>v!==table[top][i]))throw Error('전체 분류표의 열 순서를 확인하세요.');
 const result=structuredClone(db),byCode=Object.fromEntries(result.small.map(r=>[r.code,r])),seen=new Set();
 for(const a of table.slice(top+1)){
   if(!a[0])continue;const id=a[0].trim();
   if(seen.has(id))throw Error('중복 코드 '+id);seen.add(id);
   const old=byCode[id],k=a[17]||old?.parent||id.slice(0,id.lastIndexOf('-'));
   const m=db.middle.find(x=>x.code===k),b=db.large.find(x=>x.code===m?.parent);
   if(!m||!b||m.name!==a[3]||b.name!==a[2]||b.zone!==a[1])throw Error(id+' 상위 분류를 확인하세요. 대·중분류 구조는 지도에서 먼저 편집하세요.');
   const row={code:id,parent:k,name:a[4]?.trim(),desc:a[5]||'',group:a[6]||'',state:a[7],source:a[8]||'',phase:a[9],note:a[10]||'',usage:[11,12,13].map(i=>['','○','●'].indexOf(a[i]||'')).join(''),way:a[14]||'',dev:a[15]||old?.dev||'미지정',assignee:table[top][16]==='담당자'?a[16]||'':old?.assignee||''};
   if(old)Object.assign(old,row);else result.small.push(row)
 }
 return result
 }
 return {read,write,book}
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Sheets;
