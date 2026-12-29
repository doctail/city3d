# Chicago: anni di costruzione (misurato il 29/12/2026)

Fonte: `data.cityofchicago.org` `syp8-uezg`, 820.606 sagome. Script: `check_anni.py` (CSV in `d/`: b.csv = attributi, s.csv = `shape_area`, `bldg_name1`).

## Cosa manca [Certain]
- Con anno 54,4% (centro 5 km 53,5%).
- Senza anno 373.921; 366.765 di questi non hanno neppure superficie e piani.
- Area della sagoma: mediana 490 (piedi quadrati) senza anno, 1.302 con anno.
- Sagome >= 800 piedi quadrati: 417.536 con anno, 56.304 senza (88% con anno).
- Torri >= 10 piani nel centro: 96,5% con anno.
- Anni fermi al ~2008: 239 edifici nel 2010, meno di 70 l'anno dopo. Picco 2006 (14.778) sospetto.
- Senza anno anche Wrigley Building (27 piani).

## Lettura [Likely]
- I piccoli senza anno sono in gran parte garage e capanni dietro le case.

## Riempimento proposto (non ancora fatto)
1. Piccoli (< 800): anno dell'edificio datato piu' vicino.
2. Grandi (>= 800): Cook County Assessor se l'unione riesce, altrimenti mediana degli 8 vicini (errore misurato su case datate: mediana 3 anni, 75% entro 13, 90% entro 39).
3. Monumenti e torri dopo il 2008: a mano, da fonti.

## Aperto
- Cook County (`datacatalog.cookcountyil.gov`) bloccato dalla rete dell'ambiente.
- Prima del 1871 (incendio) la citta' va ricostruita: l'archivio contiene solo gli edifici di oggi.
