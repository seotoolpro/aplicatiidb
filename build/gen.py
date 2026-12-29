import json,os,math,glob
from urllib.parse import urlparse
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../data/raw'
casks={x['token']:x for x in json.load(open(R+'/cask.json'))}
an={i['cask']:int(i['count'].replace(',','')) for i in json.load(open(R+'/cask-an.json'))['items']}
fh={}
for p in range(1,11):
    for h in json.load(open(f'{R}/fh-{p}.json'))['hits']: fh[h['app_id']]=h
for f in glob.glob(R+'/as-*.json'):
    d=json.load(open(f)); fh.setdefault(d['id'],{'icon':d.get('icon'),'installs_last_month':0,'is_free_license':d.get('is_free_license')})
def rows(fn,n):
    for l in open(B+'/'+fn):
        l=l.rstrip('\n')
        if l and not l.startswith('#'):
            f=l.split('|'); assert len(f)==n,(fn,f[0]); yield f
CATS=[('comunicare','Comunicare','💬','#14b8a6'),('birou','Birou și notițe','📝','#6366f1'),
('foto','Foto și design','🎨','#8b5cf6'),('video','Video și audio','🎬','#f43f5e'),('multimedia','Playere și muzică','🎵','#f59e0b'),
('internet','Internet și browsere','🌐','#0ea5e9'),('cloud','Cloud și sincronizare','☁️','#06b6d4'),('securitate','Securitate și parole','🔒','#22c55e'),
('utilitare','Utilitare de sistem','🛠️','#f97316'),('dezvoltare','Programare','💻','#2563eb'),('jocuri','Jocuri','🎮','#a855f7'),('educatie','Educație','🎓','#eab308')]
AICATS=[('chat','Chat și text','💬','#14b8a6'),('imagini','Imagini','🎨','#8b5cf6'),('video','Video','🎬','#f43f5e'),('voce','Voce și muzică','🎵','#f59e0b'),
('cod','Cod','⌨️','#3b82f6'),('studiu','Studiu','🎓','#eab308'),('productivitate','Productivitate','⚡','#22c55e'),('afaceri','Afaceri','💼','#f97316')]
cat_ids={c[0] for c in CATS}
import re, unicodedata
def nm(x): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',x.lower()))
def slug(x): return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',x.lower()).encode('ascii','ignore').decode())).strip('-')
def dom(u):
    h=urlparse(u).netloc.lower().split(':')[0]
    p=h.split('.'); return '.'.join(p[-3:]) if len(p)>2 and p[-2] in ('co','com','org') and len(p[-1])==2 else '.'.join(p[-2:])
brn={}
for t,x in casks.items():
    for n_ in [x['name'][0], t]: brn.setdefault(nm(n_),[]).append(t)
fhn={}
for k_,h in fh.items():
    if h.get('name'): fhn.setdefault(nm(h['name']),[]).append(k_)
wgn={}
for w in open(B+'/../data/winget-ids.txt'):
    w=w.strip(); pub,_,nme=w.partition('.')
    if nme: wgn.setdefault(nm(nme),[]).append(w); wgn.setdefault(nm(pub+nme),[]).append(w)
SKIP={'Skype','Microsoft Edge WebView2','Gravit Designer','Adobe XD','Thunderbird Lightning','Spotify Podcasts','Infuse Server','Microsoft Teams Free','GIMP Resynthesizer'}
BADID={('Prime Video','wg'),('R-Studio','wg'),('Seer','fh'),('Buffer','fh'),('Color Picker','fh'),('Format Factory','fh'),('Fan Control','fh'),('Deezer','fh'),('Chromium','wg')}
def match_new(n,os_,site):
    d=dom(site) if site else ''
    br=''
    for t in sorted(brn.get(nm(n),[]),key=lambda t:-an.get(t,0)):
        if '@' in t: continue
        if d and dom(casks[t].get('homepage') or '')==d: br=t;break
    fl=''
    c=fhn.get(nm(n),[])
    if len(c)==1 and len(nm(n))>=4: fl=c[0]
    wi=''
    c=list(dict.fromkeys(wgn.get(nm(n),[])))
    if 'W' in os_ and c:
        good=[w for w in c if nm(w.split('.')[0]) in nm(d)] if d else []
        if good: wi=good[0]
        elif len(c)==1 and len(nm(n))>=5: wi=c[0]
    if (n,'fh') in BADID: fl=''
    if (n,'wg') in BADID: wi=''
    return br,fl,wi
# pictograme proprii (cdn/icoane/) pentru aplicațiile doar de telefon, fără pictogramă pe Flathub
ICONS={k:'https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/icoane/'+k+'.png' for k in ('testm','internetguard','az-screen-recorder')}
rowsall=[]
for f in rows('aplicatii.txt',11):
    if f[2]=='browsere': f[2]='internet'
    if f[0]=='skype': f[0]='google-meet'
    rowsall.append((f,True))
import glob as _g
for fn in sorted(_g.glob(B+'/noi-*.txt')):
    for f in rows(os.path.basename(fn),7):
        n,c,g,p,o,site,d=f
        if n in SKIP: continue
        br,fl,wi=match_new(n,o,site)
        rowsall.append(([slug(n),n,c,g,p,o,br,fl,wi,site,d],False))
seen=set(); apps=[]
for k,((i,n,c,g,p,x,br,fl,wi,site,d),cur) in enumerate(rowsall):
    if i in seen or nm(n) in seen: print('DUBLURA',n); continue
    seen.add(i); seen.add(nm(n))
    assert c in cat_ids,(i,c)
    os_=set(x)
    if br: os_.add('m')
    if fl: os_.add('l')
    if wi: os_.add('W')
    o=''.join(ch for ch in 'Wmlaiw' if ch in os_)
    if not site and br: site=casks[br].get('homepage') or ''
    ic=fh.get(fl,{}).get('icon') if fl else None
    pop=math.log10(an.get(br,0)+1)+math.log10(int(fh.get(fl,{}).get('installs_last_month') or 0)*12+1)*0.8
    pop+= (200-k)/40 if cur else 1.2
    a={'i':i,'n':n,'c':c,'g':g,'p':p,'o':o,'s':site,'d':d,'pop':round(pop,2)}
    if i in ICONS: ic=ICONS[i]
    if ic: a['ic']=ic
    else: a['dm']=urlparse(site).netloc
    if br and br in casks:
        v=casks[br].get('version')
        if v and v!='latest': a['v']=v.split(',')[0]
    if fl and str(fh.get(fl,{}).get('is_free_license'))=='True': a['oss']=1
    if br: a['br']=br
    if fl: a['fh']=fl
    if wi: a['wg']=wi
    apps.append(a)
ids=[a['i'] for a in apps]; assert len(ids)==len(set(ids))
ai=[{'i':i,'n':n,'f':f,'c':c,'p':p,'ro':int(ro),'s':s,'u':u,'d':d,'dm':urlparse(s).netloc} for i,n,f,c,p,ro,s,u,d in rows('ai.txt',9)]
mac=[{'i':i,'n':n,'u':'https://www.seotoolpro.ro/p/'+pg+'.html','d':d} for i,n,pg,d in rows('mac-proprii.txt',4)]
# linkuri corectate automat de robotul lunar (build/linkuri.py); se aplică doar cât timp linkul din listă e cel vechi
_LF=B+'/linkuri-auto.json'
if os.path.exists(_LF):
    _L=json.load(open(_LF))
    for x in apps+ai:
        o=_L.get(x['i'])
        if o and x.get('s')==o['de']:
            x['s']=o['la']
            if 'dm' in x: x['dm']=urlparse(o['la']).netloc
import sys as _s; _s.path.insert(0, B); import top as _top
print('TOP', _top.apply(apps))
import datetime
out={'v':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'),'cats':CATS,'aicats':AICATS,'apps':apps,'ai':ai,'mac':mac}
js='window.ADB='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';'
open(B+'/date.js','w').write(js)
print(len(apps),len(ai),len(mac),len(js.encode()))
import collections; print(sorted(collections.Counter(a['c'] for a in apps).items(),key=lambda x:x[1]))
