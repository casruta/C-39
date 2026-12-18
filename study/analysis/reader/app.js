"use strict";
const {docs,tables}=JSON.parse(document.querySelector("#payload").textContent);
const main=document.querySelector("#main");
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const join=(a,fn)=>a.map(fn).join("");
const norm=x=>String(x??"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const match=(obj,q)=>{const s=norm(Object.values(obj).join(" "));return norm(q).split(/\s+/).every(k=>s.includes(k))};
const count=n=>n.toLocaleString("en-CA");
const id=k=>document.getElementById(k);
const entries=t=>tables["results/cases/"+t+".csv"];
const projects=entries("cases"), sources=entries("sources");
const index=(a,k)=>Object.fromEntries(a.map(x=>[x[k],x]));
const evid=index(sources,"source_id"), project=index(projects,"project_id");
const grades=index(tables["results/review/actions.csv"],"record_id");
const awards=index(tables["results/auc/awards-by-file.csv"],"initial_file");
const link=(url,text)=>'<a href="'+esc(url)+'">'+esc(text)+'</a>';
const web=(url,title)=>/^https:\/\//.test(url)?'<a target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(title)+' ↗</a>':esc(title);
const refs=s=>join((s||"").split("|").filter(Boolean),e=>evid[e]?'<a class="cite" href="#source/'+esc(e)+'">'+esc(e)+'</a>':esc(e)+" ");
const fmt=s=>s.replace(/_/g," ").replace(/^./,c=>c.toUpperCase());
const item=(k,v)=>v?'<dt>'+esc(k)+'</dt><dd>'+v+'</dd>':"";
const dl=(obj,keys)=>'<dl>'+join(keys,k=>item(fmt(k),esc(obj[k])))+'</dl>';
const title=(section,h,body="")=>'<div class="kicker">'+esc(section)+'</div><h1>'+esc(h)+'</h1>'+(body?'<p class="lead">'+esc(body)+'</p>':"");
const searchBox=placeholder=>'<label class="grow">Search<input type="search" id="query" placeholder="'+esc(placeholder)+'" autocomplete="off"></label>';
const select=(name,label,values)=>'<label>'+esc(label)+'<select id="'+name+'"><option value="">All</option>'+join([...new Set(values)].filter(Boolean).sort(),x=>'<option>'+esc(x)+'</option>')+'</select></label>';
const listing='<div class="small" role="status" id="status"></div><div id="list"></div><div id="more"></div>';
const ctrl=content=>'<div class="control">'+content+'</div>'+listing;
const back=(path,label)=>'<a class="return" href="'+esc(path)+'">← '+esc(label)+'</a>';
const see=(path,label)=>'<a class="item" href="'+esc(path)+'">'+esc(label)+'</a>';
const pathOf=(p)=>"#read/research/cases/"+p.chapter+".md";
const cache=new Map();
function filter(rows,fields,render,step=45,filterFn=null){
 const state=cache.get(location.hash)||{};
 for(const key of fields){if(state[key]!==undefined)id(key).value=state[key]}
 let limit=state.limit||step;
 function paint(){
  const f=Object.fromEntries(fields.map(x=>[x,id(x).value]));
  const results=rows.filter(r=>match(r,f.query||"")&&(filterFn?filterFn(r,f):fields.every(k=>k==="query"||!f[k]||r[k]===f[k])));
  cache.set(location.hash,{...f,limit});
  id("status").textContent=count(results.length)+" of "+count(rows.length)+" results"+(results.length>limit?" · Showing the first "+count(limit):"");
  id("list").innerHTML=results.length?render(results.slice(0,limit)):'<p class="summary">No match in this collection. Try fewer words or clear a filter.</p>';
  id("more").innerHTML=results.length>limit?'<button id="next">Show '+count(Math.min(step,results.length-limit))+' more</button>':"";
  if(id("next"))id("next").onclick=()=>{limit+=step;paint()};
 }
 fields.forEach(k=>id(k).addEventListener("input",()=>{limit=step;paint()}));paint()
}
function doc(key,anchor){
 if(!Object.hasOwn(docs,key))return missing();
 const root=key==="README.md";
 main.innerHTML='<div class="split"><aside class="side" aria-label="On this page"><div class="kicker label">In this section</div><div id="steps" style="display:contents"></div></aside><article><div class="kicker">'+(root?'Canadian research pilot &nbsp; / &nbsp; December 2026':'<a href="#read/README.md">Research report</a> &nbsp; / &nbsp; Supporting analysis')+'</div>'+docs[key]+'</article></div>';
 const links=[...main.querySelectorAll("article h2, article h3")].filter(h=>h.id).slice(0,38);
 id("steps").innerHTML=join(links,h=>'<a class="'+(h.tagName==="H3"?"sub":"")+'" href="#read/'+esc(key)+'~'+esc(h.id)+'">'+esc(h.textContent)+'</a>')+'<hr><a href="#read/research/cases/README.md">Project index ↗</a><a href="#read/research/inventories.md">Inventories ↗</a><a href="#read/research/alberta-decisions.md">Alberta decisions ↗</a><a href="#read/research/economics.md">Economics ↗</a><a href="#read/research/policy.md">Bill C-39 ↗</a>';
 if(anchor){const h=id(anchor);if(h)h.scrollIntoView({block:"start"})}
}
function files(){
 main.innerHTML=title("Casebook · 27 project files","Follow a project","The original 17 files were selected from disputes. The ten other files test different explanations. Search by project, sponsor, code, province or industry.")+ctrl(searchBox("Try pipeline, Ontario, Teck or SAG")+select("selection","How selected",projects.map(x=>x.selection))+select("case_status","Outcome of the version",projects.map(x=>x.case_status)));
 filter(projects,["query","selection","case_status"],rows=>'<div class="grid">'+join(rows,p=>'<a class="tile" href="#project/'+p.project_id+'"><div class="id">'+p.project_id+' · '+esc(p.province.replace(/\|/g," · "))+'</div><h3>'+esc(p.short_name)+'</h3><p>'+esc(p.summary)+'</p><div class="small">'+esc(p.sector)+' &nbsp; / &nbsp; '+esc(p.case_status)+' →</div></a>')+'</div>')
}
function card(summary,body,open=false){return '<details class="card"'+(open?' open':'')+'><summary>'+summary+'</summary>'+body+'</details>'}
function projectPage(key,tab){
 if(!Object.hasOwn(project,key))return missing();
 const p=project[key], types=["events","actions","measures","searches"];
 if(!types.includes(tab))tab="events";
 const sets=Object.fromEntries(types.map(t=>[t,entries(t).filter(r=>r.project_id===key)]));
 const data=sets[tab].sort((a,b)=>(a.date||a.as_of||"").localeCompare(b.date||b.as_of||""));
 const filters={actions:["actor_class","stance","administration"],events:["axis","administration"],measures:["unit"],searches:[]}[tab];
 main.innerHTML=back("#files","All projects")+title(key+" · "+p.sector+" · "+p.province.replace(/\|/g," / "),p.short_name,p.summary)+'<p><a class="button" href="'+pathOf(p)+'">Read the case analysis</a></p><div class="summary"><b>'+esc(p.observed_state)+'</b><p>'+esc(p.commercial_inference)+'</p></div>'+card("Sponsor, eligibility and evidence",dl(p,["proponent","industry","kind","cohort","screen","screen_reason","last_event"])+refs(p.sources))+
 '<div class="tabset">'+join(types,t=>'<a href="#project/'+key+'/'+t+'" class="'+(tab===t?'current':'')+'">'+fmt(t)+' · '+sets[t].length+'</a>')+'</div><p class="small">'+({events:"The timeline includes earlier context. A missing day or month stays unknown.",actions:"Each entry concerns one objective. A second reading replaces the initial grade where available. Coalition labels are preserved.",measures:"Historical accounts and forecasts use different scopes. Read the basis, units and period before comparing.",searches:"These records show where researchers looked and the gaps that remain."})[tab]+'</p>'+
 ctrl(searchBox("Search these "+tab)+join(filters,k=>select(k,fmt(k),data.map(x=>x[k]))));
 filter(data,["query",...filters],rows=>join(rows,(r,i)=>{
  const rule=grades[r.record_id],time='<span class="id">'+esc(r.date||r.as_of||r.project_id)+'</span>';
  let h="",body="";
  if(tab==="events"){h=esc(r.event);body=dl(r,["axis","administration"])}
  if(tab==="actions"){h=esc(r.actor)+' · '+esc(fmt(r.stance));body=dl(r,["capacity","action","objective","result","persistence"])+(rule?'<p><span class="tag">Reviewed · '+esc(rule.reviewed_grade)+'</span></p><p>'+esc(rule.reason)+'</p>'+refs(rule.sources):'<p class="small">Collector assessment · '+esc(r.contribution)+'</p>')}
  if(tab==="measures"){h=esc(r.measure)+" · "+esc(r.value)+" "+esc(r.unit);body=dl(r,["currency","basis","geography","scope"])}
  if(tab==="searches"){h=esc(r.channel);body=dl(r,["query","coverage","result","gap"])}
  return card(time+h,body+'<p class="small">'+esc(r.record_id)+'</p>'+refs(r.sources),i===0)
 }),40);
}
function evidence(){
 main.innerHTML=title("Evidence register",count(sources.length)+" cited passages","Search English or French text by actor, citation code, title or phrase. Several passages may come from one document. Each source card links to the original online.")+'<p>'+link("#table/sources/manifest.csv","Inventory releases, regulatory records and legislation")+'</p>'+ctrl(searchBox("Try consultation, 2018 FCA 153, appuie or B813")+select("collection","Series",sources.map(r=>r.collection))+select("jurisdiction","Source code",sources.map(r=>r.jurisdiction)));
 filter(sources,["query","collection","jurisdiction"],rows=>join(rows,r=>'<a class="item" href="#source/'+r.source_id+'"><span class="id">'+r.source_id+'</span> &nbsp; <b>'+esc(r.publisher)+'</b> · '+esc(r.release)+'<br>'+esc(r.excerpt)+'<div class="small">'+esc(r.locator)+'</div></a>'),35)
}
function source(key){
 if(!Object.hasOwn(evid,key))return missing();
 const s=evid[key];
 const related=projects.filter(p=>["cases","actions","events","measures"].some(t=>entries(t).some(r=>r.project_id===p.project_id&&r.sources.split("|").includes(key))));
 main.innerHTML=back("#evidence","All sources")+'<div class="kicker">Evidence &nbsp; / &nbsp; '+key+'</div><div style="max-width:860px"><h2 style="margin-top:15px">'+esc(s.title)+'</h2><p>'+esc(s.publisher)+' · '+esc(s.release||"Publication date uncertain")+'</p><blockquote lang="und">'+esc(s.excerpt)+'</blockquote><p>'+esc(s.locator)+'</p><p>'+web(s.url,"Open the original source")+'</p>'+dl(s,["retrieved","sha256"])+'<p class="small">Interpret this passage in context. A quotation establishes what a source says, not whether its forecasts were correct.</p>'+join(related,p=>see("#project/"+p.project_id,p.short_name))+'</div>'
}
function dataLibrary(){
 const keys=Object.keys(tables).map(path=>({path,domain:path.split("/").slice(0,-1).join("/"),size:tables[path].length}));
 main.innerHTML=title("Data library","Inspect the tables","Open a table, search across its rows or download the complete CSV. Empty cells indicate information unavailable or outside the calculation.")+ctrl(searchBox("Try awards, rulings, capital or review")+select("domain","Collection",keys.map(k=>k.domain)));
 filter(keys,["query","domain"],rows=>join(rows,r=>see("#table/"+r.path,r.path+" · "+count(r.size)+" rows")),100)
}
function table(name){
 if(!Object.hasOwn(tables,name))return missing();
 const data=tables[name], keys=Object.keys(data[0]||{});
 main.innerHTML=back("#data","Data library")+title("Table · "+name.split("/").slice(0,-1).join(" / "),fmt(name.split("/").at(-1).replace(".csv","").replace(/-/g," ")))+'<p class="small">All amounts and date strings are shown as recorded. Scroll horizontally to read additional fields.</p>'+ctrl(searchBox("Search all fields")+'<button id="csv">Download all '+count(data.length)+' rows</button>');
 id("csv").onclick=()=>{
  const line=vs=>vs.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(",");
  const body=[line(keys),...data.map(r=>line(keys.map(k=>r[k])))].join("\r\n");
  const url=URL.createObjectURL(new Blob([body+"\r\n"],{type:"text/csv;charset=utf-8"}));
  const a=document.createElement("a");a.href=url;a.download=name.split("/").at(-1);a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)
 };
 filter(data,["query"],rows=>'<div tabindex="0" class="scroll"><table class="raw"><thead><tr>'+join(keys,k=>'<th scope="col">'+esc(k)+'</th>')+'</tr></thead><tbody>'+join(rows,r=>'<tr>'+join(keys,k=>{
  const s=r[k]||"";
  const v=k==="project_id"&&Object.hasOwn(project,s)?link("#project/"+s,s):/^(?:[A-Z]\d{3,4}\|?)+$/.test(s)?refs(s):s.startsWith("https://")?web(s,"Original ↗"):esc(s);
  return '<td class="'+(s.length>45?"long":"")+'">'+v+'</td>'
 })+'</tr>')+'</tbody></table></div>',100)
}
function missing(){main.innerHTML=title("Navigation","We could not find this item")+link("#read/README.md","Return to report")}
function navigate(){
 const hash=location.hash.slice(1);
 if(hash==="main"){main.focus();return}
 const [kind,...rest]=hash.split("/");
 const [name,section]=rest.join("/").split("~").map(s=>{try{return decodeURIComponent(s)}catch{return ""}});
 const active=kind==="project"?"files":kind==="source"?"evidence":kind==="table"?"data":kind==="read"&&name==="research/questions.md"?"read/research/questions.md":kind==="read"||!kind?"read/README.md":kind;
 document.querySelectorAll("nav a").forEach(a=>{if(a.hash.slice(1)===active)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")});
 window.scrollTo(0,0);main.focus({preventScroll:true});
 switch(kind){
  case "files":files();break;
  case "project":projectPage(rest[0],rest[1]);break;
  case "evidence":evidence();break;
  case "source":source(name);break;
  case "data":dataLibrary();break;
  case "table":table(name);break;
  default: doc(name||"README.md",section)
 }
 document.title=(main.querySelector("h1,h2")?.textContent||"Report")+" · Canadian projects";
}
window.addEventListener("hashchange",navigate);navigate();
