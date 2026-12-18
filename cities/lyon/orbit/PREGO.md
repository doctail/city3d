# Lione Long: lista PRE-GO (16/12/2026) — NESSUN GO dato, nessun pod acceso

## 1. Fotogrammi veri (camera orbit_high dello schedule, CPU 1920x1080, 8 campioni, crop 8x5,4 km)
Fogli (da mostrare al proprietario): `qa/preGO_1_antico.jpg` (-43, -42, 177, 1032, 1330, 1496), `qa/preGO_2_moderno.jpg` (1691, 1852, 1912, 1945, 1952, 1998), `qa/preGO_3_oggi.jpg` (2023, 2026).
Giudizio (guardati uno per uno): citta' e fiumi sempre in quadro, nessun mare, colline senza camera dentro; Saona e Rodano continui; ponti presenti dal 1200 (poi tutti dal 1830-1900); nessun edificio nell'acqua. 1944: fuoco/fumo sulla Presqu'ile (evento). Anfiteatro e Part-Dieu leggibili.
Difetti minori NON corretti: (a) punte color crema nel fiume (code di nastri stradali che sporgono nell'acqua: 14 nastri/2.200 m2 al 1330, 188 in tutto nel 2026), cosmetico; (b) nel 1998-2026 la camera guarda la riva sinistra e il fiume resta ai bordi (voluto, c_path).
Non guardata: notte finale (560-610 s), render notte non fatto in locale.

## Misure (data_lyon: buildings + hist, 160.164 edifici)
| anno | vivi | centroide su acqua | <10% su terra |
|---|---|---|---|
| -43 | 0 | 0 | 0 |
| -42 | 5 | 0 | 0 |
| 177 | 2.142 | 0 | 0 |
| 1500 | 6.288 | 0 | 0 |
| 1850 | 17.237 | 0 | 0 |
| 1900 | 34.482 | 1 | 0 |
| 1950 | 63.943 | 1 | 0 |
| 2000 | 123.799 | 3 | 1 |
| 2026 | 145.881 | 3 | 1 |
Residui: 1-3 edifici di riva (ponti/pile), accettabili.
CORRETTO: a -43 c'erano 28 edifici (hist: zone Fourviere/Rue Imperiale gia' in piedi prima dell'inizio). Aggiunto `history.seed_after_start` (opt-in, kit/hist_kit.py): ora 0 a -43, 5 a -42. `data_lyon_src` ripacchettato (landmarks.json.gz era VECCHIO, senza i monumenti v2: il pod avrebbe reso i vecchi; roads.json.gz aggiornato). POD PARITY: 0 differenze.

## 2. QA di regia (kit.regia_check, schedule rigenerato dal kit unito a main)
- Tempo morto >10 s: solo 560-598 s (notte + CTA + fonti, come NYC 586-688). Trattamento: finale notturno senza schede; Subscribe in un tratto con schede ferme da scegliere in `eventi` (non fatto, e' montaggio).
- Camera ferma >8 s con anno +10: 10 tratti (9 con `--aware`: 17-32, 40-51, 59-69, 78-147 (+930 anni), 166-186, 208-243, 376-394, 432-443, 549-597). E' l'orbita lenta: la camera ruota sempre a 0,9 gradi/s, ma il centro resta fermo (NYC approvato: 11 tratti). Il tratto 78-147 s e 166-243 s (anni 177-1500, citta' quasi ferma) e' il piu' debole: onesto, non corretto.
- Coerenza schede/inquadratura (proiezione vera con DEM): corrette le schede 1857-1892 (centro del giro spostato su Fourviere, c_path) e 1944-46 (ponti); target di "Under Fourviere" corretto. Restano fuori quadro: "Pont Pasteur reopens" (1952, target a 3,8 km: sbagliato anche nel dato), "Where two rivers meet" e "Lyon today" (subito dopo lo zoom sulle Confluences), "The bloody week" (bordo alto per ~100 px).
- Rimpi e primi 20 s: guardati (73, 217): citta' e fiume.
- Rampe anni fino a ~28 anni/s tra una scheda e l'altra (rmax 30), picco 375 solo nel rewind: come prima del merge.

## 3. Tempo misurato (locale CPU, stesso crop, 1080p 8 campioni)
- Orbita nuova: 33,8 s/fotogramma (12 epoche), vecchio Lione drone (stesse epoche, stessa scena): 37,9 s -> rapporto 0,89. Pod vecchio Lione misurato 1,23 s/fotogramma -> orbita ~1,1 s [Likely].
- 6.697 fotogrammi veri: 2,05 h + scena giorno+notte ~1 h (vecchio Lione ~30 min/processo) = ~3,1 h; con ricostruzione (minterpolate ~1 s/fotogramma su 1 CPU, 7.943 fotogrammi: ~0,5 h con 4 processi, fino a ~2 h con 1) sul pod: 3,6-5,1 h. NYC misurato 5,5 h vs stima 3,7 h: fattore 1,5 [Likely].
- Esito onesto: 3,1-4,6 h, sotto 4 h NON garantito se la ricostruzione resta sul pod. Prezzo pod 0,39-0,6 $/h (5080/A40, dati NYC) -> ~1,2-2,8 $; il prezzo vero e' quello dell'accensione.
- Leve misurate: (1) ricostruzione fuori dal pod (toglie 0,5-2 h); (2) passo 6: 5.813 fotogrammi invece di 6.697 (-13%, ~16 min), qualita' 30,2 dB contro 31,9 dB del passo 4 (orbita, anni fermi; NYC 31,4): visibile poco; (3) notte rada: -900 fotogrammi (~17 min). Raccomandato: passo 4 + ricostruzione fuori dal pod = ~3,1 h.

## 4. Regressione NYC
`cities/nyc/orbit/make_orbit.py` rigenerato con il kit di origin/main e con il kit unito: schedule IDENTICI. L'opzione DEM di Lione e' ora opt-in (`orbit.dem`), default spento. Nota: lo schedule NYC committato in `cities/nyc/orbit/long/` NON coincide con la rigenerazione (anche con il kit di main: cambiati dal kit di Marsiglia years/cam/zoom_t); non toccato.

## Manca ancora prima di un GO
Overlay/audio del nuovo schedule (years/eventi/labels/labs, subscribe_t), schede con date S2 non rilette (conf medium/low), guglie Saint-Nizier [Guessing], render notte non visto, Pont Pasteur (dato).

## Diff-check file di render (md5 aggiornati dopo il merge di main 98cbe41; clone pulito verificato, vedi sotto)
    e6c4d3e8f8e44b058919cdf4927c5ccc  build_render.py   (dopo merge main con fix Parigi merge_parts+nm; fotogramma 1323 rirender: identico pixel per pixel (diff max 0) al precedente)
    92e7036cb46d135b8a56b05f31571e1e  run.sh           (17/12, commit fdf608b: PAR=N processi paralleli, FILLJOBS 2; prima 9d07f078 = b5f60e6)
    d6da9e4c3936d04fc17ab93a6c7194a4  kit/regia_kit.py   (16/12 sera: opzioni early, dopo il commit f43c0d4)
    7f287763d032b8bce85e399bded07783  kit/hist_kit.py
    1f89f49fbf2c1a6b312dd46980a9ef3f  tools/render_sparse.py   (17/12, fdf608b: only --part/--of, fill riprende; prima 1b23fdf3)

## 5. Inizio piu' veloce (16/12/2026, ordine del proprietario) — SOSTITUISCE i numeri di durata/fotogrammi sopra
Difetto confermato su Lione: nei primi 30 s (dopo il rewind) l'anno stava fermo il 90% del tempo (-43 -> -20), la camera si muoveva a 30 m/s (centro del giro fermo, bersaglio 3 m/s), nessuna scheda nuova per ~13 s a -43.
Opzioni nuove nel kit, tutte opt-in e SPENTE di default (NYC rigenerato prima/dopo: schedule identici):
- `regia.early {until_year, hold_scale, hold_min, rate_mul, creep}`: prima di until_year i cartelli/soste senza monumento sono piu' brevi (x0,8, min 4,2 s), le corse tra voci x2, e durante i cartelli l'anno scorre piano (creep 2,5 anni/s, mai oltre la voce dopo).
- `orbit.early {until_t, deg_s, pan, pull}`: nei primi 40 s giro piu' rapido (2,0 gradi/s invece di 0,9) e centro che scivola sul bersaglio di ogni scheda senza monumento (pan 0,8; quota -30%).
Lione: until_year 180, scale 0,8, min 4,2, mul 2, creep 2,5; orbit.early until_t 40, deg 2,0. Nessuna scheda aggiunta. Schede 197 e 534: hold_s 6,5 (tolgono i nuovi intervalli di 10-11 s).
Durata: **600 s** (era 610), night_t 550: il tempo risparmiato nella fase antica non va a rallentare le corse successive (altrimenti gli intervalli 197->443 e 534->798 passavano 10 s). Tutto il resto dello schedule si sposta in anticipo (fino a -10 s); b_start 260 invariato.
regia_check: tempo morto >10 s solo 550-588 (notte+CTA+fonti, come prima); camera ferma con anno +10: 7 tratti con --aware (erano 9).
Rewind (3-9,5 s) e titolo a 9,5 s invariati; il rewind inquadra la citta'.
Fotogrammi: 14.400 totali; piano rado passo 4 con `--full 0:40 550:700` (giro piu' veloce: 0-40 s sempre completi): **6.885 veri** (48%), prima 6.697. Tempo pod ~ +3% sui fotogrammi veri: 6.885 x 1,1 s = 2,1 h + scena ~1 h = ~3,1-3,2 h (ricostruzione fuori dal pod) [stessa base di sopra, Likely].
Fogli: `qa/inizio_1_0-40s.jpg` (10 fotogrammi 1080p, uno ogni 4 s, 0-40 s).

## 6. Chiusura difetti prima del GO (16/12/2026, notte)
- Schede fuori quadro corrette (`cities/lyon/orbit/card_check.py`: proietta il bersaglio di ogni scheda e sosta nella camera vera dello schedule, margine 0,85; tutte in quadro tranne i bersagli "zona storica" non risolvibili, dove la camera segue la citta'):
  - "Pont Pasteur reopens": il ponte e' vero (OSM way 173017494/4268703, 45,7334 N 4,8205 E, Confluence: NON era un dato sbagliato) ma sta a 3,8 km dal giro e non entra mai in quadro. Scheda tolta, il fatto passa nella scheda "Lafayette reopens" (S6, 7 s): "Pont Pasteur, farther south, follows in 1952".
  - "Where two rivers meet": ora e' la scheda-zoom sul Musee des Confluences (lm 2014,4-2014,97; la sosta separata e' tolta): museo in quadro durante la sosta (fotogramma 12878 guardato).
  - "Lyon today": bersaglio area 3,5 km tolto (la camera inquadra la citta' intera), hold 9 s. "The bloody week": centro del giro spostato a nord nel 1828-1836 (c_path), Croix-Rousse in alto ma dentro (max 0,71). "The emperor speaks", "The Rhone breaks out/The emperor visits" e la sosta della piena 1856: bersagli riportati in quadro.
  - Fotogrammi veri guardati: `qa/schede_1.jpg` (55, 353, 397, 403, 409, 470 s) e `qa/schede_2.jpg` (530, 536,6 con museo, 545, 548 s).
- Notte finale: `qa/notte_finale.jpg` (560, 570, 580, 590 s, 1080p CPU): citta' leggibile (strade chiare, finestre, torri Part-Dieu, fiume scuro), scura ma senza difetti gravi; le punte crema nel fiume NON compaiono in questi 4 fotogrammi.
- regia_check dopo le correzioni: tempo morto >10 s solo 550-588 (notte+CTA+fonti); camera ferma con anno +10: 7 tratti (6 con --aware). Durata 600 s, night_t 550, 14.400 fotogrammi; piano rado passo 4 `--full 0:40 550:700`: **6.881 veri** (giorno 5.922 fino a 13.441 + notte 1.080 da 13.321).
- `kit qa lyon` gira (fix `kit/qa.py`: `history.seed_after_start` booleano rompeva il controllo; era rotto anche su main); analizza ancora lo schedule drone vecchio in radice, non l'orbita: i controlli utili per l'orbita sono regia_check e card_check.
- NYC: `kit/regia_kit.py` non toccato (md5 identico) -> nessuna regressione possibile.

## 7. GO rifatto con PAR=3 (17/12/2026): commit fisso fdf608b (main)
Diff `b5f60e6..fdf608b` sui file di render: SOLO `run.sh` e `tools/render_sparse.py` (+ `tools/fortfix_merge.py`, non usato da Lione). `build_render.py` (e6c4d3e8), `kit/regia_kit.py` (d6da9e4c), `kit/hist_kit.py` (7f287763), `data_lyon_src`, `cities/lyon/orbit/long/*` (piano d2f3bfd3, schedule de271b0b) identici.
- Copertura (`render_sparse.py subset` + `only --part P --of N`, schedule 600 s, piano.json): giorno 1-13.441 = 5.922 fotogrammi, notte 13.321-14.400 = 1.080. PAR=1: 5.922 / 1.080; PAR=2: 2.961+2.961 / 540+540; PAR=3: 1.974x3 / 360x3. In ogni caso somma = unione = base, 0 doppioni, 0 buchi, stesso ordine (blocchi contigui).
- Pixel: fotogramma 9000 (anno 1843) CPU 480x270, 4 campioni, crop -2500 -2500 2500 2500: (a) codice nuovo come SECONDO fotogramma di un processo (`--only 4004,9000`), (b) codice nuovo da solo (`--only 9000`), (c) worktree di `b5f60e6` (`--only 9000`): differenza pixel massima 0 in tutti e tre (i fotogrammi non dipendono dall'ordine ne' dal processo). Il render completo a 1080p non e' stato rifatto: `build_render.py` e' byte-identico.
- Clone pulito di fdf608b: md5 dei 5 file sopra e di `cities/lyon/orbit/long/*.json` uguali; POD PARITY (`kit.gate.pod_parity('lyon', data_lyon)`): 0 differenze. `run.sh` con PAR non impostato: un solo processo, stesso comando di prima (`--part 0 --of 1` = tutta la lista; `set -e` verificato); nessun file NYC/kit cambiato nel diff, NYC invariato.
- NON verificabile in locale (nessuna GPU qui): VRAM di 3 processi e guadagno di PAR=3. Nel GO: controllo `nvidia-smi dmon`, fallback PAR=2.
