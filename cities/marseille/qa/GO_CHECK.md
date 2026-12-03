# Marseille: GO check (3/12/2026, agente yb-qa/yb-camera)

Esito: **pronta per il GO**, in attesa che il proprietario veda i fotogrammi (punto 3) e del GO scritto della chat. Regia, QA, gate, acqua, colori nuovi, marchio: a posto.

## Lista a 5 punti (CLAUDE.md athens-properties)
1. **Decisioni del proprietario attive nel file che il pod scarica**: OK.
   - Marchio: `story.montaggio.channel` = "Timelapse Cities" (come NYC), testi di consegna aggiornati (REDDIT, COPERTINE, CONSEGNA tag, SHORT tag). Nessun "Ledger of Cities"/"Year Built" residuo nei testi di Marsiglia (grep). [Certain]
   - Colori nuovi: ATTIVI (decisione chat 3/12, ordine del proprietario 24/11). `city.look` in story.json = ricetta Pittsburgh/Roma con la palette Sentinel di Marsiglia: saturation 1,7, street_gain 1,3, rb_tol 0,06, water_color blu-verde mediterraneo (#0e4f63/#1a6f82, scelto a occhio), water_coat/glint come Pittsburgh, field_colors olive/ocra (#4b551b ... #78642e, riferimento STYLE), sun_el 34, sun_energy 1,78, sky_light 0,167, sky_ramp e sky_tint di Pittsburgh, **exposure -1,0** (Pittsburgh -1,6). `ground_tint`: rete Sentinel raggiungibile, generato `cities/marseille/ground_tint.png/.json` (scena 31TFH 29/6/2025, tinta 0,79-1,35). `city_marseille.json` rigenerato (cambiano exposure, sun_el, style, field_colors, ground_tint) e committato: il pod lo usa com'e'. Il banner di run.sh NON stampa il look: verifica sul file (exposure -1.0, sun_el 34, ground_tint presente). Il gate resta WARN/0 FAIL.
   - Taratura (p90 della luminanza, 960x540, 28 fotogrammi): pre-1850 0,68-0,73 (acqua/campi ~0,6-0,7), citta' moderna 0,74-0,87. Prima dei colori nuovi: 0,53. Target STYLE 0,76-0,88 NON raggiunto prima del 1850: a -0,9 di exposure la citta' moderna si brucia (5-7% dei pixel >0,98), quindi -1,0 e' il compromesso. Pittsburgh -1,6 e' la ricetta, Marsiglia piu' chiara perche' scene mediterranee. [Likely, il target esatto non e' nel repo: interpretato come p90 di luminanza]. Strade molto chiare (street_gain 1,3 come Pittsburgh): se troppo, abbassare a 1,1 (rifare il foglio, ~12 min).
   - Navi: NON servono per Marsiglia (decisione chat 3/12: nessuna decisione le prevede). `ships` assente nel city json. [Certain]
2. **Fotogrammi veri per epoca + acqua**: OK (sotto).
3. **Il proprietario vede i fotogrammi**: DA FARE dalla chat. Pronti: `cities/marseille/qa/final/sheet_A.jpg`, `sheet_B.jpg`, `sheet_C.jpg`, `sheet_D.jpg` (28 fotogrammi 960x540, t=12..655 s, -600..2024) e `cities/marseille/gate/contact_sheet.jpg`.
4. **Costo con base misurata**: sotto.
5. **Commit su main + diff-check**: commit su main di city3d (hash nel messaggio finale). `kit gate` PARITY pod: PASS (md5 identici dei dati). Il pod deve mostrare nel banner: commit del GO e `schedule 678.0 s, lens 32`.

## 1. Regia (misure su schedule_marseille.json, 678,0 s, 16.272 fotogrammi)
- Tempo morto >10 s: **0** (prima 4: 378-392, 403-416, 534-545, 592-643).
- Camera ferma >8 s con anno +10, strumento standard: 4 (9-28, 54-70, 186-196, 278-287 s); con `--aware` (finestre con hover dichiarato escluse, sguardo misurato come escursione massima): **0**. I 4 tratti standard contengono tutti un hover vero a anno fermo (Greci 15,7-22,7; Cesare 63,6-69,7; Re Renato 183,7-188,7; ferrovia 279,5-284,5): sono falsi positivi dello strumento, controllati a vista sui fotogrammi t=18, 66, 186, 281. Prima: 10 tratti standard.
- Inquadratura (nuovo `cities/marseille/qa/framing_check.py`): secondi con lo sguardo fuori dalla citta' dell'anno 90 -> **0**; secondi con lo sguardo sul mare 65 -> **0**.
- Prime 20 s e rewind: fotogrammi t=0-11 (gate) e t=12, 18: camera sulla citta' (Marsiglia 2026 poi Massalia), non sul mare. [Certain, visto]
- Leve usate (solo camera e schede, anni degli hover invariati):
  - `regia.drone`: `pitch_max` 38 (era 30), `leg_vmin` 40, `t_leg_min` 5, `open_speed` 100; `regia.card_look` 1,5; `max_duration` 720 (durata naturale 678,0).
  - NUOVO opt-in nel kit (default invariato per le altre citta'): `regia.look_city {w 0.9, sweep 0.5, period 35, rmax 1200}` in `kit/regia_kit.py`: fuori dagli hover lo sguardo va verso il centro della citta' dell'anno con un giro lento (i tratti con archi laterali guardavano mare e campagna). Se il centro e' troppo sotto la camera, il punto guardato va oltre, alla distanza che rispetta `pitch_max`.
  - Una sosta nuova: Euromediterranee 1995 (hover 7 s su area Joliette, `area:[43.3055,5.3670,500]`, coordinate [Likely]): spezza un volo da 110 s.
  - 12 schede reali nuove (fonti S33-S40 in story.json, tag conf): 1911 popolazione 550.619 (S2), 1924 Opera House (S2; "sul sito del Grand Theatre" e' conoscenza generale [Likely]), 1931 popolazione 800.881 (S2), 1984 metro linea 2 (S2), 1993 tunnel Prado-Carenage (S2), 2016 Metropoli Aix-Marseille-Provence (S2), 2016 Euro 2016 al Velodrome (S39, [Likely]: pagina letta dice solo "stadio ospitante"), 2018 crollo Rue d'Aubagne 5 nov 2018, 8 morti (S33), 2020 lockdown 17 mar-11 mag (S37), 2023 Coppa del Mondo di rugby 10 e 21 set (S40), 2024 fiamma olimpica con la Belem a Marsiglia (S34, target Vieux-Port), 2024 vela alla Marina e calcio al Velodrome (S35, S38). Tutte verificate su pagine Wikipedia aperte (WebFetch), non inventate. Alcune `hold_s` portate a 6-7 s per riempire il volo finale (la camera sale alla veduta finale in ~50 s).
- Durata: 655,3 -> 678,0 s (schede nuove + volo). Orari dei capitoli di METADATA/CONSEGNA da ricalcolare dopo il render (erano provvisori).
- R2 (gate): distanza mediana camera 1.689 m (35 mm eq., soglia 1.200; riferimenti Copenhagen 1.397, Parigi 1.427); inclinazione p95 43 gradi, 99,6% sotto 45; 0 voli >=12 s sotto 0,4 anni/s; 0 salti; velocita' max 195 m/s, accelerazione 111 m/s2 (limiti 250/120).

## 2. QA / gate
- `kit qa marseille`: **WARN, 0 FAIL**. `kit gate marseille`: **WARN, 0 FAIL**, parity col pod PASS (data_marseille_src rigenerato da zero == dati locali, md5). WARN residui, tutti preesistenti e spiegati: (a) `history.water` 2030 oltre l'intervallo (fine fase "fino a oggi"); (d) aree vuote allungate 1800/1900/1950 e viali larghi gia' visibili 1800/1900 (strade OSM, nota in NOTE_STORIA.md, nessun gutting documentato); banner: modifiche non ancora committate al momento del gate.
- Il gate e' stato rilanciato dopo l'ultima modifica della regia.

## 3. Acqua (`cities/marseille/qa/water_count.py`, stessa logica di `qa/fix/water_fix.py`: <50% della pianta su terra dell'anno)
Edifici vivi sull'acqua: -600: 0 | -500: 0 | -300: 0 | 100: 0 | 400: 0 | 800: 0 | 1200: 0 | 1500: 0 | 1660: 0 | 1800: 0 | 1900: 0 | 1943: 6 | 1950: 6 | 1990: 12 | 2026: 17.
I 17 del 2026 sono piccole strutture OSM (6-346 m2) su moli e darsene (11 vicino a 43,268 5,395-5,400 sul litorale sud/Prado, 5 a nord a 43,351-43,361 5,322-5,429, 1 a 43,285 5,351): moli e darsene moderni [Likely, non verificati uno a uno], tollerati; non toccati. [Certain misura, Likely interpretazione]
Navi: non configurate (punto 1).

## 4. Fotogrammi (qa/final/, 960x540, 6 campioni, CPU, COLORI NUOVI) e stile
28 fotogrammi guardati uno per uno (t, anno): 12 (-600), 18 (-597), 30 (-540), 45 e 47 (-330), 60 (-123), 66 (-49 assedio), 80 (112), 95 (412), 110 (503), 139 (1041), 161 (1252), 186 (1453), 222 (1668), 247 (1749), 281 (1848), 296 (1863), 318 (1871), 352 (1894), 377 (1906), 400 (1920), 465 (1943,1 Saint-Jean), 502 (1956), 540 (1978), 570 (1995), 610 (2014), 640 (2020), 655 (2024).
- Camera sempre sulla citta' (dopo la correzione del 45-47 s, prima sulla campagna). Costa: Lacydon/Vieux-Port, Joliette e Arenc (darsene a pettine 1894-1978) presenti; nessun edificio sull'acqua visibile. Nessuna croce rossa ne' emblema protetto visto. Hover Saint-Jean 1943: isolati presenti prima del dinamitaggio (mostrato 1943,09).
- Difetti noti, NON corretti (fuori dal compito): Lacydon antico e' una baia larga schematica (costa approssimata, nota gia' in `open` card); case a tetti rossi gia' nel 330 a.C.; a t=110 s (503) la citta' e' piccola all'orizzonte (ripresa larga voluta).
- Tempo per fotogramma LOCALE (CPU 4 core, nessuna GPU): 1,9 s a 480x270 4 campioni (gate, 30 fotogrammi); 4,7-5,0 s a 960x540 6 campioni; costruzione scena 9-10 min, 3,7 GB RAM (154.128 edifici + 9.589 predecessori, 2,06 M vertici alberi). Non rappresentativo del pod GPU.

## 5. Costo pod (base misurata)
- Fotogrammi: 16.272 totali (15.913 giorno + 359 notte). Prima: 15.727.
- I colori nuovi non cambiano il numero di fotogrammi; tempo locale per fotogramma invariato (5,0 s a 960x540, 28 fotogrammi, scena 9-10 min). Base: 0,8 s/fotogramma pod storico (Marsiglia, 16/11, scena identica; [Likely], non rimisurato con i nuovi tratti di camera). 16.272 x 0,8 = 13.018 s = 3 h 37 min. Piu' 2 costruzioni scena (giorno + notte) ~30 min ciascuna (stima Lione 145K edifici, Marsiglia 154K: [Guessing] non misurato sul pod) = ~4 h 40 min di pod.
- Euro: Lione ha pagato oltre 5 euro per ~10 h, cioe' ~0,5 euro/h: ~2,3 euro [Guessing, tariffa non verificata]. Crediti vidIQ: 0.

## 6. Popolazioni a schermo (da `city.population`, interpolate dall'overlay)
- 600 a.C. = 2.000 "rough estimate" (2.040 a schermo e' l'interpolazione del primo anno): **[Guessing]**, nessuna fonte (segnaposto dichiarato in NOTE_STORIA). Consiglio: mostrarlo come "about 2,000" o non mostrarlo.
- 350 a.C. = 50.000: [Certain] S1 (History of Marseille: "about 50,000 inhabitants on about fifty hectares").
- 1347 = 25.000: [Likely] S1 dice 25.000 "nel secolo precedente" in prosperita' e 15.000 morti nel 1348.
- 1720 = 90.000 (scheda: "circa 90.000"): [Likely], non nelle pagine EN lette (History of Marseille e Marseille non danno cifre pre-1800).
- 1660 = 62.900 a schermo: NON e' un dato, e' un valore interpolato tra i punti 1347 e 1720 (nessun punto del 1660 in `population`): **[Guessing]**. Fonte non trovata. Per correggere serve un punto datato con fonte (es. 1660) o rendere il contatore a gradini.
- 1800 = 96.413 [Certain] S22; da 1851 in poi censimenti [Certain] S22/S2.

## File toccati
`cities/marseille/story.json`, `kit/regia_kit.py` (opt-in `look_city`), `schedule_marseille*.json`, `montaggio/{eventi,labs}_marseille.json`, `cities/marseille/{regia.txt,regia.png,qa/*}`, testi di consegna (marchio). Nuovi: `qa/framing_check.py`, `qa/water_count.py`, `qa/final/`, `gate/` (dossier). `data_marseille/` locale NON committato (ignorato).
