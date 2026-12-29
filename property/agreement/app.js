const $=id=>document.getElementById(id);
const set=(id,text)=>{$(id).textContent=text};
const each=(selector,fn)=>document.querySelectorAll(selector).forEach(fn);
const langs=['en','fa','ar'], sets=[[0,1,2,3],[0,1],[2,3]];
let ui, words, group, corpus, decisions;
function sentence(t,fields) {
  return t.replace(/\{(\w+)\}/g,(_,name)=>'\u2066'+fields[name]+'\u2069');
}
function number(n){return n.toLocaleString(ui,{useGrouping:false})}
function hide(problem=false){
  $('error').hidden=!problem;
  set('error',problem?words.invalid:'');
  $('n').setAttribute('aria-invalid',String(problem));
  $('out').hidden=true;
}
function show(){
  const raw=$('n').value.trim().replace(/[۰-۹٠-٩]/g,c=>String(c.charCodeAt(0)%16));
  if(!/^[1-9][0-9]{2}$/.test(raw)){hide(true);return}
  const n=Number(raw), {state,pick}=decisions[n-100];
  hide();
  $('out').hidden=false;
  $('intel').dataset.result=state;
  set('story',words[state]);
  set('id',raw);
  reviewBatch();
  set('choice',state==='split'?words.different:pick);
  set('reason',sentence(words[{right:'keep',wrong:'stop',split:'wait'}[state]],{n,p:pick,k:number(group.length)}));
  $('lines').replaceChildren();
  for(const key of group){
    const [top,lo,hi]=data[corpus][n-100][key];
    const row=$('lines').insertRow(), name=document.createElement('th');
    name.scope='row';name.dir=corpus==='en'?'ltr':'rtl';name.lang=corpus;
    name.textContent=labels[corpus][key].replace('{}',raw);
    row.append(name);
    for(const text of [top,lo===hi?number(lo):number(lo)+'–'+number(hi)]){
      const cell=row.insertCell(), b=document.createElement('bdi');b.dir='ltr';b.textContent=text;cell.append(b);
    }
  }
}
function example(type){
  const first=decisions.findIndex(d=>d.state===type);
  $('n').value=String(100+first);
  show();
}
function update(){
  group=sets[$('rule').selectedIndex];
  corpus=langs[$('search').selectedIndex];
  let right=0,wrong=0,alone=0;
  decisions=data[corpus].map((row,i)=>{
    const pick=row[group[0]][0], good=pick===i+100;
    const state=group.some(k=>row[k][0]!==pick)?'split':good?'right':'wrong';
    if(good)alone++;
    if(state==='right')right++;
    if(state==='wrong')wrong++;
    return {pick,state};
  });
  const held=900-right-wrong;
  set('numR',number(right));set('numW',number(wrong));set('numH',number(held));
  $('right').style.width=right/9+'%';$('wrong').style.width=wrong/9+'%';
  set('count',sentence(words.count,{a:number(right+wrong),w:number(wrong),h:number(held)}));
  set('comparison',sentence(words.versus,{r:number(alone),e:number(900-alone),x:number(alone-right),y:number(900-alone-wrong)}));
  example('wrong');
}
function language(lang){
  ui=lang;words=copy[lang];
  document.documentElement.lang=lang;
  document.documentElement.dir=ui==='en'?'ltr':'rtl';
  document.title=words.title+' · '+words.name;
  each('[data-i]',el=>el.textContent=words[el.dataset.i]);
  each('[data-lang]',el=>el.setAttribute('aria-pressed',String(el.dataset.lang===lang)));
  each('[data-type]',(el,i)=>el.textContent=words.tabs[i]);
  words.detail.forEach((v,i)=>set('t'+i,v));
  const path='https://a-samadi.com/'+(ui==='en'?'':ui+'/');
  $('author').href=path+'about.html';
  $('study').href=path+'studies/ai-property-id-search/';
  $('ranks').href='https://github.com/ahmadreza-smdi/ai-decision-check/blob/listing-agreement-v1.0.0/property/agreement/'+({en:'README.md',fa:'README.fa.md',ar:'README.ar.md'})[ui];
  set('study',words.links[0]);set('ranks',words.links[1]);
  const index=Math.max(0,$('rule').selectedIndex);
  $('search').replaceChildren(...words.names.map((n,i)=>new Option(n,langs[i])));
  $('rule').replaceChildren(...words.groups.map((n,i)=>new Option(n,String(i))));
  $('search').value=ui;$('rule').selectedIndex=index;
  update();
}
each('[data-lang]',b=>b.onclick=()=>language(b.dataset.lang));
each('[data-type]',b=>b.onclick=()=>example(b.dataset.type));
$('rule').onchange=$('search').onchange=update;
$('n').oninput=()=>hide();
$('form').onsubmit=event=>{event.preventDefault();show()};
function reviewBatch() {
  const size=Number($('batch').value);
  const claims=new Map(), slots=[];
  decisions.forEach(({pick,state},i)=>{
    if (state==='split') return;
    const k=Math.floor(i/size)+'/'+pick;
    if (!claims.has(k)) claims.set(k,[]);
    const cluster=claims.get(k);
    cluster.push(100+i);
    slots[i]=cluster;
  });
  let extra=0, caught=0, left=0, kept=0, firstError=null;
  decisions.forEach(({state},i)=>{
    if (state==='split') return;
    if (slots[i].length>1) {
      extra++;
      if (state==='wrong') caught++;
    } else {
      kept++;
      if (state==='wrong') {
        left++;
        if (firstError===null) firstError=100+i;
      }
    }
  });
  const selected=Number($('id').textContent)-100;
  const group=slots[selected]||[];
  const line=group.length>1 ? words.hold : group.length ? words.lone : words.unresolved;
  set('status',sentence(line,{p:decisions[selected].pick,n:number(group.length)}));
  $('list').hidden=group.length<2;
  set('list',group.length>1 ? group.join(' · ') : '');
  set('notes',sentence(words.breakdown,{e:number(extra),c:number(caught),r:number(extra-caught)}));
  set('overall',sentence(words.outcome,{a:number(kept),w:number(left),h:number(900-kept)}));
  $('next').hidden=firstError===null;
  $('next').onclick=()=>{
    if (firstError===null) return;
    $('n').value=String(firstError);
    show();
    $('story').focus();
  };
}
$('batch').onchange=reviewBatch;

language('en');
$('app').hidden=false;
