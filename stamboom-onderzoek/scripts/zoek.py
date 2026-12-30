#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zoekgereedschap (Open Archieven en KB/Delpher). Draai in de werkmap. Korte uitvoer, alles gelogd in data/zoeklog.tsv.
Werkt alleen als deze omgeving die sites mag bereiken. Zo niet: niet omzeilen, gebruik de webtools of de browser.

  python3 zoek.py krant "Jansen and Zwolle" 1934 1936 [--woord Jansen] [--n 15]
  python3 zoek.py lees  ddd:000000000:mpeg21:a0001 [--woord Jansen]
  python3 zoek.py leven 4            kranten rond geboorte, huwelijk en overlijden van persoon 4
  python3 zoek.py akte  "Jansen & de Boer" --van 1780 --tot 1880 --plaats "Zwolle" [--soort Doop]
  python3 zoek.py paren              alle open ouderparen, met jokers voor oude spelling
  python3 zoek.py paar 4             een open ouderpaar (nummer van het KIND)
  python3 zoek.py ouders CODE:ID     alle namen op een akte
  python3 zoek.py log   [woord]      wat is er al gezocht
"""
import sys,os,re,json,html,time,fcntl,hashlib,argparse,datetime as dt,urllib.parse,urllib.request,urllib.error
H=os.path.abspath(os.environ.get('STAMBOOM') or os.getcwd()); C=H+'/cache/'; LOG=H+'/data/zoeklog.tsv'
os.makedirs(C,exist_ok=True); os.makedirs(H+'/data',exist_ok=True)
_last={}
PAUZE={'jsru.kb.nl':4.0,'resolver.kb.nl':4.0,'api.openarch.nl':0.6}   # seconden tussen twee vragen
KB_PER_UUR=15                                                          # vaker vragen gaf in de praktijk een blokkade (429)
RUST=H+'/data/rust.json'                                               # sites die even met rust gelaten moeten worden
def _wacht(groep,pauze):
    """Eén tempo voor alle processen samen, ook als er meerdere zoekers tegelijk draaien."""
    with open(H+'/data/.tempo_'+groep,'a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX); f.seek(0)
        try: vorige=float(f.read() or 0)
        except ValueError: vorige=0
        w=vorige+pauze-time.time()
        if w>0: time.sleep(w)
        f.seek(0); f.truncate(); f.write(str(time.time()))
def _uurgrens():
    """Hooguit KB_PER_UUR nieuwe vragen per uur aan de KB, voor alle zoekers samen."""
    with open(H+'/data/.kb_uur','a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX); f.seek(0); nu=time.time()
        t=[float(x) for x in f.read().split() if nu-float(x)<3600]
        if len(t)>=KB_PER_UUR: raise SystemExit('RUST: al %d vragen aan de KB in het afgelopen uur. Verder vanaf %s; doe eerst iets anders.'%(len(t),time.strftime('%H:%M',time.localtime(t[0]+3600))))
        t.append(nu); f.seek(0); f.truncate(); f.write(' '.join(map(str,t)))
def get(url):
    """Haalt een adres rustig op en bewaart het antwoord. Bij 429 stopt het script en gaat de site een uur op rust."""
    f=C+hashlib.md5(url.encode()).hexdigest()
    if os.path.exists(f): return open(f,encoding='utf-8').read()
    host=urllib.parse.urlparse(url).netloc; groep='kb.nl' if host.endswith('kb.nl') else host
    rust=json.load(open(RUST)) if os.path.exists(RUST) else {}
    if rust.get(groep,0)>time.time(): raise SystemExit('RUST: %s vroeg om minder verkeer. Wacht tot %s en doe eerst een ander punt van de zoeklijst.'%(groep,time.strftime('%H:%M',time.localtime(rust[groep]))))
    err=None
    for k in range(3):
        if groep=='kb.nl': _uurgrens()
        _wacht(groep,PAUZE.get(host,2.0))
        try:
            t=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'stamboom-onderzoek/1.0'}),timeout=45).read().decode('utf-8','replace')
            open(f+'.%d'%os.getpid(),'w',encoding='utf-8').write(t); os.replace(f+'.%d'%os.getpid(),f); return t
        except urllib.error.HTTPError as e:
            err=e
            if e.code==429:
                ra=e.headers.get('Retry-After') or ''
                rust[groep]=time.time()+max(3600,int(ra) if ra.isdigit() else 0); json.dump(rust,open(RUST,'w'))
                raise SystemExit('RUST: %s zegt "te veel vragen" (429). Een uur niet meer proberen, ook niet langs een andere weg. Doe eerst een ander punt van de zoeklijst.'%groep)
            if e.code in (400,401,403,404): break
        except Exception as e: err=e
        time.sleep(3*(k+1))
    raise SystemExit('Niet bereikbaar: %s (%s). Bij 403 of een mens-controle: niet omzeilen, noteren op de lijst voor de gebruiker.'%(url[:90],err))
def log(soort,vraag,aantal):
    with open(LOG,'a',encoding='utf-8') as f: f.write('\t'.join([time.strftime('%Y-%m-%d'),soort,vraag,str(aantal)])+'\n')
# ---------- kranten (KB/Delpher) ----------
def jaar(s,eind=False):
    s=str(s)
    return s if '-' in s else ('31-12-' if eind else '01-01-')+s
def krant(q,van,tot,n=15,start=1):
    vraag='(%s) and date within "%s %s"'%(q,jaar(van),jaar(tot,True))
    u='https://jsru.kb.nl/sru/sru?'+urllib.parse.urlencode({'operation':'searchRetrieve','x-collection':'DDD_artikel','query':vraag,'maximumRecords':n,'startRecord':start,'recordSchema':'ddd'})
    x=get(u); m=re.search(r'numberOfRecords>(\d+)',x)
    if not m: raise SystemExit('Vraag niet begrepen: '+vraag)
    out=[]
    for rec in re.findall(r'<srw:record>(.*?)</srw:record>',x,re.S):
        g=lambda t: html.unescape((re.search(r'<%s>([^<]*)<'%t,rec) or ['',''])[1])
        out.append(dict(datum='-'.join(reversed(g('dc:date')[:10].split('/'))),kop=g('dc:title'),id=g('ddd:metadataKey'),krant=g('ddd:papertitle').split(' : ')[0],plaats=g('ddd:spatialCreation')))
    out.sort(key=lambda r:r['datum'].split('-')[::-1])
    return int(m[1]),out
def tekst(i):
    t=get('https://resolver.kb.nl/resolve?urn=%s:ocr'%i)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).strip()
def stukje(i,woord,w=150,maxn=2):
    t=tekst(i); r=[t[max(0,m.start()-w):m.end()+w] for m in re.finditer(woord,t,re.I)][:maxn]
    return r or ['(woord niet letterlijk in de tekst) '+t[:160]]
def link(i): return 'https://resolver.kb.nl/resolve?urn='+i
def toon_krant(tot,res,woord):
    print('%d treffers, %d getoond'%(tot,len(res)))
    for r in res:
        print('\n%s | %s | %s | %s'%(r['datum'],r['krant'][:40],r['kop'][:60],r['id']))
        if woord:
            for s in stukje(r['id'],woord): print('   …'+s+'…')
# ---------- akten (Open Archieven) ----------
def oa(pad,**k): return json.loads(get('https://api.openarch.nl/1.0/records/%s.json?'%pad+urllib.parse.urlencode(k)))
def _d(e):
    e=e[0] if isinstance(e,list) and e else e
    return (e.get('day'),e.get('month'),e.get('year')) if isinstance(e,dict) else (None,None,None)
def _s(v): return ', '.join(v) if isinstance(v,list) else (v or '')
def akte(naam,van=0,tot=0,plaats='',soort='',archief='',maxi=600):
    """Zoekt met periode, plaats en soort in de vraag zelf, dus niet beperkt tot de eerste 100 treffers op naam."""
    seen={}; totaal=0
    for pl_ in (plaats.split('|') if plaats else ['']):
        k=dict(name=naam+(' %d-%d'%(van or 1500,tot or 2000) if van or tot else ''),number_show=100)
        if pl_: k['eventplace']=pl_
        if soort: k['eventtype']=soort
        if archief: k['archive']=archief
        start=0; n=0
        while start<maxi:
            r=oa('search',start=start,**k).get('response',{}); docs=r.get('docs',[]); n=r.get('number_found',0)
            for x in docs:
                d=_d(x.get('eventdate')); j=int(d[2] or 0)
                if j and (van and j<van or tot and j>tot): continue        # de periode in de vraag filtert niet altijd
                q=x['archive_code']+':'+x['identifier']
                seen.setdefault(q,[int(d[2] or 0),'-'.join(str(z or '?') for z in d),x['eventtype'],_s(x.get('eventplace')),[]])[4].append('%s [%s]'%(x['personname'],x['relationtype']))
            start+=100
            if start>=n or not docs: break
        totaal+=n
    return totaal,sorted(seen.items(),key=lambda t:[int(z) if z.isdigit() else 0 for z in reversed(t[1][1].split('-'))])
def personen(k):
    a,i=k.split(':',1); r=oa('show',archive=a,identifier=i); r=r[0] if isinstance(r,list) else r
    L=lambda v:v if isinstance(v,list) else [v] if v else []
    rel={}
    for q in ('a2a_RelationEP','a2a_RelationPP','a2a_RelationP'):
        for e in L(r.get(q)):
            ref=e.get('a2a_PersonKeyRef'); ref=ref.get('a2a_PersonKeyRef') if isinstance(ref,dict) else ref
            t=e.get('a2a_RelationType'); t=t.get('a2a_RelationType') if isinstance(t,dict) else t
            if isinstance(ref,str): rel[ref]=t
    ev=L(r.get('a2a_Event')); ev=ev[0] if ev else {}
    v=lambda o,key: (o.get(key) if not isinstance(o.get(key),dict) else o[key].get(key)) if isinstance(o,dict) else ''
    dd=ev.get('a2a_EventDate') or {}; pl=ev.get('a2a_EventPlace') or {}
    kop='%s %s %s'%(v(ev,'a2a_EventType'),'-'.join(str(v(dd,'a2a_'+q) or '?') for q in ('Day','Month','Year')),v(pl,'a2a_Place'))
    out=[]
    for p in L(r.get('a2a_Person')):
        n=p.get('a2a_PersonName',{}); nm=' '.join(str(v(n,q) or '') for q in ('a2a_PersonNameFirstName','a2a_PersonNamePatronym','a2a_PersonNamePrefixLastName','a2a_PersonNameLastName'))
        ex=[re.sub(r'a2a_\w+','',json.dumps(p[q],ensure_ascii=False)) for q in ('a2a_Age','a2a_Profession','a2a_BirthPlace','a2a_BirthDate','a2a_Residence') if q in p]
        out.append((rel.get(p.get('@pid') or p.get('pid'),'?'),re.sub(r'\s+',' ',nm).strip(),re.sub(r'["{}:\s]+',' ',' '.join(ex)).strip()))
    return kop,out
# ---------- open ouderparen ----------
def ruim(naam):
    """Achternaam met jokers voor oude spelling."""
    w=anaam(re.sub(r"[()]",'',naam)).lower().replace('ʼ','').replace("'",'')
    w=re.sub(r'^(k|c)(?=[aou])','*',w); kop,rest=w[:1],w[1:]
    rest=re.sub(r'(ij|y|ei|ey|ie|uij|ui|uy|ck|kk|k|c|aa|ae|ee|oo|ou|ouw|au|uu|ll|ss|z|tt|dt|rr|nn|mm|pp|gh|ch|sch|ff|v|w)','*',rest)
    rest=re.sub(r'(d|t|s|n|e)$','*',rest); r=re.sub(r'\*+','*',kop+rest)
    return r if len(r.replace('*',''))>=3 else w
def schatjaar(P,n):
    k=int(n); g=0
    while k>=1:
        m=re.search(r'\d{4}',(P.get(str(k)) or {}).get('geb','') or '')
        if m and k!=int(n): return int(m[0])-30*(g-1)   # geboortejaar van het kind van n
        k//=2; g+=1
    return 1750
def open_paren():
    """(kindnummer, vader, moeder, vader en moeder hebben eigen kaart) van elk paar waarvan ouders ontbreken."""
    P=json.load(open(H+'/data/personen.json',encoding='utf-8')); KV=json.load(open(H+'/data/ouders_alleen_naam.json',encoding='utf-8')) if os.path.exists(H+'/data/ouders_alleen_naam.json') else {}; out=[]
    for k in sorted(P,key=int):
        i=int(k)
        if P[k].get('levend'): continue
        v,m=P.get(str(2*i)),P.get(str(2*i+1))
        if v and m:
            if all(str(4*i+j) not in P for j in range(2)) or all(str(4*i+j) not in P for j in (2,3)):
                if not (str(2*i) in KV and str(2*i+1) in KV): out.append((i,v['naam'],m['naam'],True))
        elif k in KV: out.append((i,KV[k][0],KV[k][1],False))
    return P,out
VN='jan johannes joannes johan hannes jean joan|klaas claas nicolaas nicolaus claes nikolaas nicolaes|arie arij adrianus adriaan ary arien adriaen adriaanus|cornelis kornelis cornelius|gerrit gerard gerardus gerret geerit gerhardus|hendrik henricus hendricus heinrich hendrikus henderik hendrick|willem wilhelmus guilhelmus guilielmus|jacob jacobus jakob|leendert leonard leonardus|pieter peter petrus peeter|teunis antonie anthonie anthonij theunis antonius antoon anthony|bastiaan sebastiaan|dirk dirck derk theodorus|joost justus|frans franciscus francis|maria marie maaike maike marija marijke|johanna jannigje jannetje janna jenneke janneke joanna jannigjen|adriana ariaantje adriaantje ariana arjaantje|elisabeth lijsbet elizabeth lijsje lijske betje elisabet leijsbeth elizabet|catharina catrina kaatje trijntje cathrina katharina kaatje|willemijna willemina wilhelmina willempje willemijntje|aaltje alida aletta aeltje|margaretha grietje margrieta margje margrietha margareta|pietronella petronella pieternella pietertje petronilla|neeltje cornelia kornelia|anna annigje anneke antje annetje anneken|hendrika hendrina hendrikje henderina hendrica|geertrui geertruida geertje geertruij gertrudis|heiltje heijltje helena|christina stijntje kristina'.split('|')
def zelfde(a,b):
    a,b=(re.sub(r'[^a-z]','',x.lower().split()[0]) if x.split() else '' for x in (a,b))
    if not a or not b: return False
    return a[:4]==b[:4] or any(a in g.split() and b in g.split() for g in VN)
def past(persoon,naam):
    """Zelfde persoon qua naam: voornaam in dezelfde groep en achternaam volgens de jokers."""
    if len(naam.split())<2 or len(persoon.split())<2: return False
    r='^'+re.escape(ruim(naam)).replace(r'\*','.{0,4}')+'$'
    return zelfde(persoon,naam) and any(re.match(r,w.lower()) for w in persoon.replace("'",'').split()[1:])
HOOFD=('Bruidegom','Bruid','Overledene','Kind','Dopeling')
def paar(P,i,v,m):
    """Akten waarin beide ouders voorkomen; 'raak' = een van de twee is zelf bruidegom, bruid, overledene of kind."""
    if any(len(re.sub(r'\(.*?\)|N\.N\.','',x).split())<2 for x in (v,m)): return None
    q=ruim(v)+' & '+ruim(m); c=schatjaar(P,2*i); van,tot=c-45,c+80
    # de databank noemt per akte alleen de personen van de EERSTE naam, dus twee keer vragen en naast elkaar leggen
    t,r1=akte(q,van,tot,maxi=600); t2,r2=akte(ruim(m)+' & '+ruim(v),van,tot,maxi=600); log('paar','%d %s x %s | %s | %d-%d'%(i,v,m,q,van,tot),t)
    r2=dict(r2); bekend=json.dumps(P,ensure_ascii=False); raak={}; samen=0
    for k,x in r1:
        vv=[z for z in x[4] if past(z.split(' [')[0],v)]; mm=[z for z in r2.get(k,[0]*5)[4] or [] if past(z.split(' [')[0],m)]
        if not vv or not mm: continue
        samen+=1; x=x[:4]+[vv+mm]
        # een zoon of dochter met dezelfde naam telt niet: dan staat de ouder zelf er als Vader of Moeder bij
        hv=[z for z in vv if any('['+h+']' in z for h in HOOFD)] if not any('[Vader' in z for z in vv) else []
        hm=[z for z in mm if any('['+h+']' in z for h in HOOFD)] if not any('[Moeder' in z for z in mm) else []
        if hv or hm:
            sl=(x[1],x[2]); b_=k.split(':')[1] in bekend or k in bekend
            if sl not in raak or (b_ and not raak[sl][2]): raak[sl]=(k,x,b_)
    return q,(van,tot),t,samen,list(raak.values())
# ---------- kranten rond een leven ----------
MND=dict(jan=1,feb=2,mrt=3,apr=4,mei=5,jun=6,jul=7,aug=8,sep=9,okt=10,nov=11,dec=12)
def datum(s):
    m=re.search(r'(\d{1,2}) (\w{3}) (\d{4})',s or '')
    return dt.date(int(m[3]),MND[m[2]],int(m[1])) if m and m[2] in MND else None
def anaam(naam):
    w=[x for x in naam.split() if x.lower() not in ('van','der','den','de','ten','ter','du','la')]
    return w[-1] if w else naam
def leven(n,alles=False):
    P=json.load(open(H+'/data/personen.json',encoding='utf-8')); M=json.load(open(H+'/data/huwelijken.json',encoding='utf-8')) if os.path.exists(H+'/data/huwelijken.json') else {}
    p=P[str(n)]; n=int(n)
    if p.get('levend'): raise SystemExit('Nummer %d leeft: niet zoeken.'%n)
    sn=anaam(p['naam']); part=P.get(str(n^1)); psn=anaam(part['naam']) if part and n>1 else ''
    pl=[x for x in re.findall(r'[A-Z][a-zë\-]{2,}',p['plaats']) if x not in ('Den','Oud','Hooge','Lage')]
    f=lambda d:d.strftime('%d-%m-%Y'); D,B,H_=datum(p['overl']),datum(p['geb']),datum(M.get(str(n&~1),''))
    vragen=[]
    if D and D.year>=1815: vragen.append(('overlijden',D,D+dt.timedelta(16)))
    if H_ and H_.year>=1830: vragen.append(('huwelijk',H_-dt.timedelta(25),H_+dt.timedelta(10)))
    if B and 1830<=B.year<1917: vragen.append(('geboorte',B,B+dt.timedelta(12)))
    res=[]
    for wat,a,z in vragen:
        extra=[x for x in [psn if psn!=sn else '']+(pl if wat!='geboorte' else pl[:1]) if x]
        q=sn+(' and (%s)'%' or '.join(dict.fromkeys(extra)) if extra else '')
        t,r=krant(q,f(a),f(z),12)
        for x in r:
            s=stukje(x['id'],r'\b'+re.escape(sn),110,6); ini=p['naam'][0]
            for g in s:
                raak=0
                if re.search(r'(?<![A-Za-z])%s[a-z]*\.?.{0,28}%s'%(ini,re.escape(sn)),g): raak+=1
                if psn and psn!=sn and re.search(re.escape(psn),g,re.I): raak+=2
                if any(re.search(re.escape(y),g) for y in pl): raak+=1
                if D and B and wat=='overlijden' and re.search(r'\b(%d|%d)\s*(j|jr|jaar)'%(D.year-B.year,D.year-B.year-1),g): raak+=1
                if raak>=(1 if alles else 2): res.append((raak,wat,x,g))
        log('leven','%d %s %s %s-%s'%(n,p['naam'],wat,f(a),f(z)),t)
    res.sort(key=lambda t:-t[0]); return p,res
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); s=a.add_subparsers(dest='c',required=True)
    k=s.add_parser('krant'); k.add_argument('q'); k.add_argument('van'); k.add_argument('tot'); k.add_argument('--woord'); k.add_argument('--n',type=int,default=15); k.add_argument('--vanaf',type=int,default=1)
    k=s.add_parser('lees'); k.add_argument('id'); k.add_argument('--woord')
    k=s.add_parser('leven'); k.add_argument('nr',nargs='+'); k.add_argument('--alles',action='store_true')
    k=s.add_parser('akte'); k.add_argument('naam'); k.add_argument('--van',type=int,default=0); k.add_argument('--tot',type=int,default=0); k.add_argument('--plaats',default=''); k.add_argument('--soort',default='',help='Doop, Trouwen, Begraven, Geboorte, Huwelijk, Overlijden, Registratie'); k.add_argument('--archief',default='',help='sha, bhi, srt, ran, elo, rar ...'); k.add_argument('--max',type=int,default=600); k.add_argument('--toon',type=int,default=25); k.add_argument('--rol',default='',help='toon alleen akten waarin de naam deze rol heeft: Kind, Vader, Bruidegom, Bruid, Overledene')
    k=s.add_parser('paar'); k.add_argument('kind',type=int); k.add_argument('--toon',type=int,default=30)
    k=s.add_parser('paren'); k.add_argument('--toon',type=int,default=6)
    k=s.add_parser('ouders'); k.add_argument('akte',nargs='+')
    k=s.add_parser('log'); k.add_argument('woord',nargs='?',default='')
    o=a.parse_args()
    if o.c=='krant':
        t,r=krant(o.q,o.van,o.tot,o.n,o.vanaf); log('krant','%s | %s-%s'%(o.q,o.van,o.tot),t); toon_krant(t,r,o.woord)
    elif o.c=='lees':
        print(link(o.id)); t=tekst(o.id)
        if o.woord: [print('…'+x+'…\n') for x in stukje(o.id,o.woord,500,3)]
        else: print(t[:6000])
    elif o.c=='leven':
        for n in o.nr:
            p,r=leven(n,o.alles); print('\n== %s %s (%s – %s): %d kansrijk'%(n,p['naam'],p['geb'],p['overl'],len(r)))
            for raak,wat,x,g in r[:6]: print('  [%d] %s | %s %s | %s\n      …%s…'%(raak,wat,x['datum'],x['krant'][:30],x['id'],g))
    elif o.c=='akte':
        t,r=akte(o.naam,o.van,o.tot,o.plaats,o.soort,o.archief,o.max); log('akte','%s | %d-%d | %s %s %s'%(o.naam,o.van,o.tot,o.plaats,o.soort,o.archief),t)
        print('%s namen gevonden, %d akten'%(t,len(r))+(' (niet alles bekeken: maak de vraag smaller)' if t>o.max else ''))
        if o.rol: r=[x for x in r if any('['+o.rol in z for z in x[1][4])]; print('%d met rol %s'%(len(r),o.rol))
        for q,v in r[:o.toon]: print('  %s | %s | %s | %s | %s'%(q,v[1],v[2],v[3],'; '.join(v[4])[:160]))
    elif o.c in ('paar','paren'):
        P,L_=open_paren()
        if o.c=='paar':
            L_=[x for x in L_ if x[0]==o.kind]
            if not L_: raise SystemExit('Van %d zijn de ouders al verder bekend, of het nummer bestaat niet. Zie: python3 boom.py open'%o.kind)
        for i,v,m,kaart in L_:
            res=paar(P,i,v,m)
            if not res: print('%d %s x %s | geen volledige naam, zoek met de hand'%(i,v,m)); continue
            q,per,t,samen,raak=res; print('%d %s x %s | %s %d-%d | %d namen, %d akten met beiden, %d raak'%(i,v,m,q,per[0],per[1],t,samen,len(raak)))
            for k_,x,b_ in raak[:o.toon]: print('     %s %s | %s | %s | %s | %s'%('(staat er al)' if b_ else 'NIEUW',k_,x[1],x[2],x[3],'; '.join(x[4])[:130]))
    elif o.c=='ouders':
        for q in o.akte:
            kop,ps=personen(q); print('\n'+q+' | '+kop+'\n  https://www.openarchieven.nl/'+q)
            for ro,nm,ex in ps: print('   %-22s %s  %s'%(ro,nm,ex[:120]))
    else:
        if os.path.exists(LOG):
            for l in open(LOG,encoding='utf-8'):
                if o.woord.lower() in l.lower(): print(l.rstrip())
if __name__=='__main__':
    import signal; signal.signal(signal.SIGPIPE,signal.SIG_DFL); main()
