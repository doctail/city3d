# Copenaghen: copertina finale (dal render vero a piena risoluzione)

La bozza `copertina/copenhagen_thumb_1167_now_DRAFT.jpg` e' fatta dai fotogrammi LIGHT (118 s e 617 s). Quella finale usa gli stessi istanti dal `copenhagen_full.mp4`.

Da `cmd`/shell nella cartella con `copenhagen_full.mp4` e con il repo `city3d` (stessa cartella o percorso adattato):

```
ffmpeg -y -ss 118 -i copenhagen_full.mp4 -frames:v 1 -q:v 2 left.jpg
```
```
ffmpeg -y -ss 617 -i copenhagen_full.mp4 -frames:v 1 -q:v 2 right.jpg
```
Larghezza dei fotogrammi = W (1920 se il pod e' a 1080p, 3840 se 4K). Poi:
```
python -m kit.thumb_kit copenhagen_thumb.jpg --left left.jpg --right right.jpg --title COPENHAGEN --ly 1167 --ry NOW --lbox 0,0,W --rbox 0,0,W
```
(sostituisci W con la larghezza vera; senza --city usa le dimensioni testo di default, come nella bozza.)
Output 1280x720 JPG, sotto i 2 MB.

## Copertina dello Short (1080x1920)
Bozza: `copertina/copenhagen_short_cover_DRAFT.jpg` (alto 1167, basso NOW). Finale dagli stessi `left.jpg` e `right.jpg` a piena risoluzione:
```
python cities/copenhagen/short_cover.py copenhagen_short_cover.jpg left.jpg right.jpg
```
