"""Construiește tema mică + fișierele CDN (cdn/adb.js, cdn/adb.css).

python3 tema/build.py  -> reconstruiește tema și cdn/
Fișierele se servesc din ramura main prin jsDelivr. După push, golește cache-ul jsDelivr:
  https://purge.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/adb.js
  https://purge.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/adb.css
Tema trebuie urcată din nou doar dacă se schimbă tema.tpl.xml sau CSS-ul de bază.
"""
import re, os, sys, subprocess
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B)
ESB = f'{R}/node_modules/.bin/esbuild'
if os.environ.get('ADB_NOGEN') != '1': subprocess.run(['python3', '-I', R + '/build/gen.py'], check=True)

os.makedirs(f'{R}/cdn', exist_ok=True)
V = 'main'
CDN = 'https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/'

css = open(f'{B}/tema.css').read(); js = open(f'{B}/tema.js').read()
tpl = open(f'{B}/tema.tpl.xml').read(); data = open(f'{R}/build/date.js').read()

def esb(src, loader):
    return subprocess.run([ESB, f'--loader={loader}', '--minify', '--charset=utf8', '--target=es2017,safari12'] if loader == 'js'
                          else [ESB, '--loader=css', '--minify', '--charset=utf8'],
                          input=src, capture_output=True, text=True, check=True).stdout

# pachetul JS: rulează o singură dată chiar dacă se încarcă și sursa de rezervă
# clipul YouTube de pe prima pagină (data/video.json, verificat zilnic de robot)
import json
try: yt = json.load(open(f'{R}/data/video.json'))
except Exception: yt = {}
yt = {'id': str(yt.get('id', '')), 'public': bool(yt.get('public'))}
bundle = esb('if(!window.__ADB){window.__ADB=1;\nwindow.ADB_YT=' + json.dumps(yt) + ';\n' + data + '\n' + js + '\n}', 'js')
open(f'{R}/cdn/adb.js', 'w').write(bundle)
open(f'{R}/cdn/adb.css', 'w').write(esb(css, 'css'))

# CSS de bază în temă: variabile, fundal, antet, meniu, căutare (până la „butoane”)
crit = esb(css[:css.index('/* butoane, etichete */')], 'css')

def headcdn(base):
    # versiune zilnică: browserul ia fișierele noi cel mult o dată pe zi
    return esb("""(function(){var d=new Date(),q='?d='+d.getUTCFullYear()+('0'+(d.getUTCMonth()+1)).slice(-2)+('0'+d.getUTCDate()).slice(-2)+'b',b=%s;window.__ADBQ=q;
var l=document.createElement('link');l.rel='preload';l.as='script';l.href=b+'adb.js'+q;document.head.appendChild(l);
document.write('<link rel="stylesheet" href="'+b+'adb.css'+q+'" onerror="this.onerror=null;this.href=this.href.replace(\\'//cdn.\\',\\'//fastly.\\')">');})();""" % ('"' + base + '"'), 'js')

def loader(bases):
    return esb("""(function(){var B=%s,i=0,t,ok=0;
function fail(){document.documentElement.classList.add('adb-ok');var a=document.getElementById('app');if(a)a.innerHTML='<div class="wrap" style="padding:60px 0;text-align:center"><h1 style="font-size:24px">Pagina nu s-a încărcat complet</h1><p style="margin:12px 0 20px">Verifică conexiunea la internet și încearcă din nou.</p><button class="btn p" onclick="location.reload()">Reîncarcă pagina</button></div>';}
function next(){clearTimeout(t);if(ok)return;if(++i<B.length)go();else fail();}
function go(){var s=document.createElement('script'),me=i;s.src=B[i]+'adb.js'+(window.__ADBQ||'');s.onload=function(){if(window.__ADB){ok=1;clearTimeout(t);}else if(me===i)next();};s.onerror=function(){if(me===i)next();};t=setTimeout(function(){if(me===i)next();},4000);document.body.appendChild(s);}
go();})();""" % bases, 'js')

for x in (crit, bundle, headcdn(CDN)): assert ']]>' not in x
L = loader(repr([CDN, CDN.replace('//cdn.', '//fastly.')]).replace("'", '"'))
xml = tpl.replace('/*@@HEADCDN@@*/', headcdn(CDN)).replace('/*@@CSS@@*/', crit).replace('/*@@LOADER@@*/', L).replace('@@CDN@@', CDN)
xml = re.sub(r'<!--@@/?(HEADER|FOOTER)@@-->\n', '', xml)
os.makedirs(f'{B}/dist', exist_ok=True)
open(f'{B}/dist/aplicatiidb-tema.xml', 'w').write(xml)

# ---- pagini de test (CDN local; prima sursă lipsește intenționat, ca să testăm rezerva) ----
T = f'{B}/test'
os.makedirs(f'{T}/cdn', exist_ok=True)
for f in ('adb.js', 'adb.css'): open(f'{T}/cdn/{f}', 'w').write(open(f'{R}/cdn/{f}').read())
TL = loader('["/lipsa/","/cdn/"]') if '--test-fallback' in sys.argv else loader('["/cdn/"]')
def strip(x):
    x = re.sub(r"expr:href='data:blog\.canonicalHomepageUrl \+ \"([^\"]*)\"'", lambda m: "href='/" + m.group(1) + "'", x)
    return x.replace("expr:href='data:blog.canonicalHomepageUrl'", "href='/'")
hdr = strip(re.search(r'<!--@@HEADER@@-->(.*)<!--@@/HEADER@@-->', tpl, re.S).group(1))
ftr = strip(re.search(r'<!--@@FOOTER@@-->(.*)<!--@@/FOOTER@@-->', tpl, re.S).group(1))
headjs = re.search(r'<script>//<!\[CDATA\[(.*?)//\]\]></script>', tpl, re.S).group(1)
font = "<link href='https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Manrope:wght@400;500;600;700;800&display=swap' rel='stylesheet'>"
def page(path, cls, main):
    h = (f"<!DOCTYPE html><html lang='ro' class='{cls}' data-home='/'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
         f"<title>AplicatiiDB</title><script>{headjs}</script>{font}<script>{headcdn('/cdn/')}</script><style>{crit}</style></head>"
         f"<body>{hdr}<div id='app'></div><main>{main}</main><div id='app2'></div>{ftr}<script>document.getElementById('y').textContent=new Date().getFullYear();{TL}</script></body></html>")
    fp = f'{T}{path}'; os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'w').write(h)
news = "<section class='wrap home-news'><div class='list-h'><div><h2>Articole și ghiduri</h2><p>Tutoriale și recomandări de aplicații</p></div></div><div class='news'>" + ''.join(f"<a class='nc' href='#'><div class='im'></div><div class='b'><h3>Articol de test {i}</h3><p>Rezumat scurt.</p><time>26 decembrie 2026</time></div></a>" for i in range(1, 4)) + "</div></section>"
page('/index.html', 'is-home-view', news)
for p in ['aplicatie', 'exploreaza', 'ai', 'alternative']:
    page(f'/p/{p}.html', 'app-page', "<article class='wrap'><div class='article page-art'><h1>x</h1><div class='post-body'></div></div></article>")
print(V, 'tema', len(xml.encode()), 'adb.js', len(bundle.encode()), 'adb.css', os.path.getsize(f'{R}/cdn/adb.css'))
