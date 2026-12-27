"""Robot lunar: adaugă în catalog aplicații noi, populare, care lipsesc.

Candidați: cele mai instalate aplicații de la Homebrew (Mac) și Flathub (Linux) care nu sunt încă în catalog.
Gemini (cheia gratuită) alege doar programele utile oamenilor obișnuiți, le pune în categorie și scrie descrierea.
Rezultatul se adaugă în build/noi-auto.txt (citit automat de gen.py); cele respinse se țin minte în build/respinse-auto.txt.

  GEMINI_KEY=... python3 build/noi_auto.py [--max 30]
"""
import argparse, json, math, os, re, sys, time, unicodedata, urllib.error, urllib.request
from collections import Counter

B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B); RAW = f'{R}/data/raw'
OUT, REJ = f'{B}/noi-auto.txt', f'{B}/respinse-auto.txt'
sys.path.insert(0, B)
import texte  # gem_models, GAPI

def nm(x): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', x.lower()))

ap = argparse.ArgumentParser()
ap.add_argument('--max', type=int, default=30, help='câte aplicații noi cel mult într-o rulare')
ap.add_argument('--per-cat', type=int, default=6, help='cel mult atâtea pe categorie într-o rulare')
ap.add_argument('--candidati', type=int, default=90)
ap.add_argument('--dry', action='store_true', help='doar arată candidații')
A = ap.parse_args()

# ---- ce avem deja ----
s = open(f'{B}/date.js').read(); D = json.loads(s[s.index('{'):s.rindex('}') + 1])
APPS = D['apps']
have_n = {nm(a['n']) for a in APPS} | {nm(a['i']) for a in APPS} | {nm(a['n']) for a in D.get('ai', [])}
have_br = {a.get('br') for a in APPS}; have_fh = {a.get('fh') for a in APPS}
for fn in os.listdir(B):                                   # și tot ce e în liste (inclusiv ce e respins de gen.py)
    if re.match(r'(aplicatii|noi-.*)\.txt$', fn):
        for l in open(f'{B}/{fn}'):
            if l.strip() and not l.startswith('#'):
                f = l.split('|'); have_n.add(nm(f[1] if fn == 'aplicatii.txt' else f[0]))
have_pre = sorted({k for k in have_n if len(k) >= 5})
def known(k): return k in have_n or any(k.startswith(h) for h in have_pre)   # „Chromium Web Browser”, „WeChat for Mac”
rejected = {nm(l.split('|')[0]) for l in open(REJ)} if os.path.exists(REJ) else set()
CATS = [c[0] for c in D['cats']]
GROUPS = {c: sorted({a['g'] for a in APPS if a['c'] == c}) for c in CATS}
count_cat = Counter(a['c'] for a in APPS)

# ---- candidați ----
casks = {x['token']: x for x in json.load(open(f'{RAW}/cask.json'))}
an = {i['cask']: int(i['count'].replace(',', '')) for i in json.load(open(f'{RAW}/cask-an.json'))['items']}
cand = {}
for t, n_inst in sorted(an.items(), key=lambda x: -x[1]):
    x = casks.get(t)
    if not x or '@' in t or t.startswith('font-') or t in have_br: continue
    if str(x.get('deprecated')) == 'True' or str(x.get('disabled')) == 'True': continue
    if not any('app' in a for a in x.get('artifacts', []) if isinstance(a, dict)): continue   # fără .app = unealtă de linie de comandă
    name = (x.get('name') or [t])[0]; k = nm(name)
    if len(k) < 3 or known(k) or k in rejected or k in cand: continue
    cand[k] = {'nume': name, 'despre': x.get('desc') or '', 'site': x.get('homepage') or '', 'platforme': ['Mac'], 'pop': math.log10(n_inst + 1)}
    if len(cand) >= A.candidati: break
fh = []
for p in range(1, 11):
    fp = f'{RAW}/fh-{p}.json'
    if os.path.exists(fp): fh += json.load(open(fp))['hits']
nf = 0
for h in sorted(fh, key=lambda h: -int(h.get('installs_last_month') or 0)):
    if h.get('type') != 'desktop-application' or h['app_id'] in have_fh: continue
    k = nm(h.get('name') or '')
    if len(k) < 3 or known(k) or k in rejected: continue
    pop = math.log10(int(h.get('installs_last_month') or 0) * 12 + 1) * 0.8
    if k in cand:
        if 'Linux' not in cand[k]['platforme']: cand[k]['platforme'].append('Linux')
        cand[k]['pop'] += pop
    else:
        cand[k] = {'nume': h['name'], 'despre': h.get('summary') or '', 'site': '', 'fh': h['app_id'], 'platforme': ['Linux'], 'pop': pop,
                   'dezvoltator': h.get('developer_name') or ''}
        nf += 1
    if nf >= A.candidati // 2: break
C = sorted(cand.values(), key=lambda c: -c['pop'])[:A.candidati]
for c in C:                                                  # site oficial pentru cele de pe Flathub (din appstream)
    if not c['site'] and c.get('fh') and not A.dry:
        try:
            u = json.loads(urllib.request.urlopen(f"https://flathub.org/api/v2/appstream/{c['fh']}", timeout=30).read()).get('urls') or {}
            c['site'] = u.get('homepage') or u.get('vcs_browser') or ''
        except Exception:
            pass
print(f'candidați: {len(C)}', flush=True)
if A.dry:
    for c in C: print(f"  {c['pop']:.1f} {c['nume']} {c['platforme']} — {c['despre'][:60]}")
    sys.exit(0)
if not C: sys.exit(0)
KEY = os.environ.get('GEMINI_KEY') or sys.exit('lipsește secretul GEMINI_KEY')

# ---- Gemini ----
EX = '\n'.join(f"{a['n']}|{a['c']}|{a['g']}|{a['p']}|{a['o']}|{a['s']}|{a['d']}" for a in APPS[:6])
SYS = f"""Ești editorul catalogului românesc de aplicații AplicatiiDB.
Primești programe populare care lipsesc din catalog. Pentru fiecare decizi dacă îl adăugăm.

ADĂUGĂM doar programe pe care le-ar căuta un om obișnuit sau un profesionist: browsere, comunicare, birou, foto, video,
muzică, securitate, utilitare, programare (editoare, IDE-uri, unelte cu interfață), jocuri și lansatoare, educație.
RESPINGEM: drivere, biblioteci, pluginuri, fonturi, unelte de linie de comandă, componente de sistem, programe de nișă
extremă, versiuni duplicate (beta, nightly, ediții vechi) ale unor programe deja cunoscute, jocuri individuale obscure,
aplicații de sistem cu nume generic (Calculator, Camera, Image Viewer, Text Editor), extensii pentru GNOME/KDE, orice nu e sigur sau legal (piraterie, cheaturi).
La programare și AI fii strict: doar unelte larg cunoscute (de exemplu un IDE sau un client de baze de date folosit de mulți);
respinge utilitarele mici pentru agenți AI, managerii de configurare, aplicațiile de bară de meniu pentru programatori,
proiectele de câteva luni fără notorietate. Întreabă-te: l-ar căuta un român pe Google? Dacă nu, respinge.

Pentru cele adăugate:
- cat: una dintre {CATS}
- grup: un grup existent al categoriei (de preferat) sau unul nou, scurt, cu litere mici și cratimă. Grupuri existente:
{json.dumps(GROUPS, ensure_ascii=False)}
- pret: g = gratuit complet, f = freemium (gratuit cu plan plătit), p = plătit (doar cu probă)
- os: literele platformelor pe care există oficial, în ordinea Wmlaiw (W=Windows, m=Mac, l=Linux, a=Android, i=iPhone, w=Web).
  Include obligatoriu platformele primite în date.
- site: adresa oficială (https://…); dacă datele au deja un site, folosește-l exact
- descriere: o singură propoziție în română corectă, cu diacritice, 60–140 de caractere, concretă, fără reclamă și fără „cel mai bun”.

Exemple din catalog (nume|cat|grup|pret|os|site|descriere):
{EX}"""
FMT = 'Răspunde DOAR cu JSON: {"aplicatii":[{"nume":"exact ca în listă","ok":true,"cat":"","grup":"","pret":"","os":"","site":"","descriere":""} sau {"nume":"…","ok":false,"motiv":"scurt"}]}'

def ask(model, batch):
    body = {'systemInstruction': {'parts': [{'text': SYS}]},
            'contents': [{'role': 'user', 'parts': [{'text': 'PROGRAME:\n' + json.dumps([{k: v for k, v in c.items() if k not in ('pop', 'fh')} for c in batch], ensure_ascii=False) + '\n\n' + FMT}]}],
            'generationConfig': {'temperature': 0.2, 'responseMimeType': 'application/json', 'maxOutputTokens': 8192}}
    rq = urllib.request.Request(texte.GAPI + model + ':generateContent', data=json.dumps(body).encode(), method='POST',
                                headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(rq, timeout=180) as r:
        raw = json.loads(r.read())
    txt = ''.join(p.get('text', '') for p in raw['candidates'][0]['content']['parts'])
    return json.loads(re.search(r'\{.*\}', txt, re.S).group(0))['aplicatii']

MODELS = texte.gem_models(KEY); dead = set(); answers = {}
for i in range(0, len(C), 15):
    batch = C[i:i + 15]
    for attempt in range(8):
        alive = [m for m in MODELS if m not in dead]
        if not alive: break
        model = alive[0]
        try:
            for r in ask(model, batch): answers[nm(r.get('nume', ''))] = r
            break
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404) or (e.code == 429 and attempt >= 1): dead.add(model)
            print(f'  {model}: HTTP {e.code}', flush=True); time.sleep(15)
        except Exception as e:
            print(f'  {model}: {e}', flush=True); time.sleep(5)
    time.sleep(5)
if not answers:
    print('Gemini nu a răspuns (cota gratuită?) — nu schimb nimic; încerc la următoarea rulare.'); sys.exit(0)

# ---- verificare și scriere ----
added, rej, per = [], [], Counter()
for c in C:
    k = nm(c['nume']); r = answers.get(k)
    if not r: continue                                          # fără răspuns: rămâne candidat luna viitoare
    if not r.get('ok'):
        rej.append(f"{c['nume']}|{(r.get('motiv') or '')[:80]}"); continue
    cat, grp, pret = r.get('cat'), re.sub(r'[^a-z0-9-]', '', (r.get('grup') or '').lower())[:24], r.get('pret')
    os_ = ''.join(ch for ch in 'Wmlaiw' if ch in (r.get('os') or '') or (ch == 'm' and 'Mac' in c['platforme']) or (ch == 'l' and 'Linux' in c['platforme']))
    site, d = (c['site'] or r.get('site') or '').strip(), re.sub(r'\s+', ' ', r.get('descriere') or '').strip()
    bad = (cat not in CATS or not grp or pret not in ('g', 'f', 'p') or not os_ or not re.match(r'https?://[^\s|]+$', site)
           or not 40 <= len(d) <= 170 or '|' in d or not re.search(r'[ăâîșțĂÂÎȘȚ]', d))
    if bad:
        print('  invalid, sar peste:', c['nume'], json.dumps(r, ensure_ascii=False)[:200]); continue
    if per[cat] >= A.per_cat or len(added) >= A.max: continue  # rămâne pentru luna viitoare
    per[cat] += 1
    added.append(f"{c['nume']}|{cat}|{grp}|{pret}|{os_}|{site}|{d}")

if added:
    new = not os.path.exists(OUT)
    with open(OUT, 'a') as f:
        if new: f.write('# Adăugate automat de robotul lunar (build/noi_auto.py). Nume|cat|grup|pret|os|site|descriere\n')
        f.write(f'# {time.strftime("%Y-%m")}\n' + '\n'.join(added) + '\n')
if rej:
    with open(REJ, 'a') as f: f.write('\n'.join(rej) + '\n')
print(f'adăugate: {len(added)}, respinse: {len(rej)}')
for l in added: print('  +', l.split('|')[0], '·', l.split('|')[1])
