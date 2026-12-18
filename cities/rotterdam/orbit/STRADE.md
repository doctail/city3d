# Rotterdam: strade, ferrovie, ponti (roads.json, bridges.json)

Script: `fetch_nl_roads.py` (modello fetch_dk_roads.py; ~95 s). Input: `data_rotterdam_osm/{strade_principali,strade_locali,ferrovie,ponti}.json.gz`,
`data_rotterdam/{land,harbours,buildings,hist}.json`, `hist_rotterdam.urban_year`. Output: `data_rotterdam/roads.json` (12.4 MB, 185k triangoli, `rail:1` sui binari),
`bridges.json` (0,08 MB, 637 pezzi); impacchettati in `data_rotterdam_src/*.json.gz` (`python -m kit pack rotterdam`).

## Regole
- Strade: motorway..tertiary, residential, unclassified, living_street; pedonali solo nel centro (box -1700..3200 / -2300..1800). Niente ciclabili/sentieri/service/tram, niente tunnel (Maastunnel, Beneluxtunnel esclusi), niente cavalcavia.
- Anno = `urban_year` del punto medio di ogni tratto da ~300 m (+2), tetto 1995; pavimenti: autostrade 1960 [Likely], trunk 1950 [Guessing], rail 1847 [Certain], metro/light rail 1968 [Certain].
- Nastri tagliati su `land.json` (mai sull'acqua; i bacini portuali sono acqua gia' li', quindi niente strade sopra); per anno unione + sottrazione degli anni precedenti, poi triangoli (come DK).
- Ponti: solo `ponti.json`, solo il tratto che attraversa l'acqua (+12 m di attacco). Anno = tabella per nome, altrimenti max(urban_year dei capi + 3, 25o percentile anni edifici/predecessori entro 200 m); su bacino portuale mai prima dello scavo +2.

## Anni dei ponti principali
- Van Brienenoordbrug 1965 [Certain] (secondo ponte 1990, non separato nei dati: tutto a 1965). Kleine Brienenoord 1990 [Likely].
- Koninginnebrug 1876 [Likely]. Rijnhavenbrug (Hoerenloper) 1996 [Likely]. Nieuwe Leuvebrug 1960, Spoorbrug Schie 1895 [Guessing].
- ESCLUSI dal file (gia' altrove, niente doppioni): Willemsbrug (story `history.bridges`: 1879 vecchio, 1981 nuovo [Likely]; li aggiunge `kit build`), Erasmusbrug 1996 e De Hef/Koningshavenbrug 1927 (landmark 3D profile_stack). Maastunnel = tunnel, non disegnato.
- Brienenoord rail: nessun ponte ferroviario separato riconoscibile in OSM, prende l'anno di fallback (>=1847) [Guessing].
- Ponti senza nome in tabella: anno stimato dal contesto [Guessing]; i ponti non scompaiono mai (bridges.json non ha `d`: il vecchio ponte resta).

## Controlli
- `python3 -m kit qa rotterdam`: roads.json PASS (185018 voci, 4 visibili all'inizio, 9998 nel 1800). FAIL residui NON legati alle strade: densita' Delfshaven 1500 / Charlois 1800, regia che parte da 1340 > 1300.
- Immagini 2D (centro e Kop van Zuid, 1880/1900/2026) viste: strade solo su terra, Kop van Zuid vuoto nel 1880 e pieno nel 2026, ponti sul Noordereiland/Koningshaven presenti.
