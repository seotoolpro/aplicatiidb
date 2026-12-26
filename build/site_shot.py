#!/usr/bin/env python3
"""Captură automată a site-ului oficial pentru aplicațiile fără nicio captură din surse.

  python3 build/site_shot.py --capturi probe/capturi.json --fapte probe/fapte.json --dir probe/site --max 12
"""
import argparse, json, os
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('--capturi', required=True)
ap.add_argument('--fapte', required=True)
ap.add_argument('--dir', required=True)
ap.add_argument('--max', type=int, default=0)
a = ap.parse_args()
R = json.load(open(a.capturi)); F = json.load(open(a.fapte))
todo = [r for r in R if r['src'] == 'site' and F.get(r['i'], {}).get('site')]
if a.max:
    todo = todo[:a.max]
os.makedirs(a.dir, exist_ok=True)
ok = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1366, 'height': 854}, locale='en-US', user_agent=None)
    for r in todo:
        pg = ctx.new_page()
        try:
            pg.goto(F[r['i']]['site'], wait_until='load', timeout=30000)
            pg.wait_for_timeout(2500)
            # închide bannerele de cookie cele mai comune
            for sel in ['button:has-text("Accept all")', 'button:has-text("Accept")', 'button:has-text("I agree")', 'button:has-text("Got it")', '#onetrust-accept-btn-handler']:
                try:
                    pg.locator(sel).first.click(timeout=800); pg.wait_for_timeout(600); break
                except Exception:
                    pass
            f = os.path.join(a.dir, r['i'].replace(':', '-') + '.jpg')
            pg.screenshot(path=f, type='jpeg', quality=72)
            r['shots'] = [{'u': f, 'w': 1366, 'h': 854}]
            ok += 1
        except Exception as e:
            print('eșuat', r['i'], str(e)[:120])
        pg.close()
    b.close()
json.dump(R, open(a.capturi, 'w'), ensure_ascii=False, indent=0)
print('capturi de site făcute: %d din %d' % (ok, len(todo)))
