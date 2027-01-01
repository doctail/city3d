# San Francisco — CHIUSA (pubblicata, 01/01/2027, confermato dal proprietario)

- Long 490 s (11.760 fotogrammi) + 12 tratti rifatti (3.834 fotogrammi). 2 Short della citta' dal pod, 4 Short "monumento che si costruisce" fatti in locale.
- Montaggio sul PC del proprietario: scritte (`ov_kit.sh`), musiche Waking to Reality + Monument, colore naturale.
- Testi: `METADATA_LONG.md`, `../shorts/METADATA.md`; copertine: `copertine/`.
- Quale versione delle scritte e' andata online non e' verificato dalla chat.
- Difetti noti: scheda 2003 (mercato) su case a 7:02; scheda Golden Gate 1937 sulla citta' a 4:52; inquadrature di sola acqua a 4:27, 4:42, 5:45.

## Lezioni
1. Prima del GO guardare la LIGHT intera: i 6 fotogrammi scelti per il GO nascondevano Alcatraz piatta, incendio a coni e monumenti a blocchi (12 tratti rifatti sul pod).
2. `par_render.sh`: pezzi con nomi a 4 e 5 cifre oltre il fotogramma 9999 (corretto).
3. Copertine mai sul pod; una per ogni Short.
4. La durata la decide il contenuto (il default di 660 s era inutile).
5. I cartelli capitolo vengono rigenerati da story: correggere il generatore, e verificare la correzione sull'istante del difetto.
6. Bandiera USA: serve `flag: "usa"`, le 3 strisce di default sono sbagliate.
7. Metadata: un blocco di codice per ogni campo, Short compresi (tag in blocco a parte).
8. `sfx_kit.py` va in errore se la schedule non ha soste: qui l'audio e' stato montato con una riga ffmpeg.
