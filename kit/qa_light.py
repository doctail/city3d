"""Gate QA della versione LIGHT: nessun 'ok' senza aver guardato OGNI foglio.
Uso:
  python kit/qa_light.py make <citta> parte1.mp4 [parte2.mp4 ...]   # fogli ogni 2.5 s + QA_LIGHT_<citta>.md
  python kit/qa_light.py check <citta>                              # esce con errore se un foglio non ha verdetto
Ogni foglio = 12 fotogrammi (4x3) con minuto:secondo scritto sopra. Dopo averlo GUARDATO scrivi nel .md,
sulla riga del foglio, OK oppure il difetto (es. 'mura rotte 0:33'). Riga vuota = non guardato = gate rosso.
Il rapporto di consegna deve citare l'esito di 'check' e dire quanti secondi NON sono stati guardati."""
import os, subprocess, sys, glob, json
from PIL import Image, ImageDraw
STEP, COLS, ROWS, W = 2.5, 4, 3, 480

def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))

def make(city, parts):
    d = f'out/qa_light_{city}'; os.makedirs(d, exist_ok=True)
    frames = []; off = 0.0
    for p in parts:
        n = int(dur(p) // STEP)
        for i in range(n):
            t = i * STEP; f = f'{d}/f_{len(frames):05d}.jpg'
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',p,'-frames:v','1','-vf',f'scale={W}:-2',f],check=True)
            frames.append((off + t, f))
        off += dur(p)
    per = COLS * ROWS; sheets = []
    for s in range(0, len(frames), per):
        chunk = frames[s:s+per]; ims = [Image.open(f) for _, f in chunk]
        h = ims[0].height; sh = Image.new('RGB', (COLS*W, ROWS*h))
        for k, ((t, _), im) in enumerate(zip(chunk, ims)):
            x, y = (k % COLS)*W, (k // COLS)*h; sh.paste(im, (x, y))
            ImageDraw.Draw(sh).text((x+6, y+4), f'{int(t//60)}:{int(t%60):02d}', fill=(255,255,0))
        name = f'{d}/sheet_{s//per:02d}.jpg'; sh.save(name, quality=85)
        sheets.append((chunk[0][0], chunk[-1][0], name))
    with open(f'QA_LIGHT_{city}.md', 'w') as m:
        m.write(f'# QA LIGHT {city}: un verdetto per foglio (OK oppure difetto con minutaggio)\n\n')
        for a, b, n in sheets:
            m.write(f'- {int(a//60)}:{int(a%60):02d}-{int(b//60)}:{int(b%60):02d} `{n}` => \n')
    print(len(sheets), 'fogli in', d, '; compila QA_LIGHT_%s.md' % city)

def check(city):
    todo = [l for l in open(f'QA_LIGHT_{city}.md') if l.startswith('- ') and l.rstrip().endswith('=>')]
    if todo:
        print(f'GATE ROSSO: {len(todo)} fogli non guardati'); sys.exit(1)
    bad = [l for l in open(f'QA_LIGHT_{city}.md') if l.startswith('- ') and '=> OK' not in l]
    print('GATE VERDE' if not bad else f'GATE GIALLO: {len(bad)} fogli con difetti, vanno riportati'); sys.exit(0)

if __name__ == '__main__':
    if sys.argv[1] == 'make': make(sys.argv[2], sys.argv[3:])
    else: check(sys.argv[2])
