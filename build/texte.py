#!/usr/bin/env python3
"""Texte în română generate cu GitHub Models, doar din faptele adunate de media.py.

  GITHUB_TOKEN=... python3 build/texte.py --fapte probe/fapte.json --out probe/texte.json --ids vlc,gimp
"""
import argparse, json, os, re, sys, time, urllib.request

MODELS = ['openai/gpt-4.1', 'openai/gpt-4.1-mini']
PRET = {'g': 'gratuită', 'f': 'are variantă gratuită, cu funcții plătite', 'p': 'cu plată'}
OSN = {'W': 'Windows', 'm': 'Mac', 'l': 'Linux', 'a': 'Android', 'i': 'iPhone/iPad', 'w': 'web (browser)'}

SYS = ('Ești redactor pentru AplicatiiDB, un catalog românesc de aplicații. Scrii exclusiv pe baza FAPTELOR primite. '
       'Nu inventa funcții, prețuri, versiuni, date, cifre, premii sau comparații care nu reies clar din fapte. '
       'Dacă un fapt lipsește, nu îl menționa. Scrii în limba română corectă, cu diacritice (ș și ț cu virgulă), '
       'pe înțelesul oricui, ton prietenos și clar, fără superlative goale („cel mai bun”, „revoluționar”), fără linkuri, '
       'fără emoji, fără Markdown. Numele aplicației și termenii tehnici consacrați rămân netraduși.')

FORMAT = ('Răspunde DOAR cu un obiect JSON valid, cu cheile:\n'
          '"despre": două paragrafe separate prin \\n\\n, în total 130-200 de cuvinte: ce este aplicația, ce problemă rezolvă, cum se folosește în linii mari;\n'
          '"functii": listă de 5-6 funcții principale, fiecare o propoziție scurtă (maximum 14 cuvinte), care începe cu literă mare;\n'
          '"pentru": 1-2 propoziții despre cui i se potrivește;\n'
          '"avantaje": listă de 3 avantaje scurte;\n'
          '"dezavantaje": listă de 2 limitări scurte, doar dacă reies din fapte (de ex. sistemele pe care nu există, preț, funcții doar în varianta plătită); listă goală dacă nu reies.')


def clean(f):
    f = dict(f)
    f['pret'] = PRET.get(f.get('pret'), f.get('pret'))
    f['sisteme'] = ', '.join(OSN[c] for c in (f.get('sisteme') or '') if c in OSN)
    return {k: v for k, v in f.items() if v not in (None, '', [], {})}


ENDPOINTS = [('https://models.github.ai/inference/chat/completions', lambda m: m,
              {'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}),
             ('https://models.inference.ai.azure.com/chat/completions', lambda m: m.split('/')[-1], {'Accept': 'application/json'})]


def ask(model, facts, token):
    last = None
    for url, mname, hdr in ENDPOINTS:
        body = {'model': mname(model), 'temperature': 0.3, 'response_format': {'type': 'json_object'},
                'messages': [{'role': 'system', 'content': SYS},
                             {'role': 'user', 'content': 'FAPTE:\n' + json.dumps(facts, ensure_ascii=False) + '\n\n' + FORMAT}]}
        rq = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), method='POST', headers={
            'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json',
            'User-Agent': 'AplicatiiDB-catalog/1.0', **hdr})
        try:
            with urllib.request.urlopen(rq, timeout=120) as r:
                raw, code, ctype = r.read().decode('utf-8', 'replace'), r.status, r.headers.get('Content-Type')
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise
            last = '%s HTTP %s %s' % (url, e.code, e.read().decode('utf-8', 'replace')[:200])
            continue
        except Exception as e:
            last = '%s %s' % (url, e)
            continue
        try:
            c = json.loads(raw)['choices'][0]['message']['content']
        except Exception:
            last = '%s %s %s răspuns: %r' % (url, code, ctype, raw[:200])
            print('  ', last, flush=True)
            continue
        m = re.search(r'\{.*\}', c or '', re.S)
        if not m:
            raise ValueError('fără JSON în răspuns: ' + (c or '')[:300])
        return json.loads(m.group(0))
    raise ValueError(last)


def check(t, name):
    err = []
    d = t.get('despre') or ''
    n = len(d.split())
    if not 100 <= n <= 260:
        err.append('despre are %d cuvinte' % n)
    if not isinstance(t.get('functii'), list) or not 4 <= len(t['functii']) <= 7:
        err.append('functii')
    if not isinstance(t.get('avantaje'), list) or len(t['avantaje']) < 2:
        err.append('avantaje')
    if not isinstance(t.get('dezavantaje'), list):
        err.append('dezavantaje')
    if not t.get('pentru'):
        err.append('pentru')
    allt = json.dumps(t, ensure_ascii=False)
    if re.search(r'https?://|www\.|[*#]{2}', allt):
        err.append('linkuri/markdown')
    if not re.search(r'[ăâîșț]', allt):
        err.append('fără diacritice')
    if re.search(r'[şţ]', allt):
        for a, b in (('ş', 'ș'), ('ţ', 'ț'), ('Ş', 'Ș'), ('Ţ', 'Ț')):
            for k in t:
                t[k] = json.loads(json.dumps(t[k], ensure_ascii=False).replace(a, b))
    if name.lower().split()[0] not in d.lower():
        err.append('numele lipsește din text')
    return err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fapte', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--ids', default='')
    ap.add_argument('--max', type=int, default=40)
    args = ap.parse_args()
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        sys.exit('lipsește GITHUB_TOKEN')
    F = json.load(open(args.fapte, encoding='utf-8'))
    out = json.load(open(args.out, encoding='utf-8')) if os.path.exists(args.out) else {}
    ids = [i for i in (args.ids.split(',') if args.ids else F.keys()) if i in F and i not in out][:args.max]
    for i in ids:
        facts = clean(F[i])
        for attempt in range(4):
            model = MODELS[0] if attempt < 2 else MODELS[1]
            try:
                t = ask(model, facts, token)
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf-8', 'replace')[:300]
                print(i, model, 'HTTP', e.code, msg, flush=True)
                if e.code == 429:
                    time.sleep(65 if attempt < 3 else 0)
                continue
            except Exception as e:
                print(i, model, 'eroare', e, flush=True)
                continue
            err = check(t, F[i]['nume'])
            if not err:
                t['_m'] = model.split('/')[-1]
                out[i] = t
                print('ok', i, len(t['despre'].split()), 'cuvinte', flush=True)
                break
            print(i, 'respins:', ', '.join(err), flush=True)
        json.dump(out, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        time.sleep(7)
    print('texte gata:', len(out))


if __name__ == '__main__':
    main()
