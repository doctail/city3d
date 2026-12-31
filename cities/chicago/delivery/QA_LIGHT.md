# QA LIGHT Chicago (LIGHT del pod + overlay, 640x360, 512 s, senza audio)

**GATE GIALLO: 17/17 fogli guardati (un fotogramma ogni 2,5 s), 0 secondi di fogli non guardati.** Sugli altri fotogrammi solo controllo automatico (nero, fermo immagine, salti).

## Difetti
| Secondi | Difetto | Dove si corregge |
|---|---|---|
| 0:23.8 | molti edifici compaiono in un solo fotogramma (anno 1840) | render |
| 0:39-0:49 | card "First Railroad": nessuna ferrovia visibile | render |
| 1:23-1:33, 2:05-2:09 | Water Tower: l'etichetta indica un blocco non riconoscibile | render |
| 3:20-3:30 | "Elevated Loop": la sopraelevata non si vede | render |
| 6:23-6:28 | card Sears/Willis senza la torre evidente in quadro | regia |
| 7:22-7:33 | Trump Tower non distinguibile dagli altri parallelepipedi | render |

Corretto il 31/12: scritta popolazione e grafico ora su riquadro scuro (overlay rifatto, leggibili in tutti i 204 campioni). Il proprietario pubblica il Long senza re-render.

## Controlli superati
- Nessun edificio o strada sull'acqua visibile; nel lago solo riempimenti e moli piatti.
- Willis, 875 North Michigan, Marina City intere.
- Nessun fotogramma nero; fermo solo 8:20-8:31 (CTA e fonti, voluto).
- Colori naturali. Nessun testo tagliato o sovrapposto ad altro testo.
- Nessun intervallo > 10 s senza card o sosta (massimo 8,0 s, 4:53-5:01). 8:00-8:20 camera fissa: riepilogo voluto.

## Nota per il montaggio
Comando di montaggio: `MONTAGGIO.md`. Il composito QA non applica correzioni colore.

## File
`/home/user/athens-properties/consegne/chicago/chicago_light_ov_parte{1..4}.mp4` (128 s ciascuna: 0:00, 2:08, 4:16, 6:24).

## Verdetti per foglio
- 0:00-0:27 `out/qa_light_chicago/sheet_00.jpg` => OK (0:23.8 comparsa di molti edifici in un fotogramma: nei fogli non visibile)
- 0:30-0:57 `out/qa_light_chicago/sheet_01.jpg` => ferrovia 1848 non visibile 0:39-0:49
- 1:00-1:27 `out/qa_light_chicago/sheet_02.jpg` => Water Tower 1:23-1:33 non riconoscibile
- 1:30-1:57 `out/qa_light_chicago/sheet_03.jpg` => OK
- 2:00-2:28 `out/qa_light_chicago/sheet_04.jpg` => card Water Tower 2:05-2:09 senza Water Tower riconoscibile
- 2:30-2:58 `out/qa_light_chicago/sheet_05.jpg` => OK
- 3:00-3:28 `out/qa_light_chicago/sheet_06.jpg` => Elevated Loop 3:20-3:30 non visibile
- 3:30-3:58 `out/qa_light_chicago/sheet_07.jpg` => OK
- 4:00-4:28 `out/qa_light_chicago/sheet_08.jpg` => OK
- 4:31-4:58 `out/qa_light_chicago/sheet_09.jpg` => OK
- 5:01-5:28 `out/qa_light_chicago/sheet_10.jpg` => OK
- 5:31-5:58 `out/qa_light_chicago/sheet_11.jpg` => OK
- 6:01-6:29 `out/qa_light_chicago/sheet_12.jpg` => Willis: card 6:23-6:28 senza torre evidente in quadro
- 6:31-6:59 `out/qa_light_chicago/sheet_13.jpg` => OK
- 7:01-7:29 `out/qa_light_chicago/sheet_14.jpg` => Trump Tower 7:22-7:33 non distinguibile
- 7:31-7:59 `out/qa_light_chicago/sheet_15.jpg` => OK
- 8:01-8:29 `out/qa_light_chicago/sheet_16.jpg` => OK
