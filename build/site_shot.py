#!/usr/bin/env python3
"""Captură automată a site-ului oficial pentru aplicațiile fără captură din surse.

Dacă site-ul afișează o pagină de verificare anti-robot, folosește imaginea de
prezentare a site-ului (og:image). Capturile se salvează ca WebP.

  python3 build/site_shot.py --capturi media/data/capturi.json --fapte media/data/fapte.json --dir media/shots [--max N]
"""
import argparse, io, json, os, re, urllib.parse
from PIL import Image
from playwright.sync_api import sync_playwright

BLOCK = re.compile(r'just a moment|verifying|verify you are human|attention required|access denied|are you a robot|'
                   r'captcha|checking your browser|enable javascript and cookies|403 forbidden|cloudflare ray id', re.I)
COOKIES = ['#onetrust-accept-btn-handler', 'button:has-text("Accept all")', 'button:has-text("Accept All")',
           'button:has-text("Allow all")', 'button:has-text("Accept")', 'button:has-text("I agree")',
           'button:has-text("Agree")', 'button:has-text("Got it")', 'button:has-text("OK")']

ap = argparse.ArgumentParser()
ap.add_argument('--capturi', required=True)
ap.add_argument('--fapte', required=True)
ap.add_argument('--dir', required=True)
ap.add_argument('--max', type=int, default=0)
a = ap.parse_args()
R = json.load(open(a.capturi))
F = json.load(open(a.fapte))
os.makedirs(a.dir, exist_ok=True)
adopt = 0
for r in R:  # capturi deja făcute într-o rulare întreruptă
    fid = r['i'].replace(':', '-') + '.webp'
    if r['src'] == 'site' and not r.get('local') and os.path.exists(os.path.join(a.dir, fid)):
        r['shots'], r['local'], r['tried'] = [{'u': 'shots/' + fid, 'w': 1280, 'h': 800}], 1, 1
        adopt += 1
print('capturi de site refolosite:', adopt)
todo = [r for r in R if r['src'] == 'site' and not r.get('local') and not r.get('tried') and F.get(r['i'], {}).get('site')]
if a.max:
    todo = todo[:a.max]
os.makedirs(a.dir, exist_ok=True)
stat = {'site': 0, 'og': 0, 'nimic': 0}


def og_image(pg, base):
    for sel in ['meta[property="og:image"]', 'meta[name="og:image"]', 'meta[name="twitter:image"]', 'meta[property="twitter:image"]']:
        try:
            u = pg.locator(sel).first.get_attribute('content', timeout=500)
        except Exception:
            u = None
        if u:
            return urllib.parse.urljoin(base, u.strip())
    return None


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1366, 'height': 854}, locale='en-US',
                        user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36')
    for k, r in enumerate(todo):
        if k and k % 25 == 0:
            json.dump(R, open(a.capturi, 'w'), ensure_ascii=False, indent=0)
        r['tried'] = 1
        url = F[r['i']]['site']
        pg = ctx.new_page()
        try:
            pg.goto(url, wait_until='load', timeout=35000)
            pg.wait_for_timeout(2500)
            for sel in COOKIES:
                try:
                    pg.locator(sel).first.click(timeout=600)
                    pg.wait_for_timeout(500)
                    break
                except Exception:
                    pass
            text = (pg.title() or '') + ' ' + (pg.locator('body').inner_text(timeout=3000) or '')[:3000]
            short = len(text.split()) < 12
            if BLOCK.search(text[:1500]) or short:
                og = og_image(pg, pg.url)
                if og and og.startswith('http'):
                    r['src'], r['shots'] = 'og', [{'u': og, 'w': 1200, 'h': 630}]
                    stat['og'] += 1
                else:
                    stat['nimic'] += 1
            else:
                png = pg.screenshot(type='png')
                im = Image.open(io.BytesIO(png)).convert('RGB').resize((1280, 800), Image.LANCZOS)
                fid = r['i'].replace(':', '-') + '.webp'
                im.save(os.path.join(a.dir, fid), 'WEBP', quality=62, method=6)
                r['shots'], r['local'] = [{'u': 'shots/' + fid, 'w': 1280, 'h': 800}], 1
                stat['site'] += 1
        except Exception as e:
            stat['nimic'] += 1
            print('eșuat', r['i'], str(e)[:120], flush=True)
        pg.close()
    b.close()
json.dump(R, open(a.capturi, 'w'), ensure_ascii=False, indent=0)
print('capturi site: %(site)d, imagine og: %(og)d, fără imagine: %(nimic)d' % stat, 'din', len(todo))
