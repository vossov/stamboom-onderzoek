#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aparte stamboom voor één kant van de familie: persoon NR wordt nummer 1.

  python3 tak.py NR DOELMAP        draai in de werkmap; DOELMAP is een nieuwe map ernaast

Alleen NR en zijn of haar voorouders gaan mee, met hun verhalen, broers en zussen, details en beelden.
Een verhaal dat ook iemand van buiten die kant noemt, gaat niet mee. Wil je het toch, zet dan een herschreven
versie in data/tak_NR.json van de werkmap: een lijst verhalen met de gewone nummers en een extra veld
"vervangt": "oude titel". Die versie blijft bij opnieuw draaien bewaard.

Volledige namen van mensen buiten deze kant komen in data/verboden.json van DOELMAP, zodat de bouw weigert
als er toch een in staat. Bouw daarna in DOELMAP: python3 boom.py maak. DOELMAP is een kopie: draai dit na
nieuwe vondsten opnieuw. Alles in DOELMAP/data wordt dan overschreven.
"""
import json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boom

H = boom.H
LIJSTEN = ('ouders_alleen_naam', 'huwelijken', 'opmerkingen', 'broers_zussen', 'details', 'correcties', 'onbekend')


def main():
    if len(sys.argv) != 3 or not sys.argv[1].isdigit():
        raise SystemExit(__doc__)
    r = int(sys.argv[1])
    doel = os.path.abspath(sys.argv[2]) + '/'
    if doel == H:
        boom.stop('DOELMAP moet een andere map zijn dan de werkmap')
    P = boom.L('personen.json')
    A, twijfel = boom.aliassen(P)                       # dubbel nummer -> nummer waar de gegevens staan
    if str(r) not in P and r not in A:
        boom.stop('nummer %d bestaat niet' % r)

    def nieuw(n):
        s = int(n).bit_length() - r.bit_length()
        return int(n) - (r - 1) * (1 << s) if s >= 0 and int(n) >> s == r else None

    posities = sorted({int(k) for k in P} | set(A))
    binnen = [n for n in posities if nieuw(n)]
    # gegevens die elders staan maar ook bij deze kant horen, worden meegekopieerd; dubbelen binnen de kant blijven dubbel
    bron, alias = {}, {}
    for n in binnen:
        m = A.get(n) if str(n) not in P else None
        if m is not None and nieuw(m):
            alias[str(nieuw(n))] = dict(van=nieuw(m), zeker=n not in twijfel)
        else:
            bron[nieuw(n)] = n if m is None else m

    def om(d):
        uit = {}
        for n in binnen:
            for k in (str(n), str(A.get(n))):
                if k in d:
                    uit[str(nieuw(n))] = d[k]
                    break
        return uit

    personen = {str(k): P[str(v)] for k, v in sorted(bron.items())}

    # een verhaal gaat mee als iedereen erin bij deze kant hoort
    def positie(x):
        if nieuw(x):
            return nieuw(x)
        m = A.get(x, x)                                 # x kan zelf het dubbele nummer zijn
        if nieuw(m):
            return nieuw(m)
        k = [nieuw(n) for n, o in A.items() if o == m and nieuw(n)]
        return min(k) if k else None

    meta = boom.L('verhaal_meta.json', {})
    eigen = {v['vervangt']: v for v in boom.L('tak_%d.json' % r, [])}
    verhalen, M, gemengd = [], {}, []
    for v in boom.L('verhalen.json', []):
        w = dict(eigen.get(v['titel'], v))
        w.pop('vervangt', None)
        nrs = [positie(x) for x in w['personen']]
        if not all(nrs):
            if any(nrs) or v['titel'] in eigen:
                gemengd.append(v['titel'])
            continue
        m = dict(meta.get(v['titel']) or {})
        if m.get('hoofd') is not None:
            h = positie(m['hoofd'])
            if h:
                m['hoofd'] = h
            else:
                del m['hoofd']
        w['personen'] = nrs
        verhalen.append(w)
        if m:
            M[w['titel']] = m
    onbekend = set(eigen) - {v['titel'] for v in boom.L('verhalen.json', [])}
    if onbekend:
        boom.stop('tak_%d.json vervangt een verhaal dat niet bestaat: %s' % (r, ', '.join(sorted(onbekend))))

    # namen van buiten deze kant mogen nergens op de nieuwe pagina staan
    bz = om(boom.L('broers_zussen.json', {}))
    eigen_namen = {p['naam'] for p in personen.values()} | {x[0] for s in bz.values() for x in s.get('l', [])}
    buiten = sorted({p['naam'] for k, p in P.items() if not nieuw(k)} - eigen_namen)
    verboden = boom.L('verboden.json', []) + [r'(?<!\w)' + re.escape(n) + r'(?!\w)' for n in buiten if ' ' in n]

    for m in ('data', 'beeld'):
        os.makedirs(doel + m, exist_ok=True)

    def schrijf(naam, waarde):
        with open(doel + 'data/' + naam + '.json', 'w', encoding='utf-8') as f:
            json.dump(waarde, f, ensure_ascii=False, indent=1)

    schrijf('personen', personen)
    for naam in LIJSTEN:
        d = om(boom.L(naam + '.json', {}))
        if naam == 'huwelijken':
            d.pop('1', None)                            # de partner van de nieuwe beginpersoon hoort niet bij deze kant
        schrijf(naam, d)
    c = boom.L('config.json', {})
    schrijf('config', {k: c[k] for k in ('stand', 'bronnen_tekst') if k in c})
    schrijf('alias', alias)
    schrijf('verhalen', verhalen)
    schrijf('verhaal_meta', M)
    schrijf('verboden', verboden)

    for f in ('web.html', 'web.css', 'web.js'):
        shutil.copy(H + f, doel + f)
    if os.path.isdir(H + 'fonts'):
        shutil.copytree(H + 'fonts', doel + 'fonts', dirs_exist_ok=True)
    for v in verhalen:
        for b in v.get('beelden', []):
            if re.fullmatch(r'beeld/[\w.-]+', str(b[0])) and os.path.exists(H + b[0]):
                shutil.copy(H + b[0], doel + b[0])

    print('%d personen en %d verhalen in %s' % (len(personen), len(verhalen), doel))
    if gemengd:
        print('Niet meegenomen omdat ze ook de andere kant noemen (herschrijven in data/tak_%d.json):' % r)
        for t in gemengd:
            print('  ', t)
    print('Nu: cd %s && python3 %s maak' % (doel.rstrip('/'), os.path.abspath(boom.__file__)))


if __name__ == '__main__':
    main()
