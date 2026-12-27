#!/usr/bin/env python3
"""Texte în română generate cu Gemini, doar din faptele adunate de media.py.

  GEMINI_KEY=... python3 build/texte.py --fapte probe/fapte.json --out probe/texte.json --ids vlc,gimp
"""
import argparse, json, os, re, sys, time, urllib.request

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


GAPI = 'https://generativelanguage.googleapis.com/v1beta/'
_MODEL = []


def gem_models(key):
    """Alege automat cele mai noi modele Gemini „flash” disponibile pentru cheie."""
    if _MODEL:
        return _MODEL
    rq = urllib.request.Request(GAPI + 'models?pageSize=200', headers={'x-goog-api-key': key})
    with urllib.request.urlopen(rq, timeout=60) as r:
        L = json.loads(r.read()).get('models', [])
    def ver(n):
        m = re.search(r'gemini-(\d+(?:\.\d+)?)', n)
        return float(m.group(1)) if m else 0
    ok = [m['name'] for m in L if 'generateContent' in m.get('supportedGenerationMethods', [])
          and re.search(r'gemini-[\d.]+-flash', m['name']) and not re.search(r'image|tts|live|audio|thinking|exp|preview|embedding|\d{3}$', m['name'])]
    # fiecare model are cota gratuită proprie: întâi „flash”, apoi „flash-lite”, de la cel mai nou la cel mai vechi
    flash = sorted([n for n in ok if 'lite' not in n], key=ver, reverse=True)
    lite = sorted([n for n in ok if 'lite' in n], key=ver, reverse=True)
    _MODEL.extend((flash[:4] + lite[:3]) or ['models/gemini-2.5-flash'])
    print('modele Gemini:', _MODEL, flush=True)
    return _MODEL


# rezervă gratuită: GitHub Models, prin tokenul automat al GitHub Actions (permisiunea models: read)
GHM = 'https://models.github.ai/inference/chat/completions'
GH_MODELS = ['gh:openai/gpt-4.1-mini', 'gh:openai/gpt-4.1', 'gh:openai/gpt-4o', 'gh:openai/gpt-4o-mini', 'gh:deepseek/deepseek-v3-0324']


def ask_gh(model, facts):
    body = {'model': model[3:], 'temperature': 0.3, 'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': SYS},
                         {'role': 'user', 'content': 'FAPTE:\n' + json.dumps(facts, ensure_ascii=False) + '\n\n' + FORMAT}]}
    rq = urllib.request.Request(GHM, data=json.dumps(body).encode('utf-8'), method='POST',
                                headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(rq, timeout=180) as r:
        c = json.loads(r.read())['choices'][0]['message']['content']
    m = re.search(r'\{.*\}', c, re.S)
    if not m:
        raise ValueError('fără JSON: ' + c[:300])
    return json.loads(m.group(0))


def ask(model, facts, key):
    if model.startswith('gh:'):
        return ask_gh(model, facts)
    body = {'systemInstruction': {'parts': [{'text': SYS}]},
            'contents': [{'role': 'user', 'parts': [{'text': 'FAPTE:\n' + json.dumps(facts, ensure_ascii=False) + '\n\n' + FORMAT}]}],
            'generationConfig': {'temperature': 0.3, 'responseMimeType': 'application/json', 'maxOutputTokens': 8192}}
    rq = urllib.request.Request(GAPI + model + ':generateContent', data=json.dumps(body).encode('utf-8'), method='POST',
                                headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(rq, timeout=180) as r:
        raw = r.read().decode('utf-8', 'replace')
    try:
        c = ''.join(p.get('text', '') for p in json.loads(raw)['candidates'][0]['content']['parts'])
    except Exception:
        raise ValueError('răspuns neașteptat: ' + raw[:300])
    m = re.search(r'\{.*\}', c, re.S)
    if not m:
        raise ValueError('fără JSON: ' + c[:300])
    return json.loads(m.group(0))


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
    ap.add_argument('--minutes', type=float, default=0)
    args = ap.parse_args()
    token = os.environ.get('GEMINI_KEY')
    if not token:
        sys.exit('lipsește secretul GEMINI_KEY')
    # GitHub Models răspunde acum doar „OK” (serviciul nu mai e disponibil pentru tokenul automat), deci rămânem pe Gemini
    MODELS = list(gem_models(token)) + (GH_MODELS if os.environ.get('TEXTE_GH_MODELS') else [])
    print('modele în total:', len(MODELS), flush=True)
    F = json.load(open(args.fapte, encoding='utf-8'))
    out = json.load(open(args.out, encoding='utf-8')) if os.path.exists(args.out) else {}
    if args.ids:
        order = args.ids.split(',')
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import media
        order = [a['i'] for a in media.load_apps()]
    ids = [i for i in order if i in F and i not in out][:args.max]
    print('texte de scris acum: %d (gata deja: %d)' % (len(ids), len(out)), flush=True)
    import threading
    from concurrent.futures import ThreadPoolExecutor
    t0, st, lock = time.time(), {'q429': 0, 'last': 0.0, 'n': 0}, threading.Lock()
    dead, hits = set(), {}

    def pick(attempt):
        alive = [m for m in MODELS if m not in dead]
        return alive[attempt % len(alive)] if alive and attempt >= 2 and len(alive) > 1 else (alive[0] if alive else None)

    def slot():
        # cel mult o cerere la 4 secunde (≈15 pe minut), pe toate firele
        with lock:
            d = st['last'] + 4 - time.time()
            st['last'] = max(time.time(), st['last'] + 4)
        if d > 0:
            time.sleep(d)

    def job(i):
        if (args.minutes and time.time() - t0 > args.minutes * 60) or len(dead) >= len(MODELS):
            return
        facts = clean(F[i])
        for attempt in range(4):
            model = pick(attempt)
            if not model:
                return
            slot()
            try:
                t = ask(model, facts, token)
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf-8', 'replace')[:300].replace(token, '***').replace(os.environ.get('GITHUB_TOKEN') or '\0', '***')
                print(i, model, 'HTTP', e.code, msg, flush=True)
                if e.code == 429:
                    with lock:
                        hits[model] = hits.get(model, 0) + 1
                        if hits[model] >= 3 and model not in dead:
                            dead.add(model)
                            print('cota zilnică atinsă pentru', model, '-> trec la următorul model', flush=True)
                    time.sleep(20)
                elif e.code in (400, 401, 403, 404):
                    with lock:
                        dead.add(model)
                continue
            except Exception as e:
                print(i, model, 'eroare', str(e)[:200], flush=True)
                continue
            err = check(t, F[i]['nume'])
            if not err:
                with lock:
                    hits[model] = 0
                    out[i] = t
                    st['n'] += 1
                    if st['n'] % 20 == 0:
                        json.dump(out, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                print('ok', i, len(t['despre'].split()), 'cuvinte', flush=True)
                return
            print(i, 'respins:', ', '.join(err), flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(job, ids))
    if len(dead) >= len(MODELS):
        print('cota gratuită atinsă la toate modelele; continuă la următoarea rulare')
    json.dump(out, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('texte gata:', len(out))


if __name__ == '__main__':
    main()
