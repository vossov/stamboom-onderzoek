#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gegevens bekijken, aanpassen, de pagina bouwen en controleren. Draai dit in de werkmap (of zet STAMBOOM=map).

  python3 boom.py toon 4
  python3 boom.py zoek "Jansen"
  python3 boom.py levend 1 "S. Jansen"                  levend familielid: alleen voorletter en achternaam
  python3 boom.py nieuw 4 "Harm Jansen" --geb "3 mei 1898" --overl "1 jan 1970" --plaats "geb. Zwolle" --status A --bron URL "Geboorteakte"
  python3 boom.py nieuw 5 "Trijn de Boer" --status F --bron "" "Verteld door de familie"
  python3 boom.py zet 4 overl "2 sep 1934"              velden: naam geb overl plaats beroep feit status
  python3 boom.py bron 4 URL "Krant: begrafenis, 10-9-1934"
  python3 boom.py naam 4 "Jan Jansen" "Anna Smit"       ouders van 4, alleen bij naam (sleutel = nummer van het KIND)
  python3 boom.py huwelijk 4 "4 mei 1920, Zwolle"       nummer van de man
  python3 boom.py dubbel 24 16 [--waarschijnlijk]       24 is dezelfde persoon als 16 (voorouders tellen vanzelf mee)
  python3 boom.py verhaal bestand.json                  {"rubriek","titel","tekst","personen","bronnen"} en naar keuze "jaar","tijdlijn","stukken","beelden"
  python3 boom.py weeg "titel" 3 4                      3 bijzonder, 2 verhaal, 1 aantekening; dan de hoofdpersoon
  python3 boom.py open                                  open einden
  python3 boom.py maak                                  bouwen en alle controles
  python3 boom.py maak --los                            ook stamboom_los.html, met de beelden erin (om als één bestand te delen)

Een aparte pagina voor één kant van de familie maak je met tak.py.

Beelden bij een verhaal staan in de map beeld/ en in het verhaal als
  ["beeld/naam.jpg", breedte, hoogte, "onderschrift", "maker", "jaar", "licentie", "https://pagina", "naam van de collectie"]
"""
import sys,os,json,re,base64,argparse,shutil,time,mimetypes
H=os.path.abspath(os.environ.get('STAMBOOM') or os.getcwd())+'/'
VELD=('naam','geb','overl','plaats','beroep','feit','status')
def L(f,leeg=None):
    if leeg is not None and not os.path.exists(H+'data/'+f): return leeg
    if not os.path.exists(H+'data/'+f): stop('geen data/%s hier; draai eerst start.py en werk in die map'%f)
    return json.load(open(H+'data/'+f,encoding='utf-8'))
def S(o,f):
    os.makedirs(H+'oud',exist_ok=True)
    if os.path.exists(H+'data/'+f): shutil.copy(H+'data/'+f,H+'oud/'+time.strftime('%m%d-%H%M%S-')+f)
    if isinstance(o,dict) and all(k.isdigit() for k in o): o={k:o[k] for k in sorted(o,key=int)}
    json.dump(o,open(H+'data/'+f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def stop(t): raise SystemExit('STOP: '+t)
# woorden die een nieuw, nog niet gewogen verhaal zwaarder maken
ZWAAR=r'bombard|beschiet|verzet|doodgeschoten|concentratiekamp|gesneuveld|krijgsgevangen|schipbreuk|verdronk|vermoord|gered |emigre|naar amerika|indi[eë]|razzia|onderduik|gevangen'
def weeg(v,P,meta):
    """(niveau, hoofdpersoon, automatisch?) van een verhaal. Zonder geldige keuze in verhaal_meta.json volgt een voorzichtige schatting."""
    m=meta.get(v['titel']); m=m if isinstance(m,dict) else {}
    niv,h=m.get('niveau'),m.get('hoofd'); auto=False
    if niv not in (1,2,3):
        auto=True; t=(v['titel']+' '+v['tekst']).lower(); z=len(set(re.findall(ZWAAR,t)))
        niv=2 if z or v['rubriek'] not in ('Werk','Herkomst') else 1
        if z>1 and v['rubriek']=='Oorlog': niv=3
        if len(t)<330: niv=min(niv,1+(z>0))
    kan=[n for n in v['personen'] if str(n) in P and not P[str(n)].get('levend')]
    if h not in kan:
        auto=True
        def punt(n):                       # genoemd in de titel, dan vroeg in de tekst; bij gelijke stand de eerste in de lijst
            naam=P[str(n)]['naam'].split(); vol=' '.join(naam); kort=naam[0]+' '+naam[-1]
            i=min((x for x in (v['tekst'].find(q) for q in (vol,kort,naam[0])) if x>=0),default=9999)
            return (0 if vol in v['titel'] or kort in v['titel'] else 1 if naam[0] in re.findall(r'\w+',v['titel']) else 2, i)
        h=min(kan,key=punt) if kan else (v['personen'] or [0])[0]
    return niv,h,auto
def LM(): return L('verhaal_meta.json',{})
def config(P):
    c=L('config.json',{}); 
    if not c.get('titel'): c['titel']='De voorouders van '+P.get('1',{}).get('naam','…')
    if not c.get('takken'):
        def achter(n):
            w=re.sub(r'\(.*?\)','',P[n]['naam']).split(); i=next((i for i,x in enumerate(w) if i and x.lower() in('van','de','den','der','ten','ter','du')),len(w)-1)
            a=' '.join(w[i:]) or n; return a[0].upper()+a[1:]
        c['takken']=[[int(n),achter(n)] for n in (map(str,range(8,16)) if sum(str(n) in P for n in range(8,16))>4 else ('4','5','6','7')) if n in P]
        namen=[a for _,a in c['takken']]
        c['takken']=[[n,f'{a} ({P[str(n)]["naam"].split()[0]})' if namen.count(a)>1 else a] for n,a in c['takken']]
    return c
def aliassen(P):
    """Uit data/alias.json ({"24":{"van":16,"zeker":true}}) alle dubbele nummers, ook die van de voorouders erboven."""
    A={}; twijfel=[]
    for d,x in L('alias.json',{}).items():
        d=int(d); o=x['van']
        for k in P:
            m=int(k); s=m.bit_length()-o.bit_length()
            if s>=0 and m>>s==o:
                n=(d<<s)+(m-(o<<s)); A[n]=m
                if not x.get('zeker',True): twijfel.append(n)
    return A,twijfel
EXTRA=('jaar','tijdlijn','stukken','beelden')
def vjaar(v):
    """Jaar waarop een verhaal in de lijst staat: zelf opgegeven, anders het eerste jaartal in titel of tekst."""
    if v.get('jaar') is not None: return v['jaar']
    m=re.search(r'\b(1[2-9]\d\d|20\d\d)\b',v['titel']+' '+v['tekst']); return int(m[1]) if m else 0
def bouw():
    P,KV,M,N,sib,V=L('personen.json'),L('ouders_alleen_naam.json',{}),L('huwelijken.json',{}),L('opmerkingen.json',{}),L('broers_zussen.json',{}),L('verhalen.json',[])
    c=config(P); alias,aliasw=aliassen(P)
    p={k:[v[x] for x in VELD]+[v['bronnen']] for k,v in P.items()}
    levend=sorted(int(k) for k,v in P.items() if v.get('levend'))
    meta=LM()
    det=L('details.json',{})
    d=dict(living=levend,sib=sib,det=det,p=p,kv=KV,m=M,note=N,corr=L('correcties.json',{}),deep={},alias=alias,aliasw=aliasw,onbekend=L('onbekend.json',{}),takken=c['takken'],
           s=[[v['rubriek'],v['titel'],v['tekst'],v['personen'],v['bronnen'],*weeg(v,P,meta)[:2],v.get('tijdlijn',[]),v.get('stukken',[]),vjaar(v),v.get('beelden',[])] for v in V])
    def font(fam,f,w,st):
        if not os.path.exists(H+'fonts/'+f): return ''           # zonder lettertypen: Georgia en het systeemlettertype
        b=base64.b64encode(open(H+'fonts/'+f,'rb').read()).decode()
        return f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};font-display:swap;src:url(data:font/woff2;base64,{b}) format('woff2')}}"
    fonts=font('FE','im-fell-english-latin-400-normal.woff2',400,'normal')+font('FE','im-fell-english-latin-400-italic.woff2',400,'italic')+''.join(font('LA',f'lato-latin-{w}-{st}.woff2',w,st) for w,st in((400,'normal'),(700,'normal'),(400,'italic')))
    R=lambda f:open(H+f,encoding='utf-8').read()
    esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('"','&quot;')
    voet=('* geboren of gedoopt, † overleden, ± geschat. Nummers: vader is 2 × het nummer van het kind, moeder 2 × + 1. '
          'Bronnen: '+c.get('bronnen_tekst','openbare akten en kranten, aangevuld met gegevens van de familie')+'. Van levende familieleden staan alleen de namen erin. '
          'Weet je meer over iemand, of klopt er iets niet? Geef het door aan wie deze stamboom maakte.'+(' Stand '+c['stand']+'.' if c.get('stand') else ''))
    web=R('web.html').replace('{{TITEL}}',esc(c['titel'])).replace('{{VOETTEKST}}',esc(voet))
    J=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    h=f'''<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><title>Stamboom {esc(P.get('1',{}).get('naam',''))}</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>{fonts}
{R('web.css')}</style></head><body>
{web}
<script>const D={J};
{R('web.js')}</script></body></html>'''
    open(H+'stamboom.html','w',encoding='utf-8').write(h); return P,KV,M,V,h
def jr(s):
    m=re.search(r'(\d{4})',s or ''); return int(m[1]) if m else None
GELD=re.compile(r'ƒ\s?\d[\d.,]*|(?-i:\bf\s\d[\d.,]*)|\w*(?:honderd|duizend)\s(?:gulden|francs?)\b|\bfl?\.\s?\d[\d.,]*|\d[\d.,]*\s(?:gulden|daalders?|rijksdaalders?|stuivers?|cent|francs?|franken|reichsmark|mark|dukaten|roebels?)\b',re.I)
def zonder_omrekening(tekst):
    """Bedragen in een zin waarin geen omrekening staat."""
    return [m[0].rstrip('.,') for z in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Þ‘"“])',str(tekst)) if not re.search(r'€|nu (ongeveer|zo.n)|koopkracht',z) for m in GELD.finditer(z)]
def controle(P,KV,M,V,h):
    f=[]; w=[]
    for k,v in P.items():
        n=int(k)
        if v.get('levend'):
            if not re.fullmatch(r'(IJ|[A-ZÀ-Þ])\. .+',v['naam']) or any(v[x] for x in VELD[1:6]) or v['bronnen']: f.append(f'{k}: levend, alleen voorletter en achternaam toegestaan')
            continue
        b,o=jr(v['geb']),jr(v['overl'])
        if b and b>=time.localtime().tm_year-109 and not o and not v.get('overleden'): f.append(f'{k} {v["naam"]}: geboren minder dan 110 jaar geleden zonder overlijden, behandel als levend (of zet "overleden": true)')
        if b and o and not 0<=o-b<=105: f.append(f'{k} {v["naam"]}: leeftijd {o-b} klopt niet')
        kind=P.get(str(n//2)); kb=jr(kind['geb']) if kind and not kind.get('levend') else None
        if b and kb and not 15<=kb-b<=(52 if n%2 else 75): f.append(f'{k} {v["naam"]}: {kb-b} jaar bij geboorte van {n//2} {kind["naam"]}')
        ol=max(int(y) for y in re.findall(r'\d{4}',v['overl'])) if o else None          # 'tussen 1668 en 1683': het laatste jaar telt
        if o and kb and ol<kb-(0 if n%2 else 1) and not v['overl'].startswith('na '): f.append(f'{k} {v["naam"]}: overleden voor geboorte van {n//2}')
        if v['status'] not in ('A','W','D','F'): f.append(f'{k}: status {v["status"]}')
        if v['status']=='A' and not v['bronnen']: w.append(f'{k} {v["naam"]}: status A zonder bron')
        if n>1 and str(n//2) not in P: f.append(f'{k}: kind {n//2} ontbreekt')
        if k in KV and (str(2*n) in P and str(2*n+1) in P): w.append(f'{k}: naam-ouders dubbel met eigen kaarten')
    for k,v in L('details.json',{}).items():
        if k not in P or P[k].get('levend'): f.append(f'details {k}: geen overleden persoon in de boom')
        for soort,rijen in v.items():
            for r in rijen:
                if not (r[-2].startswith('http') or r[-2]=='' and 'niet gelinkt' in r[-1]): f.append(f'details {k}: {soort} zonder bron')
                if soort=='adres' and (jr(r[0]) or 9999)>1950: f.append(f'details {k}: adres na 1950')
    teksten=[(f'persoon {k}',v.get('feit','')) for k,v in P.items()]+[(f'persoon {k}',r[0] if soort=='weetje' else r[1]) for k,d in L('details.json',{}).items() for soort,rijen in d.items() if soort!='adres' for r in rijen]+[(f'verhaal "{v["titel"]}"',v.get('tekst','')) for v in V]
    for waar,tekst in teksten:
        z=zonder_omrekening(tekst)
        if z: w.append(f'{waar}: bedrag zonder omrekening naar nu ({", ".join(z[:4])})')
    for v in V:
        if not v['bronnen']: f.append('verhaal zonder bron: '+v['titel'])
        for b in v.get('beelden',[]):
            if len(b)<8 or not re.fullmatch(r'beeld/[\w.-]+',str(b[0])) or not os.path.exists(H+str(b[0])): f.append(f'verhaal "{v["titel"]}": beeld ontbreekt of is niet volledig: {b[:1]}')
            elif not (b[4] and b[6]): f.append(f'verhaal "{v["titel"]}": beeld {b[0]} zonder maker of licentie')
        for n in v['personen']:
            if str(n) not in P and not any(str(q) in KV for q in (n//2,)): f.append(f'verhaal "{v["titel"]}": nummer {n} bestaat niet')
    meta=LM()
    for v in V:
        niv,hp,auto=weeg(v,P,meta)
        if auto: w.append(f'verhaal "{v["titel"]}" automatisch gewogen: niveau {niv}, hoofdpersoon {hp}; vastleggen met weeg')
        if str(hp) not in P or P[str(hp)].get('levend'): w.append(f'verhaal "{v["titel"]}": geen overleden hoofdpersoon in de boom, dus geen stip')
    for t in meta:
        if t not in {v['titel'] for v in V}: w.append(f'verhaal_meta.json: geen verhaal met de titel "{t}"')
    for m in L('verboden.json',[]):
        for x in re.finditer(m,h): f.append('verboden tekst: '+m+' bij …'+h[max(0,x.start()-40):x.end()+30].replace('\n',' ')); break
    for x in re.findall(r'href="(http[^"]+)"|\["(http[^"]+)"',h):
        u=x[0] or x[1]
        if '/download' in u: f.append('downloadlink: '+u)
    return f,w
def browser():
    """Schermcontrole op telefoonformaat. Geeft (fouten, meldingen); zonder browser wordt ze overgeslagen."""
    try:
        from playwright.sync_api import sync_playwright
        f=[]; _scherm(sync_playwright,f); return f,[]
    except Exception as e: return [],['schermcontrole overgeslagen (%s); bekijk de pagina zelf'%str(e).splitlines()[0][:80]]
def _scherm(sync_playwright,f):
    with sync_playwright() as p:
        exe=next((e for e in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(e)),None)
        b=p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        g=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
        g.on('pageerror',lambda e:f.append('fout in pagina: '+str(e)[:200]))
        g.goto('file://'+H+'stamboom.html'); g.wait_for_timeout(900); g.screenshot(path=H+'schermen_begin.png')
        for n in g.evaluate('Object.keys(D.p)'):
            g.evaluate('n=>{location.hash="p"+n}',n); g.wait_for_timeout(15)
            t=g.evaluate("document.querySelector('#inhoud')?.innerText||''")
            if len(t)<3: f.append('leeg paneel bij '+n)
        if g.evaluate('document.documentElement.scrollWidth>innerWidth+1'): f.append('pagina is breder dan het scherm')
        for n in [x for x in sys.argv[2:] if x.isdigit()]:
            g.goto('file://'+H+'stamboom.html#p'+n); g.reload(); g.wait_for_timeout(700)
            try: g.tap('#meer',timeout=1500); g.wait_for_timeout(500)
            except Exception: pass
            g.screenshot(path=H+f'scherm_{n}.png')
        b.close()
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); s=a.add_subparsers(dest='c',required=True)
    k=s.add_parser('toon'); k.add_argument('nr',nargs='+')
    k=s.add_parser('zoek'); k.add_argument('woord')
    k=s.add_parser('zet'); k.add_argument('nr'); k.add_argument('veld',choices=VELD); k.add_argument('waarde')
    k=s.add_parser('bron'); k.add_argument('nr'); k.add_argument('url'); k.add_argument('label')
    k=s.add_parser('nieuw'); k.add_argument('nr'); k.add_argument('naam')
    for v in ('geb','overl','plaats','beroep','feit'): k.add_argument('--'+v,default='')
    k.add_argument('--status',required=True,choices='AWDF'); k.add_argument('--bron',nargs=2,action='append',required=True,metavar=('URL','LABEL'))
    k=s.add_parser('naam'); k.add_argument('kind'); k.add_argument('vader'); k.add_argument('moeder')
    k=s.add_parser('huwelijk'); k.add_argument('man'); k.add_argument('tekst')
    k=s.add_parser('verhaal'); k.add_argument('bestand')
    k=s.add_parser('weeg'); k.add_argument('titel'); k.add_argument('niveau',type=int,choices=(1,2,3)); k.add_argument('hoofd',type=int)
    k=s.add_parser('levend'); k.add_argument('nr'); k.add_argument('naam')
    k=s.add_parser('dubbel'); k.add_argument('nr'); k.add_argument('van',type=int); k.add_argument('--waarschijnlijk',action='store_true')
    s.add_parser('open'); k=s.add_parser('maak'); k.add_argument('scherm',nargs='*'); k.add_argument('--los',action='store_true')
    o=a.parse_args(); P=L('personen.json')
    KVL=lambda f:L(f,{})
    def pers(n):
        if n not in P: stop('nummer %s bestaat niet; gebruik nieuw'%n)
        if P[n].get('levend'): stop('nummer %s leeft; niets toevoegen'%n)
        return P[n]
    if o.c=='toon':
        KV,M=KVL('ouders_alleen_naam.json'),KVL('huwelijken.json')
        for n in o.nr:
            i=int(n); print(json.dumps({n:P.get(n)},ensure_ascii=False,indent=1)); print('ouders:',(P.get(str(2*i)) or {}).get('naam'),'/',(P.get(str(2*i+1)) or {}).get('naam'),'| alleen bij naam:',KV.get(n),'| huwelijk:',M.get(str(i&~1)))
            print('verhalen:',[v['titel'] for v in L('verhalen.json',[]) if i in v['personen']])
    elif o.c=='zoek':
        for n,v in P.items():
            if re.search(o.woord,' '.join(str(v[x]) for x in VELD),re.I): print(n,v['naam'],'|',v['geb'],'|',v['overl'],'|',v['plaats'],'|',v['beroep'])
        for n,v in KVL('ouders_alleen_naam.json').items():
            if re.search(o.woord,' '.join(v),re.I): print('ouders van',n,P[n]['naam'],':',v)
    elif o.c=='zet': print('was:',repr(pers(o.nr)[o.veld])); P[o.nr][o.veld]=o.waarde; S(P,'personen.json')
    elif o.c=='bron':
        b=pers(o.nr)['bronnen']
        if any(x[0]==o.url for x in b): stop('deze bron staat er al')
        b.append([o.url,o.label]); S(P,'personen.json')
    elif o.c=='nieuw':
        if o.nr in P: stop('nummer bestaat al: '+P[o.nr]['naam'])
        if int(o.nr)>1 and str(int(o.nr)//2) not in P: stop('kind %d ontbreekt'%(int(o.nr)//2))
        P[o.nr]=dict(naam=o.naam,geb=o.geb,overl=o.overl,plaats=o.plaats,beroep=o.beroep,feit=o.feit,status=o.status,bronnen=[list(b) for b in o.bron]); S(P,'personen.json')
        KV=KVL('ouders_alleen_naam.json'); kd=str(int(o.nr)//2)
        if kd in KV and all(str(2*int(kd)+j) in P for j in (0,1)): del KV[kd]; S(KV,'ouders_alleen_naam.json')
    elif o.c=='levend':
        if o.nr in P: stop('nummer bestaat al: '+P[o.nr]['naam'])
        if int(o.nr)>1 and str(int(o.nr)//2) not in P: stop('kind %d ontbreekt'%(int(o.nr)//2))
        if not re.fullmatch(r'(IJ|[A-ZÀ-Þ])\. .+',o.naam): stop('alleen voorletter en achternaam, zoals "S. Jansen"')
        P[o.nr]=dict(naam=o.naam,geb='',overl='',plaats='',beroep='',feit='',status='F',bronnen=[],levend=True); S(P,'personen.json')
    elif o.c=='dubbel':
        pers(str(o.van))
        if str(int(o.nr)//2) not in P and int(o.nr)//2 not in (int(k) for k in KVL('alias.json')): stop('kind %d ontbreekt'%(int(o.nr)//2))
        A=KVL('alias.json'); A[o.nr]=dict(van=o.van,zeker=not o.waarschijnlijk); S(A,'alias.json')
    elif o.c=='naam': pers(o.kind); KV=KVL('ouders_alleen_naam.json'); KV[o.kind]=[o.vader,o.moeder]; S(KV,'ouders_alleen_naam.json')
    elif o.c=='huwelijk': pers(o.man); M=KVL('huwelijken.json'); M[o.man]=o.tekst; S(M,'huwelijken.json')
    elif o.c=='verhaal':
        v=json.load(open(o.bestand,encoding='utf-8'))
        if set(v)-set(EXTRA)!={'rubriek','titel','tekst','personen','bronnen'}: stop('velden: rubriek titel tekst personen bronnen, en naar keuze '+' '.join(EXTRA))
        V=L('verhalen.json',[]); V=[x for x in V if x['titel']!=v['titel']]+[v]; S(V,'verhalen.json')
    elif o.c=='weeg':
        v=next((x for x in L('verhalen.json') if x['titel']==o.titel),None)
        if not v: stop('geen verhaal met deze titel')
        pers(str(o.hoofd))
        if o.hoofd not in v['personen']: stop('nummer %d hoort niet bij dit verhaal'%o.hoofd)
        M=LM(); M[o.titel]=dict(niveau=o.niveau,hoofd=o.hoofd)
        json.dump(M,open(H+'data/verhaal_meta.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    elif o.c=='open':
        KV=KVL('ouders_alleen_naam.json')
        for n,v in P.items():
            i=int(n)
            if v.get('levend') or (str(2*i) in P and str(2*i+1) in P): continue
            print(n,v['naam'],'|',v['geb'],'|',v['overl'],'|',v['plaats'],'| ouders:',' x '.join(KV[n]) if n in KV else 'ONBEKEND' if str(2*i) not in P and str(2*i+1) not in P else 'één bekend')
    elif o.c=='maak':
        r=bouw(); f,w=controle(*r); bf,bw=browser(); f+=bf; w+=bw
        if o.los:
            los=re.sub(r'"(beeld/[\w.-]+)"',lambda m:'"data:%s;base64,%s"'%(mimetypes.guess_type(m[1])[0] or 'image/jpeg',base64.b64encode(open(H+m[1],'rb').read()).decode()) if os.path.exists(H+m[1]) else m[0],r[4])
            open(H+'stamboom_los.html','w',encoding='utf-8').write(los)
        print(len(r[0]),'personen,',len(r[3]),'verhalen,',len(r[4]),'tekens')
        for x in w: print('let op:',x)
        for x in f: print('FOUT:',x)
        print('NIET PUBLICEREN' if f else 'GOED: klaar om te publiceren')
        sys.exit(1 if f else 0)
if __name__=='__main__':
    import signal; signal.signal(signal.SIGPIPE,signal.SIG_DFL); main()
