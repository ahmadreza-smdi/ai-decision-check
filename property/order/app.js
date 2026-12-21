const pc=PhotoComparison;
const el=id=>document.getElementById(id), all=s=>Array.from(document.querySelectorAll(s));
const put=(parent,tag,txt,cls)=>{const v=document.createElement(tag);if(cls)v.className=cls;if(txt!==undefined)v.textContent=txt;parent.append(v);return v};
const langFromHash=()=>['fa','ar'].includes(location.hash.slice(1))?location.hash.slice(1):'en';
let lang=langFromHash(),index=23,imported=null,error='',serial=0;
const t=k=>translations[lang][k],fmt=n=>new Intl.NumberFormat(lang).format(n);
const data=(type,text)=>'data:'+type+';charset=utf-8,'+encodeURIComponent(text);
const csvrow=values=>values.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(',');
const spelling=r=>r.listing+' / '+r.source;
const label=v=>v==='fixed'?t('repair'):v==='lost'?t('regression'):t(v);
const cols=['case','expected','first','second','change'];
const result=()=>imported||pc.compare(pc.sample(0),pc.sample(index));
function explain(x){
 const reversed=x.changed===4&&x.rows.every(r=>['CHECK','LINK'].includes(r.before)&&['CHECK','LINK'].includes(r.after))&&x.fixed===2&&x.lost===2;
 return [x.same_counts?t('sameTotals'):t('diffTotals'),x.same_sequence?t('sameOrder'):t('diffOrder'),reversed?t('puzzle'):x.changed===0?t('noChange'):''].join(' ').trim();
}
function publishLocalFiles(x){
 const origin=imported?t('local'):t('fiction');
 const state=imported?'local':String(index).padStart(2,'0');
 const heading=imported?t('match'):t('title');

 const counts=pc.names.map(k=>[t(k),x.first[k],x.second[k]]);
 const mdTable=rows=>[rows[0],rows[0].map(()=>'---'),...rows.slice(1)].map(parts=>'| '+parts.join(' | ')+' |').join('\n');
 const cases=x.rows.map(r=>[spelling(r),t(r.expected),t(r.before)+' ('+t('row')+' '+r.first_row+')',t(r.after)+' ('+t('row')+' '+r.second_row+')',label(r.change)]);
 const line=[t('changed')+' '+x.changed+'/4',t('fixed')+' '+x.fixed,t('lost')+' '+x.lost].join(' · ');
 const report=['# '+heading,origin,explain(x),line,mdTable([[t('more'),t('first'),t('second')],...counts]),t('pair'),
  mdTable([cols.map(t),...cases]),t('recheck'),t('privacy'),'## '+t('method'),credit,'<'+source+'>',t('context'),''].join('\n\n');
 const headers=['context','listing','photo_source','first_row','second_row','required','reply_first','reply_second','change','method_credit','scorecard_source'];
 const rows=x.rows.map(r=>[origin,r.listing,r.source,r.first_row,r.second_row,r.expected,r.before,r.after,r.change,credit,source]);
 const prefix='samadi-photo-'+state+'-'+lang;
 el('md').href=data('text/markdown',report);el('md').download=prefix+'.md';
 el('csv').href=data('text/csv','\uFEFF'+[headers,...rows].map(csvrow).join('\r\n')+'\r\n');el('csv').download=prefix+'.csv';
 el('md').textContent=t('report')+' · Markdown';el('csv').textContent=t('rows')+' · CSV';
 el('ris').textContent=t('reference')+' · RIS';el('study').textContent=t('study')+' · CSV';
 el('tagline').textContent=origin+' · '+line;
}
function render(){
 const x=result(),rtl=lang!=='en';document.documentElement.lang=lang;
 document.documentElement.dir=rtl?'rtl':'ltr';document.title=t('title')+' · '+t('name');
 all('[data-t]').forEach(e=>e.textContent=t(e.dataset.t));
 all('[data-lang]').forEach(e=>e.setAttribute('aria-pressed',String(lang===e.dataset.lang)));
 all('[data-i]').forEach(e=>e.setAttribute('aria-pressed',String(Number(e.dataset.i)===index)));
 el('presets').setAttribute('aria-label',t('presets'));
 el('order').value=String(index);el('options').hidden=el('pick').hidden=!!imported;el('reset').hidden=!imported;
 el('notice').textContent=imported?t('local'):t('fiction');
 el('lead').textContent=imported?t('lesson'):t('start');
 el('label').textContent=imported?t('local'):t('demo');
 el('a').textContent=fmt(x.first.correct)+' / '+fmt(4);
 el('b').textContent=fmt(x.second.correct)+' / '+fmt(4);
 el('c').textContent=fmt(x.changed)+' / '+fmt(4);
 el('insight').textContent=explain(x);
 el('balance').textContent=t('fixed')+' '+fmt(x.fixed)+' · '+t('lost')+' '+fmt(x.lost);
 const tally=el('counts');tally.replaceChildren();
 [t('more'),t('first'),t('second')].forEach(k=>put(tally,'b',k));
 pc.names.forEach(k=>{put(tally,'span',t(k));put(tally,'b',fmt(x.first[k]));put(tally,'b',fmt(x.second[k]))});
 const table=el('grid');table.replaceChildren();
 const head=put(table,'div',undefined,'pairrow head');head.setAttribute('role','row');
 for(const k of cols)put(head,'div',t(k)).setAttribute('role','columnheader');
 for(const r of x.rows){
  const row=put(table,'div',undefined,'pairrow');row.setAttribute('role','row');
  const cells=cols.map(k=>{const c=put(row,'div');c.setAttribute('role',k==='case'?'rowheader':'cell');put(c,'span',t(k),'mlabel');return c});
  put(cells[0],'bdi',spelling(r),'identifier').dir='ltr';
  put(cells[1],'span',t(r.expected));
  for(const [i,key,num]of [[2,'before','first_row'],[3,'after','second_row']]){
   const dest=put(cells[i],'div',t(r[key]),'reply');put(dest,'small',t('row')+' '+fmt(r[num]));
  }
  put(cells[4],'span',label(r.change),'badge '+r.change);
 }
 el('error').textContent=error?t(error):'';
 const pending=!imported&&!!(error||el('f1').files.length||el('f2').files.length);
 el('md').hidden=el('csv').hidden=pending;
 if(pending){
  el('md').removeAttribute('href');el('csv').removeAttribute('href');el('tagline').textContent=t('ready');
  el('ris').textContent=t('reference')+' · RIS';el('study').textContent=t('study')+' · CSV';
 }else publishLocalFiles(x);
}
function pendingRead(on){
 el('upload').setAttribute('aria-busy',String(on));
 el('go').disabled=on;
}
function choose(i){
 pendingRead(false);
 serial++;imported=null;error='';index=i;el('f1').value=el('f2').value='';render();
}
function move(){el('label').focus({preventScroll:true});el('board').scrollIntoView({block:'start'})}
for(const b of all('[data-lang]'))b.onclick=()=>{lang=b.dataset.lang;location.hash=lang;render()};
window.addEventListener('hashchange',()=>{lang=langFromHash();render()});
for(let i=0;i<24;i++)el('order').add(new Option('00 → '+String(i).padStart(2,'0'),String(i)));
el('order').onchange=()=>choose(Number(el('order').value));
for(const b of all('[data-i]'))b.onclick=()=>choose(Number(b.dataset.i));
el('reset').onclick=()=>{choose(23);move()};
for(const id of ['f1','f2'])el(id).onchange=()=>{
 pendingRead(false);serial++;error='';imported=null;render()
};
el('go').onclick=async()=>{
 const n=++serial;pendingRead(true);
 try{
  const files=['f1','f2'].map(i=>el(i).files[0]);
  if(files.some(f=>!f||!f.size||f.size>pc.limit))throw Error('invalid');
  const [a,b]=await Promise.all(files.map(async f=>pc.read(await f.arrayBuffer())));
  if(serial!==n)return;
  imported=pc.compare(a,b);error='';render();move()
 }catch(e){
  if(serial!==n)return;
  imported=null;error=e.message==='numbers'?'numbers':'invalid';render()
 }finally{if(serial===n)pendingRead(false)}
};
for(let i=0;i<15;i++)put(document.querySelector('.chart'),'span');
el('credit').textContent=credit;el('url').textContent=source;
el('study').href=data('text/csv',study);el('ris').href=data('application/x-research-info-systems',reference);
render();
