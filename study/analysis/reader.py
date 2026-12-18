"""Make a self-contained offline edition with a searchable casebook and source cards."""
import base64
from concurrent.futures import ThreadPoolExecutor
import html
import json
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote
from common import ROOT, RESULTS, read_csv, require

T=ROOT/"analysis"/"reader"
output=ROOT/"build/study.html"
def encode_file(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")

def compile_page(key):
    p=ROOT/key
    if p.suffix!=".md":
        return "<h1>"+html.escape(key)+"</h1><pre>"+html.escape(p.read_text(encoding="utf8"))+"</pre>",set()
    raw=p.read_text(encoding="utf8")
    doc=subprocess.run(["pandoc","--from=gfm","--to=html5","--wrap=none"],input=raw,
            capture_output=True,text=True,check=True).stdout
    links=set()
    def anchor(m):
        target=html.unescape(m[1])
        if target.startswith(("https://","http://")):
            return m[0]+' target="_blank" rel="noopener noreferrer"'
        target,sep,fragment=target.partition("#")
        target=unquote(target)
        fragment=unquote(fragment)
        name=posixpath.normpath(posixpath.join(posixpath.dirname(key),target)) if target else key
        if name.startswith("research/evidence/"):
            if re.fullmatch("[a-zA-Z][0-9]{3,4}",fragment):
                return 'href="#source/'+fragment.upper()+'"'
            return 'href="#evidence"'
        if name.startswith(("/","..")) or not (ROOT/name).is_file():
            return 'class="repository" title="See the repository for this file"'
        if name.endswith(".csv"):
            links.add(name)
            return 'href="#table/'+name+'"'
        if name.endswith((".txt",".tsv",".json",".py",".md")):
            links.add(name)
            return 'href="#read/'+name+('~'+html.escape(fragment,quote=True) if fragment else '')+'"'
        return 'class="repository" title="Available in the repository"'
    doc=re.sub('href="([^"]*)"',anchor,doc)
    def image(m):
        name=ROOT/posixpath.normpath(posixpath.join(posixpath.dirname(key),m[1]))
        require(name.is_relative_to(ROOT) and name.is_file(),str(name))
        return 'src="data:image/png;base64,'+encode_file(name)+'"'
    doc=re.sub('src="([^"]+\\.png)"',image,doc)
    doc=re.sub(r'(<table\b.*?</table>)',r'<div class="scroll" tabindex="0">\1</div>',doc,flags=re.S)
    return doc,links

def make():
    paths={"README.md",*[str(p.relative_to(ROOT)) for p in (ROOT/"research").glob("*.md")],
           *[str(p.relative_to(ROOT)) for p in (ROOT/"research/cases").glob("*.md")]}
    tables={str(p.relative_to(ROOT)) for p in RESULTS.glob("*/*.csv")}
    docs={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        while paths:
            work=sorted(paths)
            paths.clear()
            for key,(data,links) in zip(work,pool.map(compile_page,work)):
                docs[key]=data
                for name in links:
                    if name.endswith(".csv"):
                        tables.add(name)
                    elif name not in docs and name not in work:
                        paths.add(name)
    datasets={f:read_csv(ROOT/f) for f in sorted(tables)}
    payload=json.dumps(dict(docs=docs,tables=datasets),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    out=(T/"base.html").read_text()
    css=(T/"style.css").read_text()
    for weight in ("400","700"):
        css=css.replace("FONT"+weight,encode_file(ROOT/("analysis/fonts/Inter"+weight+".ttf")))
    out=out.replace("/*STYLE*/",css).replace("/*CODE*/",(T/"app.js").read_text()).replace("/*PAYLOAD*/",payload)
    out=out.replace("<!--LICENCE-->",(ROOT/"analysis/fonts/Inter.LICENSE").read_text().replace("--","—"))
    output.parent.mkdir(exist_ok=True,parents=True)
    output.write_text(out,encoding="utf8")
    print(len(docs),"documents",len(datasets),"tables",output.stat().st_size,"bytes")

if __name__=="__main__":
    make()
