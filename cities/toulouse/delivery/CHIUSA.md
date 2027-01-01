# Toulouse: CHIUSA e pubblicata (01/01/2027, confermato dal proprietario)

- Long 540 s, 12.960 fotogrammi, tutti sul pod (PIN e82d757). 2 Short da 8 s (Capitole, Saint-Sernin).
- Overlay con bandiere corrette (commit fea4534). Gate LIGHT con overlay visto 0-540 s ogni 2,5 s.
- Difetti lasciati: etichetta Saint-Sernin coperta dal banner del recap (8:47-8:51); inquadrature deboli 0:27-0:30, 0:50-1:07, 1:45-1:47, 2:52-3:00, 7:12-7:18.
- Metadata: `cities/toulouse/METADATA.md`. Copertine: `delivery/copertine/`.

## Lezioni (valgono per la prossima citta')
1. Metadata: consegnare un file `.md` con un blocco di codice per ogni campo da incollare (titolo, descrizione con capitoli, tag, commento). Mai `.txt`, mai incollati solo in chat.
2. Bandiere del cartellino: il default sono strisce orizzontali (Francia sembrava Olanda/Ucraina). Impostare `city.polities[].flag` ('v3' o 'none') e guardarle a piena risoluzione.
3. Titolo del capitolo I: non sovrapporlo al titolo d'apertura.
4. Controllare l'overlay sulla LIGHT prima di mandarlo.
5. Gli Short si preparano prima del GO (monumento nel contesto della citta'): un solo giro di pod.
6. Regia: camera ferma o citta' di lato nei punti sopra; correggere nella prossima citta'.

## Nota per il futuro
- Gli Short di Tolosa sono fatti con `tools/monument_short/short_toulouse.py` (monumento + impronte vicine). La regola attuale (README di monument_short, 30/12) li vuole dentro la scena del Long: per la prossima citta' vale il README, non questo file.
