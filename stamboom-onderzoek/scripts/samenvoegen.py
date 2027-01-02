#!/usr/bin/env python3
"""Voegt het resultaat van een zoeker (JSON) in de boom: python3 samenvoegen.py zoekers/naam.json

Vult alleen lege velden, slaat levenden over, eist bronnen en maakt eerst een kopie in oud/.
Formaat: zie references/zoekers.md.
"""
import json,re,sys,os,shutil,time,unicodedata
os.chdir(os.environ.get('STAMBOOM') or os.getcwd())
os.makedirs('oud',exist_ok=True)
def L(n): return json.load(open(f'data/{n}.json',encoding='utf-8')) if os.path.exists(f'data/{n}.json') else ([] if n=='verhalen' else {})
def S(n,d):
    if isinstance(d,dict) and all(k.isdigit() for k in d): d=dict(sorted(d.items(),key=lambda x:int(x[0])))
    json.dump(d,open(f'data/{n}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
A=json.load(open(sys.argv[1],encoding='utf-8'))
bk=f'oud/voor_{os.path.basename(sys.argv[1]).split(".")[0]}_{time.strftime("%H%M%S")}'; os.makedirs(bk,exist_ok=True)
for f in os.listdir('data'):
    if f.endswith('.json'): shutil.copy('data/'+f,bk)
P=L('personen');K=L('ouders_alleen_naam');H=L('huwelijken');V=L('verhalen');B=L('broers_zussen');D=L('details')
cap=lambda s:s[:1].upper()+s[1:]
# een bron is een link, of '' met 'niet gelinkt' in het label (de pagina noemt levenden)
goed=lambda u,l='':str(u).startswith('http') or (u=='' and 'niet gelinkt' in str(l))
jr=lambda s:(lambda m:int(m[1]) if m else None)(re.search(r'(\d{4})',str(s or '')))
n=dict(beroep=0,adres=0,weetje=0,veld=0,nieuw=0,bz=0,verhaal=0,alleen=0); weg=[]
def bron(p,u,l):
    if not goed(u,l): return
    if u and any(u.startswith(x[0]) or x[0].startswith(u) for x in p['bronnen'] if x[0]): return
    if [u,cap(l or 'Bron')] not in p['bronnen']: p['bronnen'].append([u,cap(l or 'Bron')])
for k,v in (A.get('personen') or {}).items():
    if k in P:
        p=P[k]
        if p.get('levend'): continue
        for f in ('geb','overl','plaats','beroep'):
            if v.get(f) and not p[f]: p[f]=v[f]; n['veld']+=1
        for u,l in v.get('bronnen',[]): bron(p,u,l)
    else:
        if int(k)>1 and str(int(k)//2) not in P and str(int(k)//2) not in A.get('personen',{}): weg.append((k,'kind ontbreekt')); continue
        q={x:v.get(x,'') or '' for x in ('naam','geb','overl','plaats','beroep','feit','status')}; q['bronnen']=[[u,cap(l)] for u,l in v.get('bronnen',[]) if goed(u,l)]
        if not q['bronnen']: weg.append((k,'nieuwe persoon zonder bron',q['naam'])); continue
        P[k]=q; n['nieuw']+=1; K.pop(str(int(k)//2),None) if (str(int(k)//2*2) in P and str(int(k)//2*2+1) in P) else None
for k,v in (A.get('aanvullingen') or {}).items():
    if k not in P or P[k].get('levend'): weg.append((k,'niet in boom of levend')); continue
    p=P[k]
    for soort in ('beroep','adres'):
        for r in v.get(soort,[]):
            if len(r)<3 or not goed(r[2],r[3] if len(r)>3 else ''): weg.append((k,soort,'geen bron',r[:2])); continue
            r=[str(r[0]),r[1],r[2],cap(r[3] if len(r)>3 else 'Bron')]
            if soort=='adres' and (not jr(r[0]) or jr(r[0])>1950): weg.append((k,'adres zonder jaar of na 1950',r[:2])); continue
            l=D.setdefault(k,{}).setdefault(soort,[])
            if all((x[0],x[1].lower())!=(r[0],r[1].lower()) for x in l): l.append(r); n[soort]+=1
            if len(l)>1: l.sort(key=lambda x:jr(x[0]) or 0)
    for r in v.get('weetje',[]):
        if len(r)<2 or not goed(r[1],r[2] if len(r)>2 else ''): weg.append((k,'weetje zonder bron',r[:1])); continue
        r=[r[0],r[1],cap(r[2] if len(r)>2 else 'Bron')]
        l=D.setdefault(k,{}).setdefault('weetje',[])
        if all(x[0]!=r[0] for x in l): l.append(r); n['weetje']+=1
    for f in ('geb','overl','plaats'):
        r=v.get(f)
        if not r: continue
        if not p[f] or (f!='plaats' and p[f].startswith('±') and not r[0].startswith('±')): p[f]=r[0]; n['veld']+=1; bron(p,r[1] if len(r)>1 else '',r[2] if len(r)>2 else '')
        elif p[f]!=r[0]: weg.append((k,f,'verschil: nu',p[f],'vondst',r[0]))
    if not p['beroep'] and k in D and D[k].get('beroep'):
        u=[]
        for x in D[k]['beroep']:
            w=x[1].split(' (')[0].split(', ')[0].strip()
            if w and w.lower() not in [y.lower() for y in u] and len(w)<40: u.append(w)
        p['beroep']=', '.join(u[:3]); n['veld']+=1
for k,v in (A.get('alleen_naam') or {}).items():
    if k in P and k not in K and str(2*int(k)) not in P and str(2*int(k)+1) not in P and any(v): K[k]=v; n['alleen']+=1
for k,h in (A.get('huwelijken') or {}).items():
    if k in P: H.setdefault(k,re.sub(r'^((?:\d{1,2} \w+ )?\d{4}) ',r'\1, ',h))
for k,v in (A.get('broers_zussen') or {}).items():
    if k not in P or P[k].get('levend'): weg.append((k,'broers/zussen: niet in boom')); continue
    e=B.setdefault(k,{'l':[],'h':0}); heb={(x[0].lower(),jr(x[1])) for x in e['l']}; levend=0
    for x in v.get('l',[]):
        x=(list(x)+['','',''])[:4]
        g=re.match(r'\s*\*?\s*(?:±\s*)?(\d{4})\s*$',x[1] or '')
        if g and int(g[1])>=time.localtime().tm_year-109: levend+=1; continue
        if (x[0].lower(),jr(x[1])) not in heb: e['l'].append(x); heb.add((x[0].lower(),jr(x[1]))); n['bz']+=1
    e['h']=max(e['h'],int(v.get('h') or 0)+levend)
    if not e['l'] and not e['h']: del B[k]
for v in (A.get('verhalen') or []):
    if any(w['titel']==v['titel'] for w in V): continue
    pers=[i for i in v['personen'] if str(i) in P and not P[str(i)].get('levend')]
    br=[[u,cap(l)] for u,l in v['bronnen'] if goed(u,l)]
    if not (pers and br): weg.append((v['titel'],'verhaal zonder bron of zonder overleden persoon uit de boom'))
    if pers and br: V.append(dict(rubriek=v['rubriek'],titel=v['titel'],tekst=v['tekst'],personen=pers,bronnen=br,**{x:v[x] for x in ('jaar','tijdlijn','stukken','beelden') if v.get(x)})); n['verhaal']+=1
kijk=[]
for k,r in (A.get('bevestigd') or {}).items():
    if k not in P or P[k].get('levend') or len(r)<2: continue
    bron(P[k],r[1],r[2] if len(r)>2 else '')
    if P[k].get('status')=='D': kijk.append((k,P[k]['naam'],r[0]))
S('personen',P);S('ouders_alleen_naam',K);S('huwelijken',H);S('verhalen',V);S('broers_zussen',B);S('details',D)
print(n,'| personen',len(P),'verhalen',len(V),'| overgeslagen',len(weg))
for w in weg[:40]: print('  ',w)
if kijk: print('Status D, volgens de zoeker nu bevestigd (nakijken, dan boom.py zet NR status W of A):')
for x in kijk: print('  ',x)
for soort in ('tegenspraak','kandidaten'):
    v=A.get(soort) or []
    if v: print(soort.capitalize()+':'); [print('  ',json.dumps(x,ensure_ascii=False)[:300]) for x in (v.items() if isinstance(v,dict) else v)]
