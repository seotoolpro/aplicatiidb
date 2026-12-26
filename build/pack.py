#!/usr/bin/env python3
"""Un fișier mic pentru fiecare aplicație: capturi + text + detalii (media/a/<id>.json)."""
import json, os, re, sys
d = sys.argv[1]
R = json.load(open(os.path.join(d, 'data', 'capturi.json')))
F = json.load(open(os.path.join(d, 'data', 'fapte.json')))
p = os.path.join(d, 'data', 'texte.json')
T = json.load(open(p)) if os.path.exists(p) else {}
os.makedirs(os.path.join(d, 'a'), exist_ok=True)


def first(*v):
    for x in v:
        if isinstance(x, str) and x.strip():
            return x.strip()
    return None


n = ch = 0
for r in R:
    f = F.get(r['i'], {})
    fl, wg, ap, ms = f.get('flathub') or {}, f.get('winget') or {}, f.get('appstore') or {}, f.get('msstore') or {}
    dev = first(fl.get('dezvoltator'), wg.get('dezvoltator'), ap.get('dezvoltator'), ms.get('dezvoltator'))
    lic = first(wg.get('licenta'), fl.get('licenta'))
    if lic and re.search(r'LicenseRef|proprietary', lic, re.I):
        lic = 'Proprietară'
    o = {'s': [{'u': x['u'], 'w': x.get('w') or 0, 'h': x.get('h') or 0} for x in r['shots'][:4]], 'src': r['src']}
    if dev:
        o['dev'] = dev[:80]
    if lic:
        o['lic'] = lic[:60]
    if r['src'] == 'wikipedia' and r['shots'] and r['shots'][0].get('pg'):
        o['credit'] = r['shots'][0]['pg']
    t = T.get(r['i'])
    if t:
        o['t'] = {k: t[k] for k in ('despre', 'functii', 'pentru', 'avantaje', 'dezavantaje') if k in t}
    fn = os.path.join(d, 'a', r['i'].replace(':', '-') + '.json')
    js = json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    if not os.path.exists(fn) or open(fn, encoding='utf-8').read() != js:
        open(fn, 'w', encoding='utf-8').write(js)
        ch += 1
    n += 1
print('fișiere aplicații: %d (schimbate %d), cu text: %d' % (n, ch, sum(1 for r in R if r['i'] in T)))
