# Chicago — CHIUSA (01/01/2027): pubblicata (conferma del proprietario)

- Long 512 s, 12.288 fotogrammi (render dal commit ec01cf8) + 3 Short "monumento che si costruisce" (Willis, 875 North Michigan, Marina City), nello stesso comando pod (`go_chicago.sh`).
- QA LIGHT: gate GIALLO (`QA_LIGHT.md`): ferrovia 1848, sopraelevata, Water Tower e Trump non riconoscibili; il proprietario ha pubblicato senza re-render.
- Metadata: `METADATA_LONG.md`, `SHORT_METADATA.md`. Montaggio: `MONTAGGIO.md`. Copertine: `copertine/` (Willis ingrandita solo in copertina).
- Il file montato finale non e' stato controllato dalla chat.

## Lezioni (valgono per la prossima citta')
1. Prima del GO, cartello per cartello: il soggetto nominato si deve VEDERE nel fotogramma (ferrovie, ponti, sopraelevate, singole torri). I controlli acqua/camera/tempo morto non lo misurano.
2. Dati pod: `kit.landmarks_kit` va lanciato prima e dopo `kit.hist_kit`; con il solo `hist_<citta>.py` i monumenti mancano. Provare da un clone pulito e confrontare con i dati locali.
3. Copertine: mai i fotogrammi grezzi di `run.sh cover`; comporre subito con la formula (monumento grande, anni, bandiera, nome), prima di dire cosa scaricare.
4. La chat orchestra: lavori lunghi (QA, copertine, consegna) agli agenti.
