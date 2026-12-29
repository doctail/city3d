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

## Cook County: unione VERIFICATA (29/12) [Certain]
Script: `check_cook.py`. File in `d/`, da `datacatalog.cookcountyil.gov/resource/<id>.csv`, township_code 70-77:
`x54s-btds` year=2025 (res.csv: pin, char_yrblt), `3r7i-mrz4` year=2025 (con.csv), `csik-bsws` (com.csv: keypin, pins, yearbuilt), `pabr-t5kh` (par.csv: pin, pin10, x_3435, y_3435).
- Unione: sagoma -> particella con il centro piu' vicino (80 piedi), anno per pin10.
- Sagome >= 800 senza anno: recuperate 43.801 su 56.303 (78%); il totale >= 800 passa da 88% a 97%.
- Controllo su sagome con anno: differenza mediana 1 anno, 90% entro 3 [le due fonti sono probabilmente lo stesso catasto, Likely].
- Wrigley Building 1923; Water Tower e Shedd Aquarium: assenti (a mano).

## Regola di riempimento
1. Anno della sagoma; se manca, Cook County.
2. Piccoli (< 800) senza anno: edificio datato piu' vicino (96% ne ha uno entro 100 piedi).
3. Resto: mediana degli 8 vicini (errore: mediana 3 anni, 90% entro 39).
4. Monumenti e torri dopo il 2008: a mano.

## Aperto
- Verificare se nelle sagome mancano del tutto le torri costruite dopo il 2008.
- Prima del 1871 (incendio) la citta' va ricostruita: l'archivio contiene solo gli edifici di oggi.
