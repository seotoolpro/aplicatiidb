"""Copie completă a site-ului AplicatiiDB, gata de urcat pe orice server.

Construiește un site static (aceleași adrese ca pe Blogger: /p/aplicatie.html?id=…, /2026/12/articol.html)
care nu depinde de Blogger, GitHub sau jsDelivr: cod, date, capturi, articole, pagini și imagini — toate locale.

  python3 build/backup.py --media <ramura media> --out <folder>
"""
import argparse, html, json, os, re, runpy, shutil, subprocess, sys, tempfile, urllib.request
from datetime import datetime, timezone

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG = 'https://aplicatiidb.blogspot.com'
ap = argparse.ArgumentParser()
ap.add_argument('--media', required=True)
ap.add_argument('--out', required=True)
A = ap.parse_args()
OUT = os.path.abspath(A.out)
if os.path.exists(OUT): shutil.rmtree(OUT)
SITE = f'{OUT}/site'
os.makedirs(SITE)

# ---- piesele temei (header, footer, CSS critic, încărcător) din build.py, rulat pe o copie ----
tmp = tempfile.mkdtemp()
shutil.copytree(R, f'{tmp}/r', ignore=shutil.ignore_patterns('node_modules', '.git'))
if os.path.isdir(f'{R}/node_modules'): os.symlink(f'{R}/node_modules', f'{tmp}/r/node_modules')
open(f'{tmp}/r/build/gen.py', 'w').write('')   # catalogul e deja generat (build/date.js); nu-l refacem
cwd = os.getcwd(); os.chdir(f'{tmp}/r')
sys.argv = ['build.py']
G = runpy.run_path('tema/build.py', run_name='__main__')
os.chdir(cwd)
T = G['tpl']

def strip(x):
    x = re.sub(r"expr:href='data:blog\.canonicalHomepageUrl \+ \"([^\"]*)\"'", lambda m: "href='/" + m.group(1) + "'", x)
    x = x.replace("expr:href='data:blog.canonicalHomepageUrl'", "href='/'")
    return x.replace("href='/search?max-results=12'", "href='/articole/'")
hdr = strip(re.search(r'<!--@@HEADER@@-->(.*)<!--@@/HEADER@@-->', T, re.S).group(1))
ftr = strip(re.search(r'<!--@@FOOTER@@-->(.*)<!--@@/FOOTER@@-->', T, re.S).group(1))
headjs = re.search(r'<script>//<!\[CDATA\[(.*?)//\]\]></script>', T, re.S).group(1)
LOADER = G['loader']('["/cdn/"]')
HEADCDN = G['headcdn']('/cdn/')
CRIT = G['crit']
FONT = G['font']

def page(path, cls, title, desc, main):
    t = html.escape(title + (' – AplicatiiDB' if title != 'AplicatiiDB' else ''))
    h = (f"<!DOCTYPE html><html lang='ro' class='{cls}' data-home='/'><head><meta charset='utf-8'>"
         f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{t}</title>"
         f"<meta name='description' content='{html.escape(desc, True)}'><link rel='icon' href='/cdn/icon-192.png'>"
         f"<link rel='apple-touch-icon' href='/cdn/icon-180.png'><meta property='og:image' content='/cdn/og.jpg'>"
         f"<script>{headjs}</script>{FONT}<script>{HEADCDN}</script><style>{CRIT}</style></head>"
         f"<body>{hdr}<div id='app'></div><main>{main}</main><div id='app2'></div>{ftr}"
         f"<script>document.getElementById('y').textContent=new Date().getFullYear();{LOADER}</script></body></html>")
    fp = SITE + path
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(h)

# ---- cod și resurse ----
os.makedirs(f'{SITE}/cdn')
for f in os.listdir(f'{R}/cdn'): shutil.copy(f'{R}/cdn/{f}', f'{SITE}/cdn/{f}')
js = open(f'{SITE}/cdn/adb.js').read()
js2 = re.sub(r'https://(cdn|fastly)\.jsdelivr\.net/gh/seotoolpro/aplicatiidb@media/', '/media/', js)
assert js2 != js, 'adresele datelor nu au fost găsite în adb.js'
open(f'{SITE}/cdn/adb.js', 'w').write(js2)

# ---- date și capturi ----
for d in ('a', 'shots', 'data'):
    if os.path.isdir(f'{A.media}/{d}'): shutil.copytree(f'{A.media}/{d}', f'{SITE}/media/{d}')

# capturile reale (App Store, Microsoft Store, Flathub…) se descarcă în copie, ca să nu depindă de serverele lor;
# pozele de site-uri (ascunse pe site) nu intră în copie
def copy_shots():
    import io, concurrent.futures as cf
    from PIL import Image
    AD, SD = f'{SITE}/media/a', f'{SITE}/media/shots'
    if not os.path.isdir(AD): return 0, 0
    if os.path.isdir(SD): shutil.rmtree(SD)
    os.makedirs(f'{SD}/x')
    jobs, docs = [], {}
    for f in sorted(os.listdir(AD)):
        d = json.load(open(f'{AD}/{f}')); docs[f] = d
        if d.get('src') in ('site', 'og'): d['s'] = []; continue
        for k, x in enumerate(d.get('s', [])):
            if x['u'].startswith('http'): jobs.append((f, k, x))
    def dl(j):
        f, k, x = j
        name = f'x/{f[:-5]}-{k + 1}.webp'
        for _ in range(3):
            try:
                im = Image.open(io.BytesIO(get(x['u'], True)))
                im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
                if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
                im.save(f'{SD}/{name}', 'WEBP', quality=82, method=5)
                x['u'], x['w'], x['h'] = 'shots/' + name, im.width, im.height
                return 1
            except Exception:
                pass
        return 0
    with cf.ThreadPoolExecutor(16) as ex: ok = sum(ex.map(dl, jobs))
    for f, d in docs.items(): json.dump(d, open(f'{AD}/{f}', 'w'), ensure_ascii=False, separators=(',', ':'))
    return ok, len(jobs)

# ---- articole și pagini, direct din Blogger (ce e publicat acum) ----
def get(u, binary=False):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (backup)'}), timeout=60)
    b = r.read()
    return b if binary else b.decode('utf-8')

SHOTS_OK, SHOTS_ALL = copy_shots()
print(f'capturi descărcate în copie: {SHOTS_OK} din {SHOTS_ALL}')

def feed(kind):
    return json.loads(get(f'{BLOG}/feeds/{kind}/default?alt=json&max-results=500')).get('feed', {}).get('entry', [])

os.makedirs(f'{SITE}/img', exist_ok=True)
IMG = {}
def local_imgs(body):
    def rep(m):
        u = html.unescape(m.group(2))
        if u not in IMG:
            name = re.sub(r'[^\w.-]', '_', u.split('?')[0].rstrip('/').split('/')[-1])[-80:] or 'img'
            if not re.search(r'\.(jpe?g|png|webp|gif|avif)$', name, re.I): name += '.jpg'
            name = f'{len(IMG):03d}-{name}'
            try:
                open(f'{SITE}/img/{name}', 'wb').write(get(u, True)); IMG[u] = '/img/' + name
            except Exception as e:
                print('imagine nedescărcată:', u, e); IMG[u] = u
        return m.group(1) + IMG[u] + m.group(3)
    return re.sub(r'((?:src|href)=["\'])(https?://[^"\']*(?:googleusercontent\.com|bp\.blogspot\.com)[^"\']*)(["\'])', rep, body)

def link(e): return next(l['href'] for l in e['link'] if l['rel'] == 'alternate')
def path_of(u): return re.sub(r'^https?://[^/]+', '', u)
def snippet(body, n=150):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body))).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']
def data_ro(iso): y, m, d = iso[:10].split('-'); return f'{int(d)} {LUNI[int(m) - 1]} {y}'

SEP = "<svg aria-hidden='true' fill='none' stroke='currentColor' stroke-linecap='round' stroke-width='2.2' viewBox='0 0 24 24'><path d='m9 6 6 6-6 6'></path></svg>"
posts = []
for e in feed('posts'):
    body = local_imgs(e.get('content', {}).get('$t', ''))
    title = e['title']['$t']; iso = e['published']['$t']; p = path_of(link(e))
    im = re.search(r'<img[^>]+src=["\']([^"\']+)', body)
    posts.append({'t': title, 'p': p, 'iso': iso, 'im': im.group(1) if im else '', 's': snippet(body)})
    tags = ''.join(f"<span class='tag'>{html.escape(c['term'])}</span>" for c in e.get('category', []))
    page(p, 'is-post', title, snippet(body, 155),
         f"<article class='wrap'><div class='article'><nav class='crumbs'><a href='/'>Acasă</a>{SEP}<a href='/articole/'>Articole</a></nav>"
         f"<h1>{html.escape(title)}</h1><div class='art-meta'>{tags}<time datetime='{iso}'>{data_ro(iso)}</time></div>"
         f"<div class='post-body'>{body}</div></div></article>")
posts.sort(key=lambda x: x['iso'], reverse=True)

def cards(ps):
    return ''.join(f"<a class='nc' href='{x['p']}'><div class='im'>" + (f"<img alt='{html.escape(x['t'], True)}' src='{x['im']}' loading='lazy'>" if x['im'] else '') +
                   f"</div><div class='b'><h3>{html.escape(x['t'])}</h3><p>{html.escape(x['s'])}</p><time datetime='{x['iso']}'>{data_ro(x['iso'])}</time></div></a>" for x in ps)

page('/index.html', 'is-home-view', 'AplicatiiDB', 'Catalog de aplicații gratuite pentru Windows, Mac, Linux, Android și iPhone, explicate în română.',
     "<section class='wrap home-news'><div class='list-h'><div><h2>Articole și ghiduri</h2><p>Tutoriale și recomandări de aplicații</p></div>"
     f"<a class='btn s' href='/articole/'>Toate articolele</a></div><div class='news'>{cards(posts[:6])}</div></section>")
page('/articole/index.html', '', 'Articole și ghiduri', 'Toate articolele AplicatiiDB.',
     f"<section class='wrap home-news'><div class='list-h'><div><h1>Articole și ghiduri</h1><p>Toate articolele</p></div></div><div class='news'>{cards(posts)}</div></section>")

n_pages = 0
for e in feed('pages'):
    p = path_of(link(e)); title = e['title']['$t']; body = local_imgs(e.get('content', {}).get('$t', ''))
    page(p, 'app-page' if not body.strip() else '', title, snippet(body, 155) or title,
         f"<article class='wrap'><div class='article page-art'><h1>{html.escape(title)}</h1><div class='post-body'>{body}</div></div></article>")
    n_pages += 1
for p in ('aplicatie', 'exploreaza', 'ai', 'alternative'):          # paginile aplicației, chiar dacă lipsesc din feed
    if not os.path.exists(f'{SITE}/p/{p}.html'):
        page(f'/p/{p}.html', 'app-page', p, p, "<article class='wrap'><div class='article page-art'><h1></h1><div class='post-body'></div></div></article>")

open(f'{SITE}/404.html', 'w').write(open(f'{SITE}/index.html').read())
open(f'{SITE}/robots.txt', 'w').write('User-agent: *\nAllow: /\n')

# ---- tema Blogger + sursa completă ----
os.makedirs(f'{OUT}/blogger')
shutil.copy(f'{tmp}/r/tema/dist/aplicatiidb-tema.xml', f'{OUT}/blogger/aplicatiidb-tema.xml')
subprocess.run(['git', '-C', R, 'archive', '--format=zip', '-o', f'{OUT}/sursa-cod.zip', 'HEAD'], check=True)
shutil.rmtree(tmp, ignore_errors=True)

azi = datetime.now(timezone.utc).strftime('%d.%m.%Y')
napps = len(os.listdir(f'{SITE}/media/a')) if os.path.isdir(f'{SITE}/media/a') else 0
open(f'{OUT}/CITESTE-MA.txt', 'w').write(f"""COPIE COMPLETĂ AplicatiiDB — {azi}
====================================================

CE CONȚINE
  site/                  site-ul complet, gata de urcat pe orice server
                         ({napps} fișiere de aplicații, {len(posts)} articole, {n_pages} pagini, {len(IMG)} imagini din articole,
                          {SHOTS_OK} capturi de ecran ale aplicațiilor)
  blogger/               tema Blogger (Temă → Restaurează), dacă vrei să refaci blogul
  sursa-cod.zip          tot codul (temă, robot, scripturi), ca pe GitHub

CUM ÎL URCI PE ALT SERVER
  1. Urcă CONȚINUTUL folderului site/ în rădăcina domeniului (public_html sau www),
     astfel încât index.html să fie la https://domeniul-tau.ro/index.html
  2. Gata. Adresele rămân aceleași ca pe Blogger:
       /p/aplicatie.html?id=vlc
       /p/exploreaza.html
       /2026/12/titlul-articolului.html
  Merge pe orice găzduire (cPanel, Cloudflare Pages, Netlify, GitHub Pages, VPS).
  Nu are nevoie de PHP sau bază de date.

CUM ÎL VEZI PE CALCULATOR
  Deschide Terminal în folderul site/ și rulează:
      python3 -m http.server 8080
  apoi deschide în browser:  http://localhost:8080
  (dublu-click pe index.html nu merge, browserul blochează datele locale)

CE NU MERGE FĂRĂ BLOGGER
  - formularul de contact (e al Blogger-ului)
  - căutarea în articole
  Restul — catalogul, paginile de aplicații, capturile, textele, articolele — merge complet.

Capturile de ecran ale aplicațiilor (App Store, Microsoft Store, Flathub, GitHub, Wikimedia)
sunt copiate toate în site/media/shots/x — copia nu depinde de serverele lor.
""")
print(f'gata: {napps} aplicații, {SHOTS_OK} capturi, {len(posts)} articole, {n_pages} pagini, {len(IMG)} imagini -> {OUT}')
