# Meerdere zoekers tegelijk

Alleen als je subagents kunt starten en de gebruiker dat wil. Eén zoeker per tak of open eind, plus aan het eind een of twee tegenlezers die proberen de zwakste koppelingen en de verhalen onderuit te halen. Een tegenlezer die niets zelf bedacht heeft, vindt meer.

Verdeel over losse takken, niet over generaties binnen één tak: een fout in één ouderpaar maakt alles erboven waardeloos. Tien zoekers met elk een tak kosten niet per se meer dan één die alles doet, maar ze bereiken de limiet wel sneller, en ze zien elkaars vondsten niet. Voor een kleine vraag is één zoeker genoeg.

## Rolverdeling bij een grote ronde

Draai eerst `python3 <skillmap>/scripts/werklijst.py`: dat schrijft per tak `zoekers/tak-8.txt` tot en met `tak-15.txt` en zegt welke tak het zwakst is.

| zoeker | opdracht |
|---|---|
| één per tak | de werklijst van die tak afwerken en per bronsoort melden wat wel en niet bekeken is (`dekking`) |
| kranten en boeken | Delpher: kranten, maar ook boeken en tijdschriften op achternaam plus plaats; die worden makkelijk vergeten |
| oude bedragen | alle bedragen omrekenen volgens `verhalen.md`, met bron |
| huizen en monumenten | `panden.md` |
| tegenlezers, aan het eind | de zwakste koppelingen en de verhalen proberen onderuit te halen |

Schrijf de vaste afspraken in één bestand in de werkmap en laat elke zoeker dat eerst lezen; dan hoef je ze niet per opdracht te herhalen en vergeet je er geen.

Zet in elke opdracht (of in dat bestand):

- de werkmap, en dat de zoeker `data/` niet zelf wijzigt maar alleen zijn resultaatbestand in `zoekers/<naam>.json` schrijft;
- welke nummers en welke vraag, en wat er al bekend of al doorzocht is;
- de grenzen die de gebruiker stelde: onderwerpen die niet op de pagina mogen en familie of stambomen die erbuiten blijven. Een zoeker weet daar niets van als jij het niet zegt;
- de vaste regels uit SKILL.md letterlijk (niets verzinnen, levenden niet onderzoeken, niet inloggen of betalen, controles niet omzeilen);
- de grens voor Delpher/KB: alleen via `zoek.py`, geen eigen scripts ernaast. Geef de kranten aan één zoeker; meer zoekers halen daar niet meer op, de grens is gezamenlijk;
- letterlijk: geen downloadlinks openen, geen sites die automatisch bezoek weigeren, geen accounts van de gebruiker doorzoeken. Zoekers gaan hier in de praktijk soms overheen, dus controleer het in hun verslag;
- dat hij in zijn verslag alle geraadpleegde bronnen noemt, ook die niets opleverden;
- dat hij tabbladen sluit die hij opende;
- dat hij zijn resultaatbestand tussendoor wegschrijft, niet pas aan het eind. Een herstart of limiet kan een zoeker afbreken; met een bestand kun je hem hervatten of een ander verder laten gaan;
- dat hij eerst de lijst met geweigerde sites in de werkmap leest en die aanvult zodra een site weigert. Anders komt een tweede zoeker via een andere weg op dezelfde geweigerde site;
- dat hij niet wacht op toestemming: een toestemmingsvraag van een zoeker ziet de gebruiker soms niet. Regel downloads vooraf in het gesprek (titel en bron); wat niet geregeld is slaat de zoeker over en meldt hij;
- teksten die op de pagina komen (`feit`, `weetje`) zijn gewone taal voor de lezer: geen "ik" of "onze", geen statusletters, niets over het zoekwerk;
- uit een overschrijving of klapper is een vondst W, niet A;
- een kort eindbericht: wat gevonden, wat niet, wat alleen de gebruiker kan doen.

Wacht een zoeker toch op toestemming, zeg de gebruiker dan welke, en dat hij die geeft in de toestemmingsvraag van de app, niet in de chat.

## Resultaatformaat

`python3 <skillmap>/scripts/samenvoegen.py zoekers/naam.json` verwerkt dit. Alle delen zijn optioneel.

```json
{
  "personen": {"16": {"naam": "Piet Jansen", "geb": "ged. 3 mei 1761", "overl": "4 jun 1830",
                      "plaats": "Zwolle", "beroep": "", "feit": "", "status": "A",
                      "bronnen": [["https://www.openarchieven.nl/...", "Doop 1761"]]}},
  "aanvullingen": {"8": {"beroep": [["1910", "timmerman", "https://...", "Geboorteakte"]],
                         "adres":  [["1920", "Kerkstraat 1, Zwolle", "https://...", "Gezinskaart"]],
                         "weetje": [["Zin met een vondst.", "https://...", "Krant, datum"]]}},
  "broers_zussen": {"8": {"l": [["Anna Jansen", "1875 – 1876", "Zwolle", "https://..."]], "h": 2}},
  "verhalen": [{"rubriek": "Werk", "titel": "...", "tekst": "...", "personen": [8, 16],
                "bronnen": [["https://...", "..."]], "jaar": 1874}],
  "dekking": {"militie": "gedaan: ... / niet gedaan: ..."},
  "bevestigd": {"40": ["De doop noemt zoon en vader.", "https://...", "Doopboek, blz. 12"]},
  "tegenspraak": ["..."],
  "kandidaten": ["..."],
  "documenten": [{"url": "https://...", "titel": "...", "gelezen": true}],
  "twijfel": ["..."],
  "voor_jou": ["wat alleen de gebruiker kan doen, met precieze vindplaats"]
}
```

`bevestigd` zet de bron erbij; de status hoog je zelf op nadat je het hebt nagekeken. `h` is het aantal broers en zussen die wel bekend zijn maar niet getoond worden omdat ze nog kunnen leven. Adressen alleen tot 1950. Na samenvoegen: verhalen wegen (`boom.py weeg`), `nakijken.py`, dan bouwen. Lees `twijfel` voordat je iets als zeker vertelt. Kijk of nieuwe vondsten botsen met wat er al staat voordat je ze samenvoegt, en meld de gebruiker alleen de samenvatting.
