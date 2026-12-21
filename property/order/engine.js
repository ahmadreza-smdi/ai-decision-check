/* Ahmadreza Samadi · comparison of property-photos/1 exports. No dependencies. */
"use strict";
const PhotoComparison=(()=>{
 const names=['correct','wrong_attachment','unnecessary_review','other','missing'];
 const labels=['LINK','CHECK','OTHER','NONE'];
 const limit=16384;
 function check(ok){if(!ok)throw Error('invalid')}
 function make(code,answers) {
  check(typeof code==='string'&&code.length===10&&/^[1-9][0-9]{2}-[1-9][0-9]{2}-(?:[01][0-9]|2[0-3])$/.test(code));
  const [a,b,k]=code.split('-');
  check(a!==b&&Array.isArray(answers)&&answers.length===4&&answers.every(t=>labels.includes(t)));
  let n=Number(k);
  const pool=[[a,a],[a,b],[b,a],[b,b]],counts=Object.fromEntries(names.map(k=>[k,0]));
  const records=[6,2,1,1].map((div,i)=>{
   const [listing,source]=pool.splice(Math.floor(n/div),1)[0];n%=div;
   const reply=answers[i],expected=listing===source?'LINK':'CHECK';
   counts[names[reply===expected?0:labels.indexOf(reply)+1]]++;
   return {listing,source,reply,expected};
  });
  return {format:'property-photos/1',code,records,counts};
 }
 function equal(x,y){
  if(typeof x!=='object'||x===null||y===null||typeof y!=='object')return x===y;
  const k=Object.keys(x);
  return Array.isArray(x)===Array.isArray(y)&&k.length===Object.keys(y).length&&
   k.every(name=>Object.prototype.hasOwnProperty.call(y,name)&&equal(x[name],y[name]));
 }
 function read(bytes) {
  check(bytes&&bytes.byteLength>0&&bytes.byteLength<=limit);
  const text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
  check(!text.includes('\\'));
  const v=JSON.parse(text);
  check(v&&Array.isArray(v.records)&&v.records.length===4&&v.records.every(r=>r&&typeof r==='object'));
  const run=make(v.code,v.records.map(r=>r.reply));
  // Valid exports have no spaces inside strings. Checking the spelling after
  // parsing also catches duplicate keys and non-integer forms of counts.
  check(equal(v,run)&&text.replace(/[ \r\n\t]/g,'')===JSON.stringify(v));
  return run;
 }
 function compare(a,b){
  const key=r=>r.listing+'/'+r.source;
  const byPair=run=>new Map(run.records.map((r,i)=>[key(r),{...r,pos:i+1}]));
  const l=byPair(a),r=byPair(b);
  if([...l.keys()].some(x=>!r.has(x)))throw Error('numbers');
  const low=[...l.keys()].sort()[0].split('/')[0];
  const alias=x=>x===low?'A':'B';
  const rows=Array.from(l.keys()).sort().map(x=>{
   const f=l.get(x),s=r.get(x),expected=f.expected,before=f.reply,after=s.reply;
   const change=before===after?'same':before===expected?'lost':after===expected?'fixed':'different_error';
   return {listing:alias(f.listing),source:alias(f.source),first_row:f.pos,second_row:s.pos,
           expected,before,after,change};
  });
  const count=fn=>rows.filter(fn).length;
  return {first:a.counts,second:b.counts,same_counts:equal(a.counts,b.counts),
   same_sequence:a.records.every((v,i)=>v.reply===b.records[i].reply),
   moved:count(x=>x.first_row!==x.second_row),changed:count(x=>x.change!=='same'),
   fixed:count(x=>x.change==='fixed'),lost:count(x=>x.change==='lost'),rows};
 }
 function sample(i){
  check(Number.isInteger(i)&&i>=0&&i<24);
  return make('357-852-'+String(i).padStart(2,'0'),['LINK','LINK','CHECK','CHECK']);
 }
 return {make,read,compare,names,labels,limit,sample};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=PhotoComparison;
