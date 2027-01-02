#!/usr/bin/env python3
"""Controle op fouten die een mens makkelijk mist. Draai in de werkmap.

  python3 nakijken.py                 onwaarschijnlijke leeftijden, mogelijke dubbelen en levenden, zwakke schakels
  python3 nakijken.py --akten         controleert ook of elke status A een akte heeft die persoon én kind noemt (netwerk nodig)
"""
import json, re, os, sys, collections, unicodedata, time

H = os.path.abspath(os.environ.get('STAMBOOM') or os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def L(n, leeg):
    f = f'{H}/data/{n}.json'
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else leeg

P, B, HW, AL = L('personen', {}), L('broers_zussen', {}), L('huwelijken', {}), L('alias', {})
GRENS = time.localtime().tm_year - 109

def jaar(t):
    m = re.findall(r'(1[3-9]\d\d|20\d\d)', t or '')
    return int(m[-1]) if m else None

def exact(t):
    return bool(t) and not re.search(r'±|vóór|voor|na |tussen|\?', t)

dubbel_nr = {int(k) for k in AL}
uit = []
for k, p in P.items():
    n = int(k)
    if n < 2 or p.get('levend'):
        continue
    g, d = jaar(p.get('geb')), jaar(p.get('overl'))
    if g and d and not 0 <= d - g <= 105:
        uit.append((n, 'leeftijd bij overlijden', g, d))
    c = P.get(str(n >> 1))
    if c and not c.get('levend'):
        cg = jaar(c.get('geb'))
        if g and cg:
            a = cg - g
            lo, hi = (14, 75) if n % 2 == 0 else (15, 50)
            if not lo <= a <= hi:
                uit.append((n, f'ouder was {a} bij geboorte kind', p.get('geb'), c.get('geb')))
        if d and cg and exact(p.get('overl')) and exact(c.get('geb')) and d < cg - (1 if n % 2 == 0 else 0):
            uit.append((n, 'overleden vóór geboorte kind', p.get('overl'), c.get('geb')))
    m = jaar(HW.get(str(n & ~1)))
    if m and g and exact(p.get('geb')) and not 14 <= m - g <= 80:
        uit.append((n, f'leeftijd bij huwelijk {m - g}', p.get('geb'), HW.get(str(n & ~1))))
    if m and d and d < m:
        uit.append((n, 'overleden vóór huwelijk', p.get('overl'), HW.get(str(n & ~1))))

levend = [(k, x[0], x[1]) for k, v in B.items() for x in v.get('l', [])
          if re.findall(r'(19\d\d)', x[1] or '') and int(re.findall(r'(19\d\d)', x[1])[0]) >= GRENS
          and not ('†' in x[1] or '–' in x[1])]
dub = collections.defaultdict(list)
for k, p in P.items():
    if int(k) not in dubbel_nr and not p.get('levend') and (jaar(p.get('geb')) or jaar(p.get('overl'))):
        dub[(p['naam'].split(' (')[0], jaar(p.get('geb')), jaar(p.get('overl')))].append(int(k))

gen2 = []
for k, p in P.items():
    m = int(k)
    if m < 2 or m in dubbel_nr:
        continue
    kop = [P.get(str(x)) for x in (m & ~1, m | 1)]
    boven_ = [P.get(str(x)) for x in (2 * m, 2 * m + 1)]
    if all(kop) and all(boven_) and 2 * m not in dubbel_nr and [x['naam'] for x in kop] == [x['naam'] for x in boven_]:
        gen2.append((m, 2 * m, kop[0]['naam'], kop[1]['naam']))
print('Mogelijk dubbel ingevoerde generatie (paar is zijn eigen ouders):', gen2 or 'geen')
print('Mogelijk levend in broers/zussen:', levend or 'geen')
print('Mogelijk dubbel zonder alias (boom.py dubbel):', {k: v for k, v in dub.items() if len(v) > 1} or 'geen')
print(len(uit), 'onwaarschijnlijke gegevens')
for u in sorted(uit):
    print('  ', u)

nrs = {int(k) for k in P}
def boven(n):
    return sum(1 + boven(m) for m in (2 * n, 2 * n + 1) if m in nrs and m not in dubbel_nr)
zwak = [(boven(int(k)) + 1, int(k), p['status'], p['naam']) for k, p in P.items()
        if int(k) > 1 and not p.get('levend') and p.get('status') in ('W', 'D') and int(k) not in dubbel_nr]
zwak = sorted((z for z in zwak if z[0] >= 5), reverse=True)
print('\nZwakke schakels waar veel aan hangt (eerst controleren): (personen die eraan hangen, nummer, status, naam)')
for z in zwak[:25]:
    print('  ', z)

if '--akten' in sys.argv:
    import zoek
    def kaal(s):
        s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
        w = re.sub(r'\(.*?\)', '', s).split()
        return w[0][:3] if w else ''
    fout = []
    for k, v in sorted(P.items(), key=lambda x: int(x[0])):
        if v.get('status') != 'A' or v.get('levend') or int(k) < 2:
            continue
        kind = P.get(str(int(k) // 2), {}).get('naam', '')
        goed = False
        for u, _ in v.get('bronnen', []):
            if 'openarchieven.nl/' in u:
                _, pp = zoek.personen(u.split('openarchieven.nl/')[-1])
                namen = [kaal(n) for _, n, _ in pp]
                if kaal(v['naam']) in namen and kaal(kind) in namen:
                    goed = True
                    break
        if not goed:
            fout.append((int(k), v['naam'], 'kind: ' + kind))
    print('\nStatus A zonder akte op Open Archieven die persoon en kind noemt (met de hand nakijken):', len(fout))
    for f in fout:
        print('  ', f)
