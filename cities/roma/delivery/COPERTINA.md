# Roma: miniatura (formula Timelapse Cities / Lione: `753 BC > NOW`) - BOZZA, finale dopo il video del pod

Regole (analisi/ctr/MINIATURE.md + R14): un soggetto leggibile a 168 px, luminosa e satura, due meta' intere di citta', anno = primo anno del video (753 BC) a sinistra, NOW a destra, nome citta' enorme, niente bandiere ne' tag canale, 3-4 parole. Niente cold open, niente evento drammatico in miniatura/titolo.

**Bozza:** `miniatura_BOZZA_753BC_NOW.jpg` (da `cities/roma/gate/thumb_draft.jpg`, fotogrammi CPU 480x270 ingranditi: rumorosa, solo per il layout).
**Rischio [Certain, visto nella bozza]:** la meta' sinistra e' prato quasi vuoto con un piccolo nucleo arancione e il Tevere: nel 753 a.C. il modello ha solo i primi insediamenti (~86 ha, MISSING.md). "Due meta' piene di citta'" non e' ottenibile onestamente a sinistra; il contrasto prato -> citta' e' pero' netto (regola 4 di MINIATURE.md). Rimedio senza barare sull'anno: ritaglio piu' stretto sul nucleo (`--lbox 700,250,520`, da provare sul fotogramma vero). Se a 168 px la sinistra non si legge, dirlo al proprietario: [Guessing] l'effetto sul CTR.

## 1. Fotogrammi dal video del pod (da years_roma.json, verificati)
| Scatto | Fotogramma (1-based) | `n` ffmpeg (0-based) | Tempo | Anno | Perche' |
|---|---|---|---|---|---|
| 753 a.C. | 377 | 376 | 15,667 s | -753,0 | inizio sosta Romolo (soste[0] t0 = 15,7 s): camera ferma sul Palatino, anno ancora -753 (il primo fotogramma a -753 e' il 229, 9,5 s, fine rewind: camera ancora in arrivo [Guessing]) |
| 120 d.C. | 4143 | 4142 | 172,58 s | 119,998 | anno piu' vicino a 120 (durante il volo verso il Pantheon 173,0 s, [Guessing] se inquadra bene: se no, ripiegare su un fotogramma della sosta Colosseo 159,6-165,6 s, anno ~80) |
| 2026 | 15840 | 15839 | 659,96 s | 2026,0 | ultimo fotogramma (l'anno e' 2026 dal s 650; la sosta Giubileo 2025 e' 632-642 s) |
Le cornici testo (CTA 647,5-652 s, carta fonti 652-660 s) sono nell'overlay, non nel video del pod: l'ultimo fotogramma del pod e' pulito.

## 2. Estrazione (cmd, nella cartella con `roma_full.mp4`; una riga; ffmpeg legge tutto il video una volta, ~1-2 min)
```
ffmpeg -y -i roma_full.mp4 -filter_complex "[0:v]split=3[a][b][c];[a]select='eq(n,376)'[x];[b]select='eq(n,4142)'[y];[c]select='eq(n,15839)'[z]" -map "[x]" -frames:v 1 -q:v 2 roma_cover_753bc.jpg -map "[y]" -frames:v 1 -q:v 2 roma_cover_120.jpg -map "[z]" -frames:v 1 -q:v 2 roma_cover_now.jpg
```
Provato (ffmpeg 6.1, video di prova a 24 fps/15.840 fotogrammi): estrae i fotogrammi n=376, 4142, 15839 = 15,667 / 172,583 / 659,958 s.

## 3. Composizione (chat/agente, locale; da 1920x1080 il ritaglio e' `x0,y0,larghezza`, larghezza max 1050)
```
python -m kit.thumb_kit cities/roma/copertina/miniatura_753BC_NOW_1280x720.jpg --left roma_cover_753bc.jpg --right roma_cover_now.jpg --title ROME --ly "753 BC" --ry NOW --city roma --lbox 400,0,1050 --rbox 400,0,1050
```
`--city roma` legge `city.cover.text_size 86 / text_rx 960` dalla story. Provato con fotogrammi di prova: esce 1280x720. Provare 2-3 ritagli (`--lbox`/`--rbox`) e guardare a 168 e 120 px nel mockup con i concorrenti (`analisi/ctr/thumbs/feed_mockup.jpg`) prima di consegnare; il 120 d.C. (`roma_cover_120.jpg`) e' una variante/terzo scatto per il contact sheet, non entra nella formula a due meta'.

## 4. Titolo abbinato (R14)
`EVOLUTION OF ROME | 3D City Timelapse (753 BC–NOW) | No AI` (58 caratteri). La miniatura dice `753 BC` = primo anno del titolo.
