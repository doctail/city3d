# QA LIGHT genova: un verdetto per foglio (OK oppure difetto con minutaggio)

Video: render del pod (genova_light.mp4) + overlay rifatto dalla stessa schedule (identico pixel per pixel ai 264 cartelli della LIGHT locale). Fogli in out/qa_light_genova. Composito: /tmp/claude-0/s/247877088971/scratchpad/pod_gate/light_genova_pod_overlay.mp4 (un fotogramma ogni 2,5 s).
Controllo su tutti i 15840 fotogrammi senza overlay: 0 neri/corrotti, errori di decodifica 0; fermi solo 627,8-633 / 633,8-637,5 / 648,5-658,9 s (recap e fonti); movimenti rapidissimi 2:07, 2:22 e 5:22 (2:07 e 2:22 passano ~0,2 s su solo mare). Rispetto alla LIGHT locale: stesse inquadrature; spariti gli edifici di riva tolti con la correzione acqua.

- 0:00-0:27 `out/qa_light_genova/sheet_00.jpg` => OK - 0:00-0:27 500-10 BC: villaggio intero sulla collina tra golfo e monti, titolo e cartelli leggibili, incendio 205 BC visibile; 0:00 senza HUD (dissolvenza), cielo solo una striscia
- 0:30-0:57 `out/qa_light_genova/sheet_01.jpg` => OK - 0:30-0:57 AD 18-693: città cresce, tutta a terra, qualche nave; titolo capitolo leggibile; a 0:55-0:57 il bordo basso tocca l'anno
- 1:00-1:27 `out/qa_light_genova/sheet_02.jpg` => DIFETTO lieve 1:00-1:07: orlo basso della città sotto anno e cartello; 1:10-1:27 incendio 935 e vista larga bene
- 1:30-1:57 `out/qa_light_genova/sheet_03.jpg` => OK - 1:30-1:57 1016-1118: golfo con navi, SUBSCRIBE 1:42-1:47, stacco su cattedrale 1:55-1:57 nitido
- 2:00-2:27 `out/qa_light_genova/sheet_04.jpg` => OK - 2:00-2:27 cattedrale, Lanterna 1128 con città sullo sfondo, mura 1155; lembo scuro sotto il promontorio della Lanterna (come in locale)
- 2:30-2:57 `out/qa_light_genova/sheet_05.jpg` => OK - 2:30-2:57 1155-1180: Porta Soprana e mura leggibili, cattedrale, Commenda sulla riva a terra
- 3:00-3:27 `out/qa_light_genova/sheet_06.jpg` => OK - 3:00-3:27 1180-1251: Commenda, cattedrale da vicino, ritorno al golfo con monti; nessun edificio in mare
- 3:30-3:57 `out/qa_light_genova/sheet_07.jpg` => OK - 3:30-3:57 1261-1298: viste larghe, palazzo del Comune in primo piano, navi nel golfo
- 4:00-4:27 `out/qa_light_genova/sheet_08.jpg` => OK - 4:00-4:27 1323-1407: capitolo III, costa e città pulite, Palazzo San Giorgio a 4:27 sulla riva
- 4:30-4:57 `out/qa_light_genova/sheet_09.jpg` => OK - 4:30-4:57 1407-1506: Palazzo San Giorgio, poi golfo con navi e Lanterna; tetti lontani più scuri
- 5:00-5:27 `out/qa_light_genova/sheet_10.jpg` => DIFETTO 5:10-5:20 Lanterna 1543 vista larga: due terzi mare, faro piccolo (5:10 quasi fuori quadro a sinistra); da 5:22 faro grande con città e navi
- 5:30-5:57 `out/qa_light_genova/sheet_11.jpg` => OK - 5:30-5:57 Lanterna, Strada Nuova, golfo con monti, Carignano intera con mura
- 6:00-6:27 `out/qa_light_genova/sheet_12.jpg` => DIFETTO 6:22 (1645) campo quasi solo colline, città al margine e nessun cartello; 6:02 capitolo IV, 6:05-6:20 Sperone e mura bene, 6:25 ritorno alla città
- 6:30-6:57 `out/qa_light_genova/sheet_13.jpg` => DIFETTO 6:52-6:57 Forte Diamante intero ma base a blocco sporgente dal monte e città piccola al margine; da 6:30 torre bianca moderna (83 m, dato 1644) in città, anacronistica; 6:30-6:50 bene il resto
- 7:00-7:27 `out/qa_light_genova/sheet_14.jpg` => DIFETTO 7:00-7:02 Forte Diamante, città quasi fuori campo; 7:05-7:27 1776-1815: città, mura sui crinali e forti a posto
- 7:30-7:57 `out/qa_light_genova/sheet_15.jpg` => DIFETTO 7:32-7:42 grattacielo bianco in primo piano nel 1828 (anacronismo, edificio di 83 m datato 1644; c'è anche nella LIGHT locale); Carlo Felice 7:45-7:55 bene
- 8:00-8:27 `out/qa_light_genova/sheet_16.jpg` => OK - 8:00-8:27 1840-1860: città e golfo, navi, stazione e Commenda 8:15-8:25, luce chiara
- 8:30-8:57 `out/qa_light_genova/sheet_17.jpg` => OK - 8:30-8:57 1860-1920: monti, mura, moli in costruzione e navi; fascia lontana a righe sopra i monti; moli ancora sabbia vuota
- 9:00-9:27 `out/qa_light_genova/sheet_18.jpg` => OK - 9:00-9:27 porto 1922-1927, cattedrale 1939-1942, 1945 largo; nessun edificio in acqua
- 9:30-9:57 `out/qa_light_genova/sheet_19.jpg` => OK - 9:30-9:57 1956-1992: porto, aeroporto, navi, capitolo Today, Porto Antico; fascia lontana a righe in alto (9:30-9:40)
- 10:00-10:27 `out/qa_light_genova/sheet_20.jpg` => OK - 10:00-10:27 Porto Antico: blocco blu nel bacino = Acquario (monumento, sembra un parallelepipedo); 2007-2026 porto e città bene
- 10:30-10:57 `out/qa_light_genova/sheet_21.jpg` => DIFETTO lieve 10:30-10:45 il banner del recap copre in parte la scritta POPULATION (numero leggibile); recap senza orizzonte; 10:47-10:57 domanda e fonti bene
