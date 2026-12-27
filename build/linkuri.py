"""Robot lunar: verifică linkul oficial al fiecărei aplicații și îl corectează când e sigur.

- site mutat pe alt domeniu (redirecționare permanentă 301/308) -> adresa nouă, doar dacă e același brand
  sau domeniul oficial din Homebrew/Flathub;
- link mort (404/410, domeniu care nu mai există) -> linkul oficial din Homebrew sau Flathub, dacă acela merge;
- altfel nu schimbă nimic și trece aplicația în build/raport-linkuri.txt.
Corecturile se scriu în build/linkuri-auto.json și sunt aplicate de gen.py.

  python3 build/linkuri.py
"""
import json, os, re, socket, ssl, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

B = os.path.dirname(os.path.abspath(__file__)); RAW = f'{os.path.dirname(B)}/data/raw'
OUTF, REP = f'{B}/linkuri-auto.json', f'{B}/raport-linkuri.txt'
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15',
      'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8', 'Accept-Language': 'ro,en;q=0.8'}
TWO = {'co', 'com', 'org', 'net', 'gov', 'ac', 'edu'}

def regdom(u):
    h = (urlparse(u).hostname or '').lower()
    p = h.split('.')
    return '.'.join(p[-3:]) if len(p) > 2 and p[-2] in TWO and len(p[-1]) == 2 else '.'.join(p[-2:])
def brand(u): return regdom(u).split('.')[0]
BAD = {'archive.org', 'archive.ph', 'archive.today', 'bit.ly', 'linktr.ee'}       # niciodată ca link oficial
def same_brand(a, b):
    x, y = brand(a), brand(b)
    return x == y or (min(len(x), len(y)) >= 4 and (x in y or y in x))           # getpaint.net -> paint.net, runwayml -> runway

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
OPEN = urllib.request.build_opener(NoRedirect)
CTX = ssl.create_default_context()

def probe(url):
    """-> (stare, url_final). stare: ok | mort | blocat | eroare. Urmează redirecționările și le notează."""
    perm, cur = True, url
    for _ in range(8):
        try:
            r = OPEN.open(urllib.request.Request(cur, headers=UA), timeout=20)
            r.close()
            return ('ok', cur if perm else url)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get('Location'):
                if e.code not in (301, 308): perm = False
                cur = urljoin(cur, e.headers['Location']); continue
            if e.code in (404, 410): return ('mort', cur)
            return ('blocat' if e.code in (401, 403, 405, 406, 429, 451, 503, 520, 521, 522, 523, 525, 526) else 'eroare', cur)
        except urllib.error.URLError as e:
            rs = e.reason
            if isinstance(rs, socket.gaierror): return ('mort', cur)          # domeniul nu mai există
            return ('eroare', cur)
        except Exception:
            return ('eroare', cur)
    return ('eroare', cur)

def check(url, tries=3):
    st = None
    for k in range(tries):
        st = probe(url)
        if st[0] in ('ok', 'blocat'): return st
        time.sleep(4 * (k + 1))
    return st

def main():
    s = open(f'{B}/date.js').read(); D = json.loads(s[s.index('{'):s.rindex('}') + 1])
    items = [x for x in D['apps'] + D['ai'] if x.get('s', '').startswith('http')]
    casks = {x['token']: x for x in json.load(open(f'{RAW}/cask.json'))} if os.path.exists(f'{RAW}/cask.json') else {}
    fixes = json.load(open(OUTF)) if os.path.exists(OUTF) else {}

    def official(x):
        c = []
        if x.get('br') in casks and casks[x['br']].get('homepage'): c.append(casks[x['br']]['homepage'])
        if x.get('fh'):
            try:
                u = json.loads(urllib.request.urlopen(f"https://flathub.org/api/v2/appstream/{x['fh']}", timeout=30).read()).get('urls') or {}
                if u.get('homepage'): c.append(u['homepage'])
            except Exception:
                pass
        return [u for u in dict.fromkeys(c) if u.startswith('http')]

    def job(x):
        url = x['s']; st, fin = check(url)
        if st == 'ok':
            if regdom(fin) != regdom(url):                                   # site mutat pe alt domeniu
                off = official(x)
                if regdom(fin) in BAD: return ('suspect', x, f'redirecționează spre {fin}')
                if same_brand(fin, url) or any(regdom(fin) == regdom(o) for o in off):
                    return ('mutat', x, fin)
                return ('suspect', x, f'redirecționează spre {fin}')
            return ('ok', x, None)
        if st == 'mort':
            for o in official(x):
                if regdom(o) == regdom(url) or regdom(o) in BAD: continue
                if check(o)[0] == 'ok': return ('inlocuit', x, o)
            return ('mort', x, f'nu răspunde ({fin}) și nu am găsit alt link oficial')
        return (st, x, None)                                                 # blocat de protecția site-ului / eroare temporară

    t0 = time.time()
    with ThreadPoolExecutor(24) as ex: res = list(ex.map(job, items))
    n = {}; rep = []
    for st, x, info in res:
        n[st] = n.get(st, 0) + 1
        if st in ('mutat', 'inlocuit'):
            fixes[x['i']] = {'de': x['s'], 'la': info, 'motiv': 'site mutat' if st == 'mutat' else 'link mort, înlocuit cu cel oficial',
                             'data': time.strftime('%Y-%m-%d')}
            rep.append(f"SCHIMBAT  {x['n']}: {x['s']} -> {info}")
        elif st in ('mort', 'suspect'):
            rep.append(f"DE VERIFICAT  {x['n']} ({x['i']}): {info}")
    json.dump(fixes, open(OUTF, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    head = (f"Verificare linkuri {time.strftime('%Y-%m-%d')} — {len(items)} aplicații în {int(time.time() - t0)} s\n"
            f"merg: {n.get('ok', 0)}, schimbate: {n.get('mutat', 0) + n.get('inlocuit', 0)}, de verificat: {n.get('mort', 0) + n.get('suspect', 0)}, "
            f"protejate anti-robot (nu se pot verifica, rămân neschimbate): {n.get('blocat', 0)}, erori temporare: {n.get('eroare', 0)}\n\n")
    open(REP, 'w').write(head + '\n'.join(sorted(rep)) + '\n')
    print(head + '\n'.join(sorted(rep)))

if __name__ == '__main__':
    main()
