# Bordeaux — CHIUSA (31/12/2026): online su YouTube (conferma del proprietario)

- Long 660 s, 15.840 fotogrammi (commit 7f99a03) + recap rifatto (780 fotogrammi, cf97e90). 3 Short "monumento che si costruisce".
- QA LIGHT: gate GIALLO (`QA_LIGHT_bordeaux.md`): 1:52 Saint-Seurin citata ma non visibile; 3:52 e 8:07 forte/colonna spariscono e si ricostruiscono; 4:07 e 7:10 disco bianco sul fiume; 9:17 e 10:17 grandi prati vuoti.
- Metadata: `METADATA_LONG.md` (6 lingue), `METADATA_SHORT.md`. Copertine: `copertine/`.
- Il file montato finale non e' stato controllato dalla chat.

## Lezioni (valgono per la prossima citta')
1. "Citta' chiusa" = il proprietario l'ha messa online su YouTube. Non chiedere conferme di pubblicazione.
2. Controllare il recap PRIMA del GO: senza `lm_recap: true` nella schedule i monumenti moderni compaiono dall'anno iniziale (rifatto un pod per questo).
3. Controllare dopo `kit pack` che i file in data_*_src non siano vuoti e provare da un clone pulito (landmarks.json.gz era vuoto).
4. Stima pod su fotogrammi misurati (~1,2 s/f: 5-6 h per 15.840), non a occhio.
5. Audio: farsi mandare i due mp3 e mixare in chat; il proprietario sul PC fa solo il montaggio.
