// Optional local DOM smoke test. No external resource loads or publisher requests.
const fs=require('node:fs'), assert=require('node:assert/strict');
const {JSDOM,VirtualConsole}=require('jsdom');
const errors=[], consolePort=new VirtualConsole();
consolePort.on('jsdomError',e=>{errors.push(e.message);console.error(e.message)});
const w=new JSDOM(fs.readFileSync('build/study.html','utf8'),{
  url:'https://local.invalid/study.html',runScripts:'dangerously',virtualConsole:consolePort,
  beforeParse(win){win.scrollTo=()=>{};win.HTMLElement.prototype.scrollIntoView=()=>{}}
}).window;
const d=w.document, node=s=>d.querySelector(s), all=s=>[...d.querySelectorAll(s)];
const input=(selector,val)=>{node(selector).value=val;node(selector).dispatchEvent(new w.Event('input'))};
const go=t=>{w.history.replaceState(null,'','#'+t);w.dispatchEvent(new w.Event('hashchange'));assert(!node('main').textContent.includes("We could not find this item"),t)};
const data=JSON.parse(node('#payload').textContent);
assert.equal(all('article img[src^="data:image/png;base64,"]').length,4);
const localDocs=new Set(Object.keys(data.docs));
const sources=new Set(data.tables['results/cases/sources.csv'].map(r=>r.source_id));
let links=0,refs=0,failed=[];
for(const [path,body] of Object.entries(data.docs)){
 for(const m of body.matchAll(/href="([^"]+)"/g)){
  const h=decodeURIComponent(m[1]);links++;
  if(h.startsWith('#source/')){refs++;if(!sources.has(h.slice(8)))failed.push([path,h])}
  else if(h.startsWith('#read/')){
    const [k,id]=h.slice(6).split('~');
    if(!localDocs.has(k)||id&&!data.docs[k]?.includes('id="'+id+'"'))failed.push([path,h]);
  }else if(h.startsWith('#table/')){if(!Object.hasOwn(data.tables,h.slice(7)))failed.push([path,h])}
  else if(!h.startsWith('https://')&&!h.startsWith('http://')&&h!=='#evidence') failed.push([path,h]);
 }
}
console.log('Links',links,'source references',refs,'problems',failed.length,failed.slice(0,10));
go('files');assert.equal(all('.tile').length,27);
input('#selection','lead');assert.equal(all('.tile').length,17);
input('#query','energie saguenay');assert.equal(all('.tile').length,1);
go('project/SAG/actions');input('#actor_class','labour');assert(all('details.card').length>=6);
go('project/TMX/events');input('#query','certificate');assert(all('details.card').length>0);
go('project/TRV/measures');assert(node('main').textContent.includes('3345'));
go('project/GEN/searches');assert(all('details.card').length>1);
go('source/B813');assert(node('main').textContent.includes('Ironworkers Union Local 725'));
go('evidence');assert(node('#next'));node('#next').click();assert.equal(all('#list a.item').length,70);
input('#query','B813');assert.equal(all('#list a.item').length,1);
go('read/research/cases/legal.md~trans-mountain-expansion');assert(node('#trans-mountain-expansion'));
go('read/research/questions.md');assert(all('article h2').length>=15);
go('data');assert(all('.item').length>=65);
go('table/results/auc/rulings.csv');assert.equal(all('tbody tr').length,51);
input('#query','<invalid>');assert(!node('#list invalid'));
go('files');assert.equal(all('.tile').length,1);
go('read/README.md');assert.equal(all('article img').length,4);
assert.deepEqual(errors,[]);assert.deepEqual(failed,[]);
console.log("Offline reader passed all route, search, filter, citation and link checks.");
w.close();
