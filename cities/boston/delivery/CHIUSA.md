# Boston — CHIUSA (01/01/2027): online su YouTube (conferma del proprietario)

- Long 515 s, 12.360 fotogrammi + 3 Short nella scena vera (Old North, Custom House, Fenway). GO: `GO_POD.md`. QA: `QA_LIGHT_boston.md` (gate giallo).
- Consegna: `METADATA_LONG.md` (6 lingue), `METADATA_SHORTS.md`, `copertine/`. Audio e overlay si rifanno con `montaggio/sfx_kit.py` e `ov_kit.sh`.
- Montaggio (cmd, in Downloads):

```
ffmpeg -y -i boston_full.mp4 -c:v libvpx-vp9 -i boston_overlay.webm -i boston_audio.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -movflags +faststart boston_finale.mp4
```

## Lezioni (controlli obbligatori per le prossime citta')
1. Soste: `lm_year` faceva sparire e ricostruire i monumenti. Guardare le soste PRIMA del GO (rifatto sul pod).
2. Modelli dei monumenti: confrontarli da vicino con una foto prima del GO (Old State House con guglia, Faneuil con piu' cupole, Trinity sola nel prato).
3. Bandiera USA: `flag: 'usa'` in `city.polities`, altrimenti compare quella olandese.
4. Il filtro colore vale anche sugli Short (`short_audio.py` ora lo applica).
5. `data_*_src` completo (landmarks.json.gz mancava).
6. Mai `git commit -a` dopo un merge senza controllare i marcatori di conflitto.
