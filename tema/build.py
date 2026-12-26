import re, os, subprocess
B=os.path.dirname(os.path.abspath(__file__))
subprocess.run(['python3','-I',B+'/../build/gen.py'],check=True)
css=open(f'{B}/tema.css').read(); js=open(f'{B}/tema.js').read(); tpl=open(f'{B}/tema.tpl.xml').read(); data=open(f'{B}/../build/date.js').read()
for x in (css,js,data): assert ']]>' not in x
xml=tpl.replace('/*@@CSS@@*/',css).replace('/*@@DATA@@*/',data).replace('/*@@JS@@*/',js)
xml=re.sub(r'<!--@@/?(HEADER|FOOTER)@@-->\n','',xml)
os.makedirs(f'{B}/dist',exist_ok=True)
open(f'{B}/dist/aplicatiidb-tema.xml','w').write(xml)
# ---- pagini de test ----
def strip(x):
    x=re.sub(r"expr:href='data:blog\.canonicalHomepageUrl \+ \"([^\"]*)\"'",lambda m:"href='/"+m.group(1)+"'",x)
    return x.replace("expr:href='data:blog.canonicalHomepageUrl'","href='/'")
hdr=strip(re.search(r'<!--@@HEADER@@-->(.*)<!--@@/HEADER@@-->',tpl,re.S).group(1))
ftr=strip(re.search(r'<!--@@FOOTER@@-->(.*)<!--@@/FOOTER@@-->',tpl,re.S).group(1))
headjs=re.search(r'<script>//<!\[CDATA\[(.*?)//\]\]></script>',tpl,re.S).group(1)
font="<link href='https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Manrope:wght@400;500;600;700;800&display=swap' rel='stylesheet'>"
def page(path,cls,main):
    h=f"<!DOCTYPE html><html lang='ro' class='{cls}' data-home='/'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>AplicatiiDB</title><script>{headjs}</script>{font}<style>{css}</style></head><body>{hdr}<div id='app'></div><main>{main}</main><div id='app2'></div>{ftr}<script>{data}{js}</script></body></html>"
    fp=f'{B}/test{path}'; os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w').write(h)
news="<section class='wrap home-news'><div class='list-h'><div><h2>Articole și ghiduri</h2><p>Tutoriale și recomandări de aplicații</p></div></div><div class='news'>"+''.join(f"<a class='nc' href='#'><div class='im'></div><div class='b'><h3>Articol de test {i}</h3><p>Rezumat scurt.</p><time>26 decembrie 2026</time></div></a>" for i in range(1,4))+"</div></section>"
page('/index.html','is-home-view',news)
for p in ['aplicatie','exploreaza','ai','alternative']: page(f'/p/{p}.html','app-page',"<article class='wrap'><div class='article page-art'><h1>x</h1><div class='post-body'></div></div></article>")
print('ok',len(xml.encode()))
