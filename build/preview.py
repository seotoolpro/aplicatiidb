#!/usr/bin/env python3
"""Pagină de previzualizare a probei: capturi pe surse + texte generate."""
import html, json, os, random, sys
d = sys.argv[1]
R = json.load(open(os.path.join(d, 'capturi.json')))
T = json.load(open(os.path.join(d, 'texte.json'))) if os.path.exists(os.path.join(d, 'texte.json')) else {}
rep = open(os.path.join(d, 'raport.txt')).read()
random.seed(7)
E = html.escape
o = ['<!doctype html><meta charset=utf-8><title>Proba capturi</title><style>body{font:15px system-ui;margin:24px;background:#f5f6fa;color:#111}h2{margin-top:36px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.c{background:#fff;border-radius:12px;padding:10px;box-shadow:0 1px 3px #0002}.c img{width:100%;height:170px;object-fit:cover;border-radius:8px;background:#ddd}.c b{display:block;margin-top:6px}.t{background:#fff;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 1px 3px #0002;max-width:900px}pre{background:#fff;padding:12px;border-radius:8px}</style>',
     '<h1>Proba: capturi și texte</h1><pre>' + E(rep) + '</pre>']
for src in ['flathub', 'wikipedia', 'appstore', 'msstore', 'snap', 'site']:
    L = [r for r in R if r['src'] == src]
    if not L:
        continue
    L = L[:8] + random.sample(L[8:], min(8, max(0, len(L) - 8)))
    o.append('<h2>%s (%d exemple)</h2><div class=g>' % (src, len(L)))
    for r in L:
        u = r['shots'][0]['u'] if r['shots'] else ''
        if u and not u.startswith('http'):
            u = os.path.relpath(u, d)
        o.append('<div class=c>%s<b>%s</b></div>' % ('<img loading=lazy src="%s">' % E(u) if u else '<div style="height:170px;background:#eee;border-radius:8px"></div>', E(r['n'])))
    o.append('</div>')
o.append('<h2>Texte generate (%d)</h2>' % len(T))
for i, t in T.items():
    o.append('<div class=t><h3>%s</h3>%s<h4>Funcții principale</h4><ul>%s</ul><h4>Pentru cine</h4><p>%s</p><h4>Avantaje</h4><ul>%s</ul><h4>Dezavantaje</h4><ul>%s</ul></div>' % (
        E(i), ''.join('<p>%s</p>' % E(p) for p in t['despre'].split('\n\n')), ''.join('<li>%s</li>' % E(x) for x in t['functii']),
        E(t['pentru']), ''.join('<li>%s</li>' % E(x) for x in t['avantaje']), ''.join('<li>%s</li>' % E(x) for x in t['dezavantaje'])))
open(os.path.join(d, 'previzualizare.html'), 'w').write('\n'.join(o))
print('previzualizare gata')
