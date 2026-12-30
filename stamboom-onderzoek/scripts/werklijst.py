#!/usr/bin/env python3
"""Maakt per tak (de acht overgrootouders) een werklijst voor een zoeker: python3 werklijst.py [MAP=zoekers]

Draai in de werkmap. Alleen overleden rechtstreekse voorouders; wie nog kan leven blijft eruit.
Zegt per tak ook in één regel hoe dun of zwak ze is, zodat je weet waar de volgende beurt heen moet.
"""
import os, sys, re, json, time
import boom

def lees(naam, leeg):
    try:
        with open(f'data/{naam}', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return leeg

# ruwe herkenning aan bronlabels en teksten: een aanwijzing, geen bewijs dat de soort echt doorzocht is
SOORTEN = {'kranten': r'resolver\.kb|delpher|courant|krant', 'nalatenschap': r'memorie', 'militie': r'militie|stamboek|loteling',
           'notaris': r'notari|testament', 'lidmaten': r'lidma', 'bevolkingsregister': r'bevolking|gezinskaart|volkstelling',
           'graf': r'\bgraf|begraafplaats'}

def tak(n):
    g = n.bit_length() - 1
    return n >> (g - 3) if g >= 3 else 0

def main():
    if not os.path.exists('data/personen.json'):
        raise SystemExit('Geen data/personen.json: draai dit in de werkmap.')
    doel = sys.argv[1] if len(sys.argv) > 1 else 'zoekers'
    P, D, V = lees('personen.json', {}), lees('details.json', {}), lees('verhalen.json', [])
    KV = lees('ouders_alleen_naam.json', {})
    A = boom.aliassen(P)[0]                      # dubbel voorkomend nummer -> nummer waaronder de persoon staat
    grens = time.localtime().tm_year - 109
    os.makedirs(doel, exist_ok=True)
    gemaakt = 0
    for t in range(8, 16):
        regels, derden, open_, zonder = [], 0, 0, 0
        for k, p in sorted(P.items(), key=lambda x: int(x[0])):
            n = int(k)
            if tak(n) != t or p.get('levend'):
                continue
            jaar = re.findall(r'\d{4}', p.get('geb', ''))
            if not p.get('overl') and not p.get('overleden') and (int(jaar[0]) >= grens if jaar else n < 32):
                continue                                                    # kan nog leven
            tekst = json.dumps([p.get('bronnen', []), D.get(k, {})], ensure_ascii=False)
            heb = ', '.join(s for s, r in SOORTEN.items() if re.search(r, tekst, re.I))
            vader, moeder = str(2 * n) in P or 2 * n in A, str(2 * n + 1) in P or 2 * n + 1 in A
            mist = []
            if not vader and not moeder:
                mist.append('ouders' + (' (alleen namen: %s)' % ' x '.join(KV[k]) if k in KV else ''))
                open_ += 1
            elif not (vader and moeder):
                mist.append('vader' if not vader else 'moeder')
            if not p.get('overl'):
                mist.append('sterfdatum')
                zonder += 1
            if p.get('status') == 'D':
                mist.append('akte (nu alleen van derden)')
                derden += 1
            elif p.get('status') == 'W':
                mist.append('bewijs (nu waarschijnlijk)')
            regels.append(f"{n} | {p.get('naam', '')} | {p.get('geb', '')} | {p.get('overl', '')} | {p.get('plaats', '')} | "
                          f"{p.get('status', '')} | {heb} | {', '.join(mist)}")
        if not regels:
            continue
        naam = P.get(str(t), {}).get('naam', 'onbekend')
        samen = f"{len(regels)} voorouder{'' if len(regels) == 1 else 's'}, {derden} alleen van derden, {open_} open eind{'' if open_ == 1 else 'en'}, {zonder} zonder sterfdatum"
        kop = [f'# Tak {t} ({naam}): {samen}.',
               '# Vader van n is 2n, moeder 2n+1. Kolommen: nr | naam | geboren | overleden | plaats | status | al gevonden soorten | nog nodig',
               '# Zelfde persoon als een ander nummer (niet opnieuw invoeren): ' + ', '.join(f'{a}={b}' for a, b in sorted(A.items()) if tak(a) == t),
               '# Bestaande verhalen: ' + ' · '.join(v['titel'] for v in V if any(tak(int(i)) == t for i in v.get('personen', [])))]
        with open(f'{doel}/tak-{t}.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(kop + regels) + '\n')
        print(f'tak {t} ({naam}): {samen}')
        gemaakt += 1
    print(f'{gemaakt} werklijsten in {doel}/' if gemaakt else 'Nog geen overleden voorouders vanaf de overgrootouders.')

if __name__ == '__main__':
    main()
