"""Sul PC, nella cartella con gli Short del pod (*_short.mp4): aggiunge effetti + musica e salva la copertina (primo fotogramma).
Uso: python short_audio.py "musicaA.mp3" "musicaB.mp3"  ->  short_finali\\"""
import glob, os, subprocess, sys

NAT = 'eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'   # filtro colore del canale (regola: anche sugli Short)
LIFT = {'fenway_park_short.mp4': "eq=gamma='1+0.35*clip((t-4.2)/0.8,0,1)*clip((7.5-t)/0.6,0,1)':eval=frame,"}   # Boston: tramonto di Fenway troppo scuro
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'monument_short', 'fx.m4a')
music = sys.argv[1:3]
for f in music + [FX]:
    if not os.path.isfile(f): sys.exit(f'ERRORE: manca "{f}"')
vids = sorted(glob.glob('*_short.mp4'))
if len(music) != 2 or not vids: sys.exit(f'ERRORE: servono 2 musiche e file *_short.mp4 in {os.getcwd()}')
os.makedirs('short_finali', exist_ok=True)
for i, v in enumerate(vids):
    dst = os.path.join('short_finali', v)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', v, '-stream_loop', '-1', '-ss', str(30 + 9 * i), '-i', music[i % 2], '-i', FX, '-filter_complex',
                    '[1:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.15,afade=t=out:st=7.7:d=0.3[m];'
                    '[m][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                    '-map', '0:v', '-map', '[a]', '-vf', LIFT.get(v, '') + NAT, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '8', '-movflags', '+faststart', dst], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', dst, '-frames:v', '1', '-q:v', '2', dst[:-4] + '_copertina.jpg'], check=True)
    print(f'{i + 1}/{len(vids)} {dst}')
print('PRONTI' if len(vids) == 3 else f'ATTENZIONE: {len(vids)} Short invece di 3')
