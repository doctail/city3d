"""Sul PC, dalla cartella Downloads: aggiunge effetti e musica ai 17 Short. Legge shorts17.tar, scrive shorts17_finali\\."""
import glob, os, subprocess, sys, tarfile

A, B, FX = 'Waking to Reality - Unicorn Heads.mp3', 'Monument - TrackTribe.mp3', 'fx17.m4a'
for f in ('shorts17.tar', A, B, FX):
    if not os.path.isfile(f): sys.exit(f'ERRORE: manca "{f}" in {os.getcwd()}')
with tarfile.open('shorts17.tar') as t:
    t.extractall('shorts17', filter='data') if hasattr(tarfile, 'data_filter') else t.extractall('shorts17')
vids = sorted(glob.glob(os.path.join('shorts17', '**', '*_short.mp4'), recursive=True))
os.makedirs('shorts17_finali', exist_ok=True)
for i, v in enumerate(vids):
    city = os.path.basename(os.path.dirname(v))
    dst = os.path.join('shorts17_finali', f'{city}_{os.path.basename(v)}')
    music, start = (A, B)[i % 2], 30 + 9 * (i // 2)          # brano e punto diversi per ogni Short
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', v, '-stream_loop', '-1', '-ss', str(start), '-i', music, '-i', FX, '-filter_complex',
                    '[1:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.15,afade=t=out:st=7.7:d=0.3[m];'
                    '[m][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '8', '-movflags', '+faststart', dst], check=True)
    print(f'{i + 1}/{len(vids)} {dst}')
print('PRONTI' if len(vids) == 17 else f'ATTENZIONE: {len(vids)} video invece di 17')
