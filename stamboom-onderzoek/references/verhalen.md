# Verhalen, foto's en bedragen

## Een verhaal

Opbouw: wat gebeurde er, wat zegt de bron, wat is onzeker. Gewone taal, geen opsmuk, eigen woorden; citeer hooguit een korte zin. Overledenen bij naam, levenden niet.

Drie niveaus (`boom.py weeg`): 3 bijzonder (oorlog, redding, een ramp, een verre zeereis of emigratie, een breuk in het leven), 2 verhaal, 1 aantekening (één feitje). Wees zuinig met 3, anders zegt de ster niets meer. Elk verhaal heeft één hoofdpersoon.

Geen verzamelverhalen: uitleg over een naam, huis of plek hoort bij de persoon of het gezin. Naamherkomst zet je bij de oudste voorouder die de naam draagt, met hoe zeker dat is, en één stuk per naam. De familienamen van de acht overgrootouders van de beginpersoon krijgen een verhaal (niveau 2); over andere namen schrijf je een korte aantekening (niveau 1), tenzij de naam echt een bijzondere geschiedenis heeft. Leg het niveau vast in `verhaal_meta.json`, anders schat `boom.py` het zelf.

Loop na elke ronde de feitjes bij de personen nog eens na. Verdronk iemand, voer hij naar Azië, stierf een bruidegom vóór de bruiloft, trouwde iemand opvallend jong: maak er een verhaal van. Wat alleen op een persoonskaart staat, leest bijna niemand.

Schrijf niet wat je alleen vermoedt als feit. "Hij was daar toen" en "de bron noemt die dag" zijn twee verschillende dingen. Zet bij een gevolgtrekking dat het er een is.

Een familieverhaal mag op de pagina als de gebruiker dat wil en het over overledenen gaat. Noem het dan een familieverhaal. Bevestigt geen bron het, zeg dat; dat maakt het niet onwaar.

Extra velden, als je ze hebt: `jaar` (plaats in de tijd), `tijdlijn` ([["09.30", "wat er gebeurde"]]), `stukken` ([[titel, uitgeschreven tekst, uitleg, link, bronnaam]]) voor een kort origineel stuk zoals een brief of logboek dat vrij gebruikt mag worden, en `beelden`.

## Familieverhalen over afkomst

"Wij stammen van de hugenoten (of de Noormannen, of adel) af." Neem het serieus en toets het:

- Wat is de oudste vermelding van de naam, en klopt die met de tijd en het geloof van die groep? Woonde de familie er al vóór de komst van de groep, dan is het onwaarschijnlijk.
- Akten van gewone mensen gaan zelden verder terug dan de 16e eeuw. Alles van eerder is niet te bewijzen; zeg dat.
- Een gewone bijnaam of beroepsnaam is op veel plaatsen los van elkaar ontstaan. Gelijke naam is geen verwantschap.
- De achternaam loopt niet altijd van vader op zoon (een kind van een ongehuwde moeder krijgt haar naam). Kijk dat na voor je iets zegt over een DNA-test: het Y-chromosoom volgt de vaderlijn, niet de naam.

Zeg wat de bronnen wel en niet dragen, zonder het verhaal belachelijk te maken.

## Foto's

Eigen familiefoto's zijn het mooist; vraag daar eerst om. Archieffoto's laten meestal alleen de plek of de tijd zien.

1. Zoek bij het Nationaal Archief, het Rijksmuseum, stads- en gemeentearchieven en Wikimedia Commons.
2. Controleer per foto de licentie én de voorwaarden van de site. Onduidelijk is niet gebruiken, alleen linken.
3. Laat de gebruiker de lijst zien en vraag of je ze mag downloaden. Weigert de site, stop dan; hij kan ze zelf ophalen en sturen.
4. Verklein tot ongeveer 1200 pixels breed, zet ze in `beeld/`, en vermeld maker, jaar, licentie en pagina. Bij CC BY-SA vermeld je ook dat het beeld is aangepast.
5. Zeg in het onderschrift eerlijk wat je ziet: "Dezelfde straat, veertig jaar later" of "Of hij hier liep is niet bekend."

## Oude beroepen en ambten

Een gezworene, waarsman of droogscheerder zegt de lezer niets. De pagina legt oude woorden uit bij de persoon, uit de lijst `GLOSS` in `web.js`. Staat er een woord in de boom dat niet in de lijst zit, voeg het toe met één gewone zin. Weet je niet zeker wat het inhield, schrijf "waarschijnlijk".

## Bedragen van vroeger

Reken elk oud bedrag om, in de verhalen én bij de persoon: gulden, daalder, stuiver, franc, mark en andere munten. Eén vergeten bedrag valt de lezer meteen op. `boom.py maak` waarschuwt voor een bedrag zonder omrekening in dezelfde zin; loop die lijst leeg.

- Gebruik voor alle bedragen dezelfde twee bronnen: vanaf 1824 de prijscijfers van het CBS, daarvoor de prijsreeks van het IISG, "Reconstructing the CPI Netherlands" (vanaf 1450, doi.org/10.34894/6XKTMN). Geen reken- of hobbysites zonder verantwoording.
- De IISG-gegevens staan op DataverseNL, dat automatisch ophalen weigert. Vraag de gebruiker ze zelf te downloaden en mee te sturen, en ga er niet omheen. In `cpi-netherlands2021.xls`, blad `series`, geeft de kolom "1 guilder in year X is worth in Euro in 2021" de waarde in 2021; vermenigvuldig die nog met de prijsstijging van 2021 tot nu volgens het CBS.
- Noem de gebruikte reeks bij de bronnen. Rond 1825 tot 1850 komt de IISG-reeks duidelijk lager uit dan die van het CBS, dus vergelijk geen bedragen die elk uit een andere reeks komen zonder dat te zeggen.
- Schrijf de eerste keer "qua koopkracht nu ongeveer € …", daarna "nu ongeveer"; rond af op twee cijfers en houd "per jaar" of "per dag" erbij.
- Andere munt (francs in de Franse tijd, mark in Duitsland): eerst naar guldens met de koers van toen, met een bron, dan naar nu.
- Een rij bedragen (belastingklassen, een boedel): één omrekening in de zin zelf is genoeg.
- Geen betrouwbare bron voor dat jaar: laat het oude bedrag staan, zeg waarom, en schat niet.
