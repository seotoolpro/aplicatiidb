import json,sys,os
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../data/raw'
casks={x['token']:x for x in json.load(open(R+'/cask.json'))}
an={i['cask']:int(i['count'].replace(',','')) for i in json.load(open(R+'/cask-an.json'))['items']}
fh={}
for p in (1,2):
    for h in json.load(open(f'{R}/fh-{p}.json'))['hits']: fh[h['app_id']]=h
wg=set(l.strip().lower() for l in open(R+'/winget-ids.txt'))
bad=[]
for ln in open(B+'/aplicatii.txt'):
    if ln.startswith('#') or not ln.strip(): continue
    f=ln.rstrip('\n').split('|')
    if len(f)!=11: bad.append(('CAMPURI',f[0],len(f))); continue
    i,n,c,g,p,x,br,fl,wi,site,d=f
    if br and br not in casks: bad.append(('brew',i,br))
    if fl and fl not in fh: bad.append(('flathub?',i,fl))
    if wi and not wi.isalnum() and wi.lower() not in wg and '.'.join(wi.split('.')[:2]).lower() not in wg: bad.append(('winget',i,wi))
for b in bad: print(*b)
print(len(bad))
