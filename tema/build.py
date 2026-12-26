"""Construiește tema mică + fișierele CDN (cdn/adb.js, cdn/adb.css).

python3 tema/build.py            -> reconstruiește cu versiunea curentă
python3 tema/build.py --release  -> crește versiunea (v1 -> v2) pentru o publicare nouă
După --release: commit, `git tag vN`, push cu tag, apoi urci tema (doar dacă s-a schimbat).
"""
import re, os, sys, subprocess
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B)
ESB = f'{R}/node_modules/.bin/esbuild'
subprocess.run(['python3', '-I', R + '/build/gen.py'], check=True)

VF = f'{R}/cdn/VERSION'
os.makedirs(f'{R}/cdn', exist_ok=True)
ver = int(open(VF).read().strip()) if os.path.exists(VF) else 0
if '--release' in sys.argv or ver == 0:
    ver += 1
    open(VF, 'w').write(f'{ver}\n')
V = f'v{ver}'
CDN = f'https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@{V}/cdn/'

css = open(f'{B}/tema.css').read(); js = open(f'{B}/tema.js').read()
tpl = open(f'{B}/tema.tpl.xml').read(); data = open(f'{R}/build/date.js').read()

def esb(src, loader):
    return subprocess.run([ESB, f'--loader={loader}', '--minify', '--charset=utf8', '--target=es2017,safari12'] if loader == 'js'
                          else [ESB, '--loader=css', '--minify', '--charset=utf8'],
                          input=src, capture_output=True, text=True, check=True).stdout

# pachetul JS: rulează o singură dată chiar dacă se încarcă și sursa de rezervă
bundle = esb('if(!window.__ADB){window.__ADB=1;\n' + data + '\n' + js + '\n}', 'js')
open(f'{R}/cdn/adb.js', 'w').write(bundle)
open(f'{R}/cdn/adb.css', 'w').write(esb(css, 'css'))

# CSS de bază în temă: variabile, fundal, antet, meniu, căutare (până la „butoane”)
crit = esb(css[:css.index('/* butoane, etichete */')], 'css')

def loader(bases):
    return esb("""(function(){var B=%s,i=0,t,ok=0;
function fail(){var a=document.getElementById('app');if(a)a.innerHTML='<div class="wrap" style="padding:60px 0;text-align:center"><h1 style="font-size:24px">Pagina nu s-a încărcat complet</h1><p style="margin:12px 0 20px">Verifică conexiunea la internet și încearcă din nou.</p><button class="btn p" onclick="location.reload()">Reîncarcă pagina</button></div>';}
function next(){clearTimeout(t);if(ok)return;if(++i<B.length)go();else fail();}
function go(){var s=document.createElement('script'),me=i;s.src=B[i]+'adb.js';s.onload=function(){if(window.__ADB){ok=1;clearTimeout(t);}else if(me===i)next();};s.onerror=function(){if(me===i)next();};t=setTimeout(function(){if(me===i)next();},4000);document.body.appendChild(s);}
go();})();""" % bases, 'js')

for x in (crit, bundle): assert ']]>' not in x
L = loader(repr([CDN, CDN.replace('//cdn.', '//fastly.')]).replace("'", '"'))
xml = tpl.replace('/*@@CSS@@*/', crit).replace('/*@@LOADER@@*/', L).replace('@@CDN@@', CDN)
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
         f"<title>AplicatiiDB</title><script>{headjs}</script>{font}<link rel='preload' as='script' href='/cdn/adb.js'><link rel='stylesheet' href='/cdn/adb.css'><style>{crit}</style></head>"
         f"<body>{hdr}<div id='app'></div><main>{main}</main><div id='app2'></div>{ftr}<script>document.getElementById('y').textContent=new Date().getFullYear();{TL}</script></body></html>")
    fp = f'{T}{path}'; os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'w').write(h)
news = "<section class='wrap home-news'><div class='list-h'><div><h2>Articole și ghiduri</h2><p>Tutoriale și recomandări de aplicații</p></div></div><div class='news'>" + ''.join(f"<a class='nc' href='#'><div class='im'></div><div class='b'><h3>Articol de test {i}</h3><p>Rezumat scurt.</p><time>26 decembrie 2026</time></div></a>" for i in range(1, 4)) + "</div></section>"
page('/index.html', 'is-home-view', news)
for p in ['aplicatie', 'exploreaza', 'ai', 'alternative']:
    page(f'/p/{p}.html', 'app-page', "<article class='wrap'><div class='article page-art'><h1>x</h1><div class='post-body'></div></div></article>")
print(V, 'tema', len(xml.encode()), 'adb.js', len(bundle.encode()), 'adb.css', os.path.getsize(f'{R}/cdn/adb.css'))
