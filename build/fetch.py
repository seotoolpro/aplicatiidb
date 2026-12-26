"""Descarcă datele publice folosite de gen.py în data/raw/.

Surse: Homebrew (cask.json + instalări pe 365 de zile), Flathub (top 2500 + appstream
pentru aplicațiile din listă care nu sunt în top) și, opțional, lista ID-urilor winget
(--winget DIR = o copie a depozitului microsoft/winget-pkgs).
Rulat săptămânal de .github/workflows/actualizare.yml.
"""
import json, os, sys, time, subprocess, urllib.request

B = os.path.dirname(os.path.abspath(__file__))
R = os.path.normpath(B + '/../data/raw'); os.makedirs(R, exist_ok=True)
WG = os.path.normpath(B + '/../data/winget-ids.txt')
UA = {'User-Agent': 'AplicatiiDB-catalog/1.0'}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:
            if i == tries - 1: raise
            print('  reîncerc', url, e); time.sleep(5 * (i + 1))


def save(name, data):
    tmp = f'{R}/{name}.tmp'
    json.dump(data, open(tmp, 'w')); os.replace(tmp, f'{R}/{name}')


print('Homebrew…')
cask = get('https://formulae.brew.sh/api/cask.json')
assert len(cask) > 5000, 'cask.json prea mic'
save('cask.json', cask)
an = get('https://formulae.brew.sh/api/analytics/cask-install/365d.json')
assert len(an.get('items', [])) > 5000, 'statistici Homebrew incomplete'
save('cask-an.json', an)

print('Flathub…')
pop = set()
for p in range(1, 11):
    d = get(f'https://flathub.org/api/v2/collection/popular?page={p}&per_page=250')
    assert d.get('hits'), f'Flathub pagina {p} goală'
    pop.update(h['app_id'] for h in d['hits'])
    save(f'fh-{p}.json', d)

# aplicațiile din listă cu ID Flathub care nu sunt în top: appstream individual
need = set()
for l in open(B + '/aplicatii.txt'):
    f = l.rstrip('\n').split('|')
    if len(f) >= 8 and f[7] and not l.startswith('#'): need.add(f[7])
for old in os.listdir(R):
    if old.startswith('as-'): os.remove(f'{R}/{old}')
for i in sorted(need - pop):
    try:
        d = get(f'https://flathub.org/api/v2/appstream/{i}', tries=2)
        if d: save(f'as-{i}.json', d)
    except Exception as e:
        print('  lipsă appstream', i, e)

if '--winget' in sys.argv:
    src = sys.argv[sys.argv.index('--winget') + 1]
    print('winget…')
    out = subprocess.run(['git', '-C', src, 'ls-tree', '-r', '--name-only', 'HEAD', 'manifests'],
                         capture_output=True, text=True, check=True).stdout.split('\n')
    ids = sorted({p.split('/')[2] + '.' + p.split('/')[3] for p in out if p.count('/') >= 5})
    assert len(ids) > 10000, 'listă winget incompletă'
    open(WG + '.tmp', 'w').write('\n'.join(ids) + '\n'); os.replace(WG + '.tmp', WG)
    print('  ', len(ids), 'ID-uri')
print('gata')
