#!/usr/bin/env python3
"""Capturi de ecran și fapte pentru fiecare aplicație (rulează pe GitHub Actions).

Surse, în ordine: Flathub -> Wikipedia/Wikidata -> App Store -> Microsoft Store -> Snapcraft.
Ce rămâne fără captură este marcat 'site' (robotul face captură la site-ul oficial).

  python3 build/media.py --out probe [--winget /tmp/winget] [--limit N]
"""
import argparse, json, os, re, sys, threading, time, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

B = os.path.dirname(os.path.abspath(__file__))
UA = 'AplicatiiDB-catalog/1.0 (+https://aplicatiidb.blogspot.com/)'
MINW = 600


def nm(x):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', (x or '').lower()))


def dom(u):
    h = urllib.parse.urlparse(u or '').netloc.lower().split(':')[0]
    if h.startswith('www.'):
        h = h[4:]
    p = h.split('.')
    return '.'.join(p[-3:]) if len(p) > 2 and p[-2] in ('co', 'com', 'org') and len(p[-1]) == 2 else '.'.join(p[-2:])


def base(u):
    d = dom(u)
    return d.split('.')[0] if d else ''


def get(url, hdr=None, tries=3, raw=False):
    for k in range(tries):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json', **(hdr or {})})
            with urllib.request.urlopen(rq, timeout=25) as r:
                b = r.read()
                return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 410):
                return None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    return None


class Throttle:
    def __init__(self, gap):
        self.gap, self.t, self.l = gap, 0, threading.Lock()

    def wait(self):
        with self.l:
            d = self.t + self.gap - time.time()
            if d > 0:
                time.sleep(d)
            self.t = time.time()


ITUNES = Throttle(3.2)   # API-ul Apple permite ~20 cereri/minut
WIKI = Throttle(0.15)


def strip_html(s):
    s = re.sub(r'<li>', '\n- ', s or '')
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'[ \t]+', ' ', re.sub(r'\n\s*', '\n', s)).strip()


# ---------- surse ----------

def src_flathub(a, F):
    if not a.get('fh'):
        return None
    j = get('https://flathub.org/api/v2/appstream/' + urllib.parse.quote(a['fh']))
    if not j:
        return None
    F['flathub'] = {'summary': j.get('summary'), 'descriere': strip_html(j.get('description'))[:2500],
                    'dezvoltator': j.get('developer_name'), 'licenta': j.get('project_license')}
    out = []
    for s in j.get('screenshots') or []:
        best = None
        sz = s.get('sizes') or []
        sz = [(k.split('x') + [u]) for k, u in sz.items()] if isinstance(sz, dict) else [(x.get('width'), x.get('height'), x.get('src')) for x in sz]
        for w, h, u in sz:
            try:
                w, h = int(w), int(h)
            except Exception:
                continue
            if u and w >= MINW and (best is None or abs(w - 1248) < abs(best[0] - 1248)):
                best = (w, h, u)
        if best:
            out.append({'u': best[2], 'w': best[0], 'h': best[1]})
    return out[:4] or None


def src_wiki(a, F):
    WIKI.wait()
    q = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': a['n'] + ' software', 'gsrlimit': 4,
        'prop': 'pageprops|extracts', 'ppprop': 'wikibase_item', 'exintro': 1, 'explaintext': 1, 'exlimit': 4}))
    pages = sorted(((q or {}).get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 9))
    ids = [p['pageprops']['wikibase_item'] for p in pages if p.get('pageprops', {}).get('wikibase_item')]
    if not ids:
        return None
    WIKI.wait()
    w = get('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode({
        'action': 'wbgetentities', 'format': 'json', 'ids': '|'.join(ids), 'props': 'claims'}))
    ad = dom(a.get('s'))
    for p in pages:
        e = ((w or {}).get('entities') or {}).get(p.get('pageprops', {}).get('wikibase_item'))
        if not e:
            continue
        cl = e.get('claims', {})
        sites = [dom(c['mainsnak'].get('datavalue', {}).get('value', '')) for c in cl.get('P856', [])]
        if ad not in sites:
            continue
        F['wikipedia'] = {'titlu': p.get('title'), 'extras': (p.get('extract') or '')[:2000]}
        files = [c['mainsnak'].get('datavalue', {}).get('value', '') for c in cl.get('P18', [])]
        files = [f for f in files if f and not re.search(r'logo|icon|\.svg$', f, re.I)]
        out = []
        for f in files[:3]:
            WIKI.wait()
            i = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({
                'action': 'query', 'format': 'json', 'titles': 'File:' + f, 'prop': 'imageinfo|categories',
                'iiprop': 'url|size', 'iiurlwidth': 1280, 'cllimit': 50}))
            for pg in ((i or {}).get('query') or {}).get('pages', {}).values():
                ii = (pg.get('imageinfo') or [{}])[0]
                cats = ' '.join(c.get('title', '') for c in pg.get('categories') or [])
                # doar capturi de ecran reale (nu clădiri, oameni sau logo-uri)
                if not re.search(r'screenshot|screen shot|captur', f + ' ' + cats, re.I):
                    continue
                if ii.get('width', 0) >= MINW:
                    tw = ii.get('thumbwidth') or ii['width']
                    out.append({'u': ii.get('thumburl') or ii['url'], 'w': tw,
                                'h': ii.get('thumbheight') or ii['height'], 'lic': 'commons', 'pg': ii.get('descriptionurl')})
        return out or None
    return None


def apple_big(u):
    """URL-urile Apple cer o miniatură (ex. 320x480bb.jpg); cerem varianta mare."""
    m = re.search(r'/(\d+)x(\d+)\w*\.(?:png|jpg|jpeg|webp)$', u or '')
    if not m or re.search(r'/\d+x0w\.jpg$', u):
        return None
    w, h = int(m.group(1)), int(m.group(2))
    big = re.findall(r'(\d{3,4})x(\d{3,4})', u[:m.start()])
    if big:
        w, h = int(big[-1][0]), int(big[-1][1])
    tw = 1280 if w >= h else 640
    return {'u': u[:m.start()] + '/%dx0w.jpg' % tw, 'w': tw, 'h': round(tw * h / max(w, 1))}


def src_appstore(a, F):
    o = a.get('o', '')
    ents = (['macSoftware', 'software'] if 'm' in o else ['software'])
    ab = base(a.get('s'))
    for ent, ctry in [(e, c) for e in ents for c in ('us', 'gb')]:
        ITUNES.wait()
        j = get('https://itunes.apple.com/search?' + urllib.parse.urlencode({'term': a['n'], 'entity': ent, 'limit': 10, 'country': ctry}))
        for r in (j or {}).get('results', []):
            tn, n0 = nm(r.get('trackName', '')), nm(a['n'])
            first = nm(a['n'].split()[0]) if a['n'].split() else n0
            same_firm = ab and len(ab) > 2 and base(r.get('sellerUrl')) == ab
            no_seller = not r.get('sellerUrl')
            ok = tn == n0 or (tn.startswith(n0) and (same_firm or no_seller or dom(r.get('sellerUrl')) == dom(a.get('s')))) or (
                same_firm and len(first) >= 4 and tn.startswith(first))
            if not ok:
                continue
            F.setdefault('appstore', {'dezvoltator': r.get('sellerName'), 'descriere': (r.get('description') or '')[:2000],
                                      'pret': r.get('formattedPrice'), 'gen': r.get('primaryGenreName')})
            if ent == 'macSoftware' and r.get('kind') != 'mac-software':
                continue
            out = []
            for u in (r.get('screenshotUrls') or []) + (r.get('ipadScreenshotUrls') or []):
                x = apple_big(u)
                if x:
                    out.append(x)
            land = [x for x in out if x['w'] > x['h']]
            if 'm' in a['o'] and land:
                out = land
            if out:
                return out[:4]
    return None


MSE = 'https://storeedgefd.dsx.mp.microsoft.com/v9.0/'


def post_json(url, data):
    for k in range(3):
        try:
            rq = urllib.request.Request(url, data=json.dumps(data).encode(), headers={'Content-Type': 'application/json', 'User-Agent': UA})
            with urllib.request.urlopen(rq, timeout=25) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    return None


def ms_potrivit(a, p):
    """Produsul din Microsoft Store e chiar aplicația noastră: același nume și, când îl știm, același dezvoltator."""
    if nm(p.get('Title')) != nm(a['n']):
        return False
    pub = nm(p.get('PublisherName'))
    if not pub:
        return False
    # dezvoltatorul trebuie să se potrivească cu editorul din winget sau cu domeniul site-ului oficial
    semne = []
    wg = a.get('wg') or ''
    if '.' in wg and not re.match(r'^[A-Z0-9]{12,14}$', wg):
        semne.append(nm(wg.split('.')[0]))
    d = dom(a.get('s') or '')
    if d:
        semne.append(nm(re.sub(r'^(www|get|app|apps)\.', '', d).split('.')[0]))
    semne = [x for x in semne if len(x) >= 3]
    if not semne:
        return False
    return any(x[:5] in pub or pub[:5] in x for x in semne) or 'microsoft' in pub and any('microsoft' in x for x in semne)


def src_msstore(a, F):
    if not re.search('[Ww]', a.get('o', '')):
        return None
    pid = a['wg'] if re.match(r'^[A-Z0-9]{12,14}$', a.get('wg') or '') else None
    if not pid:
        j = post_json(MSE + 'manifestSearch', {'Query': {'KeyWord': a['n'], 'MatchType': 'Substring'}})
        n0 = nm(a['n'])
        cand = [(nm(d.get('PackageName')), d.get('PackageIdentifier')) for d in ((j or {}).get('Data') or [])]
        cand = [c for c in cand if re.match(r'^[A-Z0-9]{12,14}$', c[1] or '')]
        # doar numele exact: „Fing” nu e „Finger Paint”, „Git” nu e „GitHub Copilot”
        pid = next((p for t, p in cand if t == n0), None)
    if not pid:
        return None
    p = (get(MSE + 'products/%s?market=US&locale=en-US&deviceFamily=Windows.Desktop' % pid) or {}).get('Payload') or {}
    if not ms_potrivit(a, p):
        return None
    if p.get('PublisherName'):
        F.setdefault('msstore', {'dezvoltator': p.get('PublisherName'), 'descriere': (p.get('Description') or '')[:2000]})
    out = [{'u': im['Url'], 'w': im.get('Width'), 'h': im.get('Height')} for im in p.get('Images') or []
           if im.get('ImageType') == 'screenshot' and (im.get('Width') or 0) >= MINW and im.get('Url', '').startswith('https://')]
    return out[:4] or None


def src_snap(a, F):
    if 'l' not in a.get('o', ''):
        return None
    j = get('https://api.snapcraft.io/v2/snaps/find?' + urllib.parse.urlencode({'q': a['n'], 'fields': 'title,media,website,summary'}),
            {'Snap-Device-Series': '16'})
    for r in (j or {}).get('results', []):
        s = r.get('snap', {})
        if nm(s.get('title')) != nm(a['n']):
            continue
        out = [{'u': m['url'], 'w': m.get('width') or 0, 'h': m.get('height') or 0}
               for m in s.get('media') or [] if m.get('type') == 'screenshot' and (m.get('width') or MINW) >= MINW]
        if out:
            return out[:4]
    return None


GH = Throttle(0.8)


def gh_repo(a, F):
    hb = F.get('homebrew') or {}
    for u in [a.get('s') or '', ((F.get('winget') or {}).get('sursa') or ''), hb.get('homepage') or '', hb.get('url') or '']:
        m = re.match(r'https?://(?:www\.)?github\.com/([\w.-]+)/([\w.-]+)', u)
        if m:
            return m.group(1), m.group(2).removesuffix('.git')
    return None


def img_size(url):
    try:
        from PIL import Image
        import io
        b = get(url, {'Accept': 'image/*'}, tries=2, raw=True)
        if not b or len(b) > 12e6:
            return 0, 0
        return Image.open(io.BytesIO(b)).size
    except Exception:
        return 0, 0


def src_readme(a, F):
    rp = gh_repo(a, F)
    if not rp:
        return None
    GH.wait()
    hdr = {'Accept': 'application/vnd.github.raw'}
    if os.environ.get('GITHUB_TOKEN'):
        hdr['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    meta = get('https://api.github.com/repos/%s/%s/readme' % rp, {k: v for k, v in hdr.items() if k != 'Accept'})
    if not meta or not meta.get('download_url'):
        return None
    txt = (get(meta['download_url'], {'Accept': 'text/plain'}, raw=True) or b'').decode('utf-8', 'ignore')
    root = meta['download_url'].rsplit('/', 1)[0] + '/'
    urls = re.findall(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)', txt) + re.findall(r'<img[^>]+src=["\']([^"\']+)', txt, re.I)
    out, seen = [], set()
    for u in urls:
        if re.search(r'shields\.io|badge|\.svg(\?|$)|logo|icon|banner|sponsor|donate|paypal|ko-fi|patreon|star-history|contrib|avatar|\.gif(\?|$)', u, re.I):
            continue
        u = urllib.parse.urljoin(root, u)
        u = re.sub(r'^https://github\.com/([^/]+)/([^/]+)/(?:blob|raw)/', r'https://raw.githubusercontent.com/\1/\2/', u)
        if u in seen or not u.startswith('https://'):
            continue
        seen.add(u)
        w, h = img_size(u)
        if w >= MINW and h >= 300 and w / max(h, 1) < 3.2:
            out.append({'u': u, 'w': w, 'h': h})
        if len(out) >= 4 or len(seen) >= 10:
            break
    return out or None


SOURCES = [('flathub', src_flathub), ('wikipedia', src_wiki), ('msstore', src_msstore), ('appstore', src_appstore), ('snap', src_snap), ('readme', src_readme)]


def winget_facts(a, wdir):
    if not (wdir and a.get('wg')):
        return None
    import subprocess
    parts = a['wg'].split('.')
    base = 'manifests/%s/%s' % (parts[0][0].lower(), '/'.join(parts))
    try:
        ls = subprocess.run(['git', '-C', wdir, 'ls-tree', '--name-only', 'HEAD', base + '/'], capture_output=True, text=True, timeout=60).stdout.split()
        vers = [v.rsplit('/', 1)[-1] for v in ls if re.match(r'^[\d.]+$', v.rsplit('/', 1)[-1])]
        if not vers:
            return None
        v = sorted(vers, key=lambda x: [int(y) for y in x.split('.') if y.isdigit()])[-1]
        y = subprocess.run(['git', '-C', wdir, 'show', 'HEAD:%s/%s/%s.locale.en-US.yaml' % (base, v, a['wg'])],
                           capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None
    if not y:
        return None
    import yaml
    try:
        m = yaml.safe_load(y) or {}
    except Exception:
        return None
    return {k: m.get(K) for k, K in [('dezvoltator', 'Publisher'), ('licenta', 'License'), ('scurt', 'ShortDescription'),
                                     ('descriere', 'Description'), ('etichete', 'Tags'), ('versiune', 'PackageVersion'), ('sursa', 'PublisherUrl')] if m.get(K)}


def one(a, args, brew):
    F = {'nume': a['n'], 'site': a.get('s'), 'sisteme': a.get('o'), 'pret': a.get('p'), 'categorie': a.get('c'),
         'open_source': bool(a.get('oss')), 'descriere_ro': a.get('d'), 'versiune': a.get('v')}
    if a.get('br') and brew.get(a['br']):
        F['homebrew'] = brew[a['br']]
    wf = winget_facts(a, args.winget)
    if wf:
        F['winget'] = wf
    res = {'i': a['i'], 'n': a['n'], 'src': 'site', 'shots': []}
    for name, fn in SOURCES:
        if args.only_cheap and name == 'appstore':
            continue
        try:
            sh = fn(a, F)
        except Exception as e:
            print('eroare', name, a['i'], e, file=sys.stderr)
            sh = None
        if sh:
            res['src'], res['shots'] = name, sh
            break
    # faptele din Wikipedia ajută textele chiar dacă imaginea vine din altă sursă
    if 'wikipedia' not in F and res['src'] != 'wikipedia':
        try:
            src_wiki(a, F)
        except Exception:
            pass
    return res, F


def load_apps():
    s = open(os.path.join(B, 'date.js'), encoding='utf-8').read()
    D = json.loads(s[s.index('{'):s.rindex('}') + 1])
    apps = sorted(D['apps'], key=lambda x: -x['pop'])
    for x in D['ai']:
        apps.append({'i': 'ai:' + x['i'], 'n': x['n'], 's': x['s'], 'o': 'w', 'p': x['p'], 'c': 'ai', 'd': x['d'], 'pop': 0})
    return apps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='probe')
    ap.add_argument('--winget')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--only-cheap', action='store_true')
    ap.add_argument('--max-new', type=int, default=0, help='câte aplicații noi/de refăcut într-o rulare')
    args = ap.parse_args()
    apps = load_apps()
    if args.limit:
        apps = apps[:args.limit]
    brew = {}
    try:
        for c in json.load(open(os.path.join(B, '..', 'data', 'raw', 'cask.json'))):
            brew[c['token']] = {'descriere': c.get('desc'), 'versiune': c.get('version'), 'url': c.get('url'), 'homepage': c.get('homepage')}
    except Exception as e:
        print('fără cask.json', e)
    os.makedirs(args.out, exist_ok=True)
    pc, pf = os.path.join(args.out, 'capturi.json'), os.path.join(args.out, 'fapte.json')
    OLD = {r['i']: r for r in json.load(open(pc))} if os.path.exists(pc) else {}
    FACTS = json.load(open(pf)) if os.path.exists(pf) else {}
    byid = {a['i']: a for a in apps}
    for r in OLD.values():
        if r['src'] == 'appstore':
            r['shots'] = [apple_big(x['u']) or x for x in r['shots']]
    # de refăcut: aplicații noi și capturi App Store de iPhone la aplicații de Mac
    todo = [a for a in apps if a['i'] not in OLD or a['i'] not in FACTS or (
        OLD[a['i']]['src'] == 'appstore' and 'm' in a.get('o', '') and OLD[a['i']]['shots'] and
        OLD[a['i']]['shots'][0]['w'] < OLD[a['i']]['shots'][0]['h']) or (
        OLD[a['i']]['src'] == 'wikipedia' and OLD[a['i']].get('wv') != 2) or (
        OLD[a['i']]['src'] in ('site', 'og') and OLD[a['i']].get('rv') != 5)]
    if args.max_new:
        todo = todo[:args.max_new]
    print('de verificat: %d din %d' % (len(todo), len(apps)), flush=True)
    t0, done, lock = time.time(), [0], threading.Lock()

    def job(a):
        r, f = one(a, args, brew)
        with lock:
            old = OLD.get(a['i'])
            if r['src'] == 'site':
                r['rv'] = 5
            if r['src'] == 'wikipedia':
                r['wv'] = 2
            OLD[a['i']] = r
            FACTS[a['i']] = f
            done[0] += 1
            if done[0] % 50 == 0:
                print('%d/%d  %.0fs' % (done[0], len(todo), time.time() - t0), flush=True)

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(job, todo))
    R = [OLD[a['i']] for a in apps if a['i'] in OLD]
    json.dump(R, open(pc, 'w'), ensure_ascii=False, indent=0)
    json.dump({k: v for k, v in FACTS.items() if k in byid}, open(pf, 'w'), ensure_ascii=False)
    cnt = {}
    for r in R:
        cnt[r['src']] = cnt.get(r['src'], 0) + 1
    rep = ['Aplicații: %d (verificate acum %d, în %.0f s)' % (len(R), len(todo), time.time() - t0)]
    for k in ['flathub', 'wikipedia', 'appstore', 'msstore', 'snap', 'readme', 'site', 'og']:
        rep.append('  %-10s %5d  (%.1f%%)' % (k, cnt.get(k, 0), 100.0 * cnt.get(k, 0) / max(1, len(R))))
    print('\n'.join(rep))
    open(os.path.join(args.out, 'raport.txt'), 'w').write('\n'.join(rep) + '\n')


if __name__ == '__main__':
    main()
