# Test diorama Notre-Dame (11/12/2026)
Idea: Nodum CH Ledger of Cities/IDEA Diorama Pocket 2026-12-11.
`cd tools/diorama_test && python3 anim.py fr && ffmpeg -framerate 15 -i fr/f%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4` (serve shapely, pillow; dati in data_parigi_src).
Limiti: Notre-Dame e' un blocco di prismi (niente guglia/torri vere), parchi senza anno, nessuna texture illustrata.
