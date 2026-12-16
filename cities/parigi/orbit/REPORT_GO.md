# Parigi Long orbita alta: preparazione GO pod (nulla lanciato sul pod)
Commit di render `c8f4e9b` su `main`. GO: `cities/parigi/orbit/GO_POD_LONG.md`.

## Scelta: passo 8, 5 campioni
- Piano `long/piano_step8.json`: 4.566 fotogrammi di giorno (1-16.080) + 166 di notte (15.961-17.280) = 4.732 su 17.280. Zoom (17), primi 20 s e coda dalla notte completi. Passo 6 darebbe 5.331 render (5.110+221).
- Passo 8 non e' stato misurato per qualita' di ricostruzione (misure del kit: orbita lenta 31-35 dB a 1 su 4) [Guessing: regge, la camera ruota a 0,9 gradi/s].

## Misure locali (CPU 4 core, 1080p, 6 campioni, scena completa, 8-12 fotogrammi veri a epoche diverse)
- 25,2 s a fotogramma (12 fotogrammi, 1190-2026) e 26,5 s (8 fotogrammi con ponti e mura uniti). Costruzione scena ~490-730 s, 12,7-13,2 GB RAM.
- NYC con lo stesso metodo: 24,2 s (8 campioni). Rapporto Parigi/NYC per fotogramma = 1,10 a 6 campioni, ~1,35 a parita' di campioni.
- Costo dei cambi (`tools/costo_cambi.py`, gate): 249.183 cambi, ~0,83 h su budget 1,0 h, max 7.249 in un fotogramma. Marsiglia 0,11 h.

## Stima ore pod [NON misurata sul pod]
- Base NYC pod 2,78 s/fotogramma (8 campioni, tutto compreso) x 1,10 = 3,05 s a 6 campioni; a 5 campioni ~2,9 s x 4.732 = 3,8 h; piu' ~0,3 h di scena (2 scene, ~3x NYC) = ~4,1 h.
- BASSA 3,8 h; ALTA 4,6 h (il costo dei cambi di Parigi supera NYC e non e' separabile dalla base). Limite del proprietario 4 h: **rischio di sforare**. Dopo 15 min si misura; se >2,8 s/fotogramma si scende a SAMPLES=4 (rilancio, riprende).

## Decisioni del proprietario: valori nei file del commit
- Look: `city_parigi.json` `look_default: lite` (decisione del 30 ott), look AgX Punchy, exposure -0,5, `look_lite.samples 6` (SAMPLES=5 vale). **Parigi NON ha** palette Ledger, `ground_tint` Sentinel, navi `traffic.json` ne' saturazione 1,7 di Marsiglia: e' il look di ottobre, non i "colori nuovi". Va deciso dal proprietario guardando i fotogrammi.
- Canale: `story.json` montaggio.channel.
- Monumenti: 20 a profilo (Tour Eiffel 912 primitive ecc.) + ponti, mura, stazioni del Year Built (`landmarks_legacy`, 16.112 parti) uniti con `cities/parigi/orbit/merge_legacy_landmarks.py`. Senza l'unione i ponti e le mura sparivano: bug trovato nella prova.

## Regia (misurata sullo schedule)
- 720 s, notte da 660 s, rewind 3,1-9,5 s, titolo 9,7 s, HUD fino a 707,5 s. Nessun intervallo senza scheda/sosta oltre 1 s dal 15,7 s al 660 s; 17 soste da 5 s con anno fermo; vuoto di sole schede massimo 13 s (403-416 s), `subscribe_t` 409 s.
- Fotogramma a 12 s (anno 1190): inquadra la citta' e la Senna. Gate: R2 mediana 2.274 m, inclinazione p95 38 gradi, 1 WARN volo lento (416-476 s, 0,24 anni/s, orbita in corso).
- Gate FAIL gia' presenti nei dati di ottobre: densita' storica di 3 zone (Saint-Germain, Saint-Marcel, Saint-Martin) e corridoi vuoti 1900/1950. Non toccati.

## Verifiche da clone pulito (c8f4e9b)
- Tutti i file richiesti presenti. Dati scompattati da `data_parigi_src` = byte per byte i miei (14 file con `cmp`). `hist_parigi.py` sul clone: "dati gia' preparati".
- Fotogrammi controllati a mano a 1190, 1248, 1533, 1680, 1804, 1846, 1896, 1974, 2019, 2026: citta' e fiume inquadrati, ponti e mura presenti. Edifici sull'acqua: non misurati per anno [NON verificato].

## NON verificato
- Ore e s/fotogramma sul pod; `BPYV=5.3.1` mai provato; conta edifici su acqua per anno; overlay, audio, montaggio, versione LIGHT e capitoli finali (dopo il render).
- Notre-Dame: facciata poco leggibile dagli angoli scelti; Pompidou ancora scatola.
