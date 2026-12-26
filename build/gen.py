import json,os,math,glob
from urllib.parse import urlparse
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../data/raw'
casks={x['token']:x for x in json.load(open(R+'/cask.json'))}
an={i['cask']:int(i['count'].replace(',','')) for i in json.load(open(R+'/cask-an.json'))['items']}
fh={}
for p in (1,2):
    for h in json.load(open(f'{R}/fh-{p}.json'))['hits']: fh[h['app_id']]=h
for f in glob.glob(R+'/as-*.json'):
    d=json.load(open(f)); fh.setdefault(d['id'],{'icon':d.get('icon'),'installs_last_month':0,'is_free_license':d.get('is_free_license')})
def rows(fn,n):
    for l in open(B+'/'+fn):
        l=l.rstrip('\n')
        if l and not l.startswith('#'):
            f=l.split('|'); assert len(f)==n,(fn,f[0]); yield f
CATS=[('browsere','Browsere','🌐','#3b82f6'),('comunicare','Comunicare','💬','#14b8a6'),('birou','Birou și notițe','📝','#6366f1'),
('foto','Foto și design','🎨','#8b5cf6'),('video','Video și audio','🎬','#f43f5e'),('multimedia','Playere și muzică','🎵','#f59e0b'),
('internet','Internet și descărcări','⬇️','#0ea5e9'),('cloud','Cloud și sincronizare','☁️','#06b6d4'),('securitate','Securitate și parole','🔒','#22c55e'),
('utilitare','Utilitare de sistem','🛠️','#64748b'),('dezvoltare','Programare','💻','#0f766e'),('jocuri','Jocuri','🎮','#a855f7'),('educatie','Educație','🎓','#eab308')]
AICATS=[('chat','Chat și text','💬','#14b8a6'),('imagini','Imagini','🎨','#8b5cf6'),('video','Video','🎬','#f43f5e'),('voce','Voce și muzică','🎵','#f59e0b'),
('cod','Cod','⌨️','#3b82f6'),('studiu','Studiu','🎓','#eab308'),('productivitate','Productivitate','⚡','#22c55e'),('afaceri','Afaceri','💼','#f97316')]
cat_ids={c[0] for c in CATS}
apps=[]
for k,(i,n,c,g,p,x,br,fl,wi,site,d) in enumerate(rows('aplicatii.txt',11)):
    assert c in cat_ids,(i,c)
    os_=set(x)
    if br: os_.add('m')
    if fl: os_.add('l')
    if wi: os_.add('W')
    order='WmlaiW'
    o=''.join(ch for ch in 'Wmlaiw' if ch in os_)
    ic=fh.get(fl,{}).get('icon') if fl else None
    dom=urlparse(site).netloc
    pop=math.log10(an.get(br,0)+1)*1.0+math.log10(fh.get(fl,{}).get('installs_last_month',0)*12+1)*0.8 if (br or fl) else 0
    pop+= (200-k)/40   # ordinea din listă = importanța
    a={'i':i,'n':n,'c':c,'g':g,'p':p,'o':o,'s':site,'d':d,'pop':round(pop,2)}
    if ic: a['ic']=ic
    else: a['dm']=dom
    if br and br in casks:
        v=casks[br].get('version');
        if v and v!='latest': a['v']=v.split(',')[0]
    if fl and str(fh.get(fl,{}).get('is_free_license'))=='True': a['oss']=1
    if br: a['br']=br
    if fl: a['fh']=fl
    if wi: a['wg']=wi
    apps.append(a)
ids=[a['i'] for a in apps]; assert len(ids)==len(set(ids))
ai=[{'i':i,'n':n,'f':f,'c':c,'p':p,'ro':int(ro),'s':s,'u':u,'d':d,'dm':urlparse(s).netloc} for i,n,f,c,p,ro,s,u,d in rows('ai.txt',9)]
mac=[{'i':i,'n':n,'u':'https://www.seotoolpro.ro/p/'+pg+'.html','d':d} for i,n,pg,d in rows('mac-proprii.txt',4)]
out={'v':'2026-12-26','cats':CATS,'aicats':AICATS,'apps':apps,'ai':ai,'mac':mac}
js='window.ADB='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';'
open(B+'/date.js','w').write(js)
print(len(apps),len(ai),len(mac),len(js.encode()))
