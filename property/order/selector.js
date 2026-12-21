/* Ahmadreza Samadi · A retest for property photo matching · 1.0.0 */
"use strict";
function arrangements(pool) {
  if (!pool.length) return [[]];
  return pool.flatMap((v,i)=>arrangements(pool.filter((_,j)=>i!==j)).map(row=>[v,...row]));
}
const orders=arrangements(["AA","AB","BA","BB"]);
function fit(cases,k) {
  let right=0;
  const map={};
  for(const x of ["A","B"]){
    const g=cases.filter(c=>k===2||c[k]===x);
    const yes=g.filter(c=>c[0]===c[1]).length;
    map[x]=yes*2>=g.length;
    right+=Math.max(yes,g.length-yes);
    if(k===2)break;
  }
  return {right,k,map};
}
function counts(indices) {
  const scores=[0,0,0,0];
  const details=[0,1,2,3].map(i=>{
    const cases=indices.map(j=>orders[j][i]);
    const rules=[2,0,1].map(k=>fit(cases,k));
    const best=rules[1].right>=rules[2].right?rules[1]:rules[2];
    [...rules,best].forEach((r,k)=>scores[k]+=r.right);
    const picks=cases.map(c=>best.map[c[best.k]]);
    return {cases,field:best.k,picks};
  });
  return {indices,scores,details};
}
function plan(start,mode) {
  const reverse=orders.findIndex(t=>t.join("")===orders[start].slice().reverse().join(""));
  const candidates=orders.map((_,i)=>i).filter(i=>i!==start);
  function ceiling(i) {
    const s=counts([start,i]).scores;
    return Math.max(s[1],s[2]);
  }
  const low=Math.min(...candidates.map(ceiling));
  const choices=candidates.filter(i=>ceiling(i)===low);
  if(choices.length!==2)throw Error("Unexpected number of orders");
  return counts(mode===0?[start,reverse]:mode===1?[start,choices[0]]:[start,...choices]);
}
if(typeof module!=="undefined"&&module.exports)module.exports={orders,counts,plan};
if(typeof document!=="undefined"){
  const data=/*CONTENT*/null;
  const id=k=>document.getElementById(k);
  const make=(tag,text,cls)=>{
    const node=document.createElement(tag);
    if(text!==undefined)node.textContent=text;
    if(cls)node.className=cls;
    return node;
  };
  let lang=["en","fa","ar"].includes(location.hash.slice(1))?location.hash.slice(1):"en", mode=1;
  const fmt=i=>new Intl.NumberFormat({en:"en",fa:"fa",ar:"ar-EG"}[lang]).format(i);
  const key=i=>"357-852-"+String(i).padStart(2,"0");
  const label=k=>data[lang][k];
  const languages=[...document.querySelectorAll("[data-lang]")];
  const buttons=[...document.querySelectorAll("[data-mode]")];
  const scores=[...document.querySelectorAll(".score output")];
  const pair=c=>[...c].map(x=>x==="A"?"357":"852").join(" / ");
  function render(){
    const {indices,scores:values,details}=plan(Number(id("start").value),mode);
    const total=4*indices.length;
    document.documentElement.lang=lang;
    document.documentElement.dir=lang==="en"?"ltr":"rtl";
    document.title=label("title")+" · "+label("author");
    id("by").href=label("bio");
    id("reference").href=label("guide");
    id("by").textContent=label("author");
    for(const n of document.querySelectorAll("[data-label]"))n.textContent=label(n.dataset.label);
    languages.forEach(b=>b.setAttribute("aria-pressed",String(b.lang===lang)));
    buttons.forEach((b,i)=>b.setAttribute("aria-pressed",String(i===mode)));
    const fraction=n=>fmt(n)+" / "+fmt(total);
    scores.forEach((s,i)=>s.textContent=fraction(values[i]));
    id("story").textContent=label(mode===2?"third":mode===1?"second":values[0]===8?"repeat":"reverse");
    id("codes").replaceChildren(...indices.map(j=>make("bdi",key(j))));
    id("summary").textContent=label("ceiling")+" · "+fraction(values[3]);
    const rows=details.map(({cases,field,picks},i)=>{
      const row=make("section");
      const h=make("h3",label("row")+" "+fmt(i+1)+" · "+label(field?"source":"listing"));
      row.append(h);
      cases.forEach((c,j)=>{
        const good=picks[j]===(c[0]===c[1]);
        const cell=make("div",undefined,good?"case":"case error");
        const code=make("bdi",key(indices[j]));
        code.dir="ltr";
        const ids=make("bdi",pair(c));
        ids.dir="ltr";
        cell.append(code,ids,make("span",label(picks[j]?"link":"check")),make("strong",label(good?"right":"wrong")));
        row.append(cell);
      });
      return row;
    });
    id("decisions").replaceChildren(...rows);
  }
  orders.forEach((_,i)=>id("start").add(new Option(key(i),String(i))));
  id("start").onchange=render;
  languages.forEach(b=>b.onclick=()=>{lang=b.lang;render()});
  buttons.forEach((b,i)=>b.onclick=()=>{mode=i;render()});
  render();
}
