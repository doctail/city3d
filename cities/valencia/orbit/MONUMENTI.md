# Valencia: monumenti per soste e Short (camera alta)

Modelli nuovi: `tools/valencia_profiles.py` -> `cities/valencia/models/`, collegati da `cities/valencia/wire_monuments.py`.
Controllati su fotogrammi CPU 640x360 a città 2026. NON controllati: crescita a metà cantiere (`lm_year`).
"Lato" = azimut della camera da cui guardare (gradi da est, antiorario: 0 = da est, 90 = da nord, 180 = da ovest, -90 = da sud).

## Adatti a sosta / Short (nome landmark esatto)
| Landmark | anni fasi (lm_year) | lato | altezza m | voto |
|---|---|---|---|---|
| `La Llotja de la Seda` | 1483-1498 | -135 | 32 | forte (Short) |
| `Mercat Central` | 1915-1928 | -100 | 47 | forte (Short): cupola e pappagallo |
| `Hemisferic` | 1997.3-1998.3 | -100 | 30 | forte (Short): l'occhio |
| `Museu de les Ciencies` | 1998-2000.9 | -100 | 40 | forte |
| `Cathedral` (+ `Micalet`) | Micalet 1381-1429; Cattedrale 1262-1300 e portale 1703-1741 | -140 | 55 | forte (Short). Anni 1381-1429: nominare `Micalet` |
| `Torres de Serrans` | 1392-1398 | 75 (facciata nord, in ombra) | 32 | buona |
| `Torres de Quart` | 1441-1460 | 178, elevazione 46 (strada stretta) | 32 | buona: fori delle cannonate |
| `Estació del Nord` | 1906-1917 | 60 (facciata a nord; arena di fianco) | 30 | buona |
| `Oceanografic` | 2001.5-2002.95 | qualsiasi | 19 | buona |
| `Plaza de Toros` | 1850-1859 | -100 | - | buona (modello invariato) |
| `Agora` | 2008.5-2009.5 | -100 | 73 | media |
| `Palau de les Arts` | 1997.5-2005.8 | -100 | - | media (modello invariato) |
| `City Hall (Casa Consistorial)` | 1906.5-1933 | 10 (facciata est) | 54 | media |
| `Palacio de Comunicaciones (Correos)` | 1913-1922 | 200 (facciata ovest) | 57 | media |

Modelli Sketchfab (2009.5 / 2005.8 in poi, prima il procedurale; `cities/valencia/models/real/`): `Agora`, `Palau de les Arts`.

## Solo di passaggio (campo largo, niente Short)
- Ponti (`Puente del Mar`, `Real`, `Serranos`, `San Jose`, `Trinidad`): sagoma sottile; vanno bene come gruppo in un'inquadratura larga.
- `Estadio de Mestalla`: anello generico (la sosta 1923 regge solo con scheda).

## Da scartare come bersaglio di zoom
`Santa Catalina tower` (torre rossa generica), `Basilica of the Virgin` (tetto piatto), `Palau de la Generalitat`,
`Mercat de Colón`, `Umbracle`: modelli generici; le prime quattro hanno anche date non verificate (conf low).

## Nota
La sosta "City of Arts" punta a `Hemisferic` (1995-2000.9) e "Oceanografic..." a `Palau de les Arts` (2001-09): per l'Oceanografic
usare il landmark `Oceanografic`, per l'Agora `Agora`.
