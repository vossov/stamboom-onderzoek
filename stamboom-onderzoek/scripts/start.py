#!/usr/bin/env python3
"""Maakt een werkmap voor een nieuwe stamboom: python3 start.py WERKMAP ["J. Jansen"]

Kopieert het paginasjabloon, maakt lege gegevensbestanden en haalt (als npm kan) de twee lettertypen op.
Bestaande gegevens worden nooit overschreven.
"""
import os, sys, re, json, shutil, glob, subprocess, tarfile, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))

def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    map_ = os.path.abspath(sys.argv[1])
    for m in ('data', 'beeld', 'zoekers'):
        os.makedirs(f'{map_}/{m}', exist_ok=True)
    for f in ('web.html', 'web.css', 'web.js'):
        if not os.path.exists(f'{map_}/{f}'):
            shutil.copy(f'{HIER}/../assets/{f}', f'{map_}/{f}')
    leeg = dict(personen={}, ouders_alleen_naam={}, huwelijken={}, opmerkingen={}, broers_zussen={},
                details={}, verhaal_meta={}, alias={}, config={}, verhalen=[], verboden=[])
    for naam, waarde in leeg.items():
        pad = f'{map_}/data/{naam}.json'
        if not os.path.exists(pad):
            with open(pad, 'w', encoding='utf-8') as f:
                json.dump(waarde, f, ensure_ascii=False)
    if len(sys.argv) > 2:
        pad = f'{map_}/data/personen.json'
        P = json.load(open(pad, encoding='utf-8'))
        if '1' not in P:
            P['1'] = dict(naam=sys.argv[2], geb='', overl='', plaats='', beroep='', feit='',
                          status='F', bronnen=[], levend=True)
            json.dump(P, open(pad, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not os.path.exists(f'{map_}/voortgang.md'):
        with open(f'{map_}/voortgang.md', 'w', encoding='utf-8') as f:
            f.write(voortgang())
    lettertypen(map_)
    print('Werkmap klaar:', map_)

SOORTEN = ('akten geboorte, huwelijk, overlijden', 'doop-, trouw-, begraafboeken', 'scans gelezen',
           'bevolkingsregister, gezinskaarten', 'militie en leger', 'nalatenschap en notaris',
           'lidmaten, belasting, volkstelling', 'kranten (Delpher en regionaal)', 'boeken en tijdschriften',
           'onderzoek van anderen, dorpssites', 'graven', 'oorlog', 'buitenland', "foto's")

def voortgang():
    takken = [str(n) for n in range(8, 16)]
    tabel = ['| bronsoort | ' + ' | '.join(takken) + ' |', '|---' * 9 + '|']
    tabel += ['| ' + s + ' |' + '  |' * 8 for s in SOORTEN]
    return '\n'.join(['# Voortgang', '', 'Lees dit vóór elke ronde en werk het na elke ronde bij.', '',
                      '## Grenzen en wensen van de gebruiker', '', '',
                      '## Dekking per tak (kolom = nummer van de overgrootouder)', '',
                      'x = gezocht, ! = geblokkeerd, leeg = nog niet', ''] + tabel +
                     ['', '## Open punten', '', '', '## Voor de gebruiker', '', '', '## Geraadpleegd en geblokkeerd', '', ''])

def lettertypen(map_):
    """Optioneel: zonder lettertypen gebruikt de pagina Georgia en het systeemlettertype."""
    doel = map_ + '/fonts'
    if glob.glob(doel + '/*.woff2'):
        return
    try:
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['npm', 'pack', '--silent', '@fontsource/lato', '@fontsource/im-fell-english'],
                           cwd=t, check=True, capture_output=True, timeout=60)
            os.makedirs(doel, exist_ok=True)
            for tgz in glob.glob(t + '/*.tgz'):
                with tarfile.open(tgz) as a:
                    for m in a.getmembers():
                        n = os.path.basename(m.name)
                        if m.isfile() and re.fullmatch(r'(lato-latin-(400|700)|im-fell-english-latin-400)-(normal|italic)\.woff2', n):
                            with open(f'{doel}/{n}', 'wb') as f:
                                f.write(a.extractfile(m).read())
    except Exception as e:
        print('Lettertypen niet opgehaald (niet erg):', str(e).splitlines()[0][:80])

if __name__ == '__main__':
    main()
