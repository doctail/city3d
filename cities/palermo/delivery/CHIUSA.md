# Palermo — CHIUSA (28/12/2026, ordine del proprietario)

- Long pubblicato. 660 s, 15.840 fotogrammi, piu' 720 rifatti (palazzo ricostruito 5 volte), montaggio con colore naturale.
- QA LIGHT: fogli guardati sulla LIGHT senza overlay; `qa_light` sulla LIGHT finale con overlay NON eseguito.
- Difetti rimasti: strade bianche sul porto antico (3:25, 4:15, 4:47, 5:00), inquadrature quasi vuote (4:22-4:32, 5:37-5:42), fiumi e costa a zig-zag.
- Short (2): Teatro Massimo e San Cataldo, montati dal proprietario; versioni finali NON controllate dalla chat.
- Metadata: `METADATA_LONG.md`, `METADATA_SHORT.md`. Copertine: `copertine/`. vidIQ: 0 crediti.

## Lezioni (valgono per la prossima citta')
1. Prima del GO controllare in `schedule.lm_year` che nessun monumento si ricostruisca piu' volte.
2. Montaggio per il proprietario: una sola riga ffmpeg nella cartella Download, niente cartelle nuove, niente Python; provare il comando prima di darlo.
3. Lavori lunghi solo in background tracciato (l'overlay con nohup si era fermato senza avviso).
4. Bandiere: controllare colori e verso di ogni potere in `story.json`.
5. Niente acqua antica sotto strade moderne: controllare il porto antico nella LIGHT prima del GO.
