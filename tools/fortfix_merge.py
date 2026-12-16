#!/usr/bin/env python3
"""Reinserisce nel video intero i fotogrammi nuovi (fortfix, 16 dic 2026). Si usa sul PC, dopo aver scaricato e spacchettato fortfix_pod.tar.
  python3 tools/fortfix_merge.py --pod CARTELLA_SPACCHETTATA --video marseille_full.mp4 --out marseille_full_fortfix.mp4 [--nt 14521] [--nf 14880] [--work cartella_lavoro] [--jobs 4]
Fa: (1) ricostruisce (minterpolate) i fotogrammi mancanti DENTRO ogni intervallo, giorno e notte; (2) tramonto/notte con dusk.py (solo la coda);
(3) unisce: fotogrammi vecchi del video fuori dagli intervalli + fotogrammi nuovi dentro; ricodifica x264 crf 18, 24 fps, yuv420p, stesso numero di fotogrammi.
Serve ffmpeg (con minterpolate) e, per la coda, opencv-python-headless + numpy. Senza --video stampa solo il comando e prepara i fotogrammi.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_sparse as RS


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def main():
    pod = arg('--pod'); video = arg('--video'); out = arg('--out', 'marseille_full_fortfix.mp4'); jobs = int(arg('--jobs', '4'))
    work = arg('--work', os.path.join(pod, 'work')); os.makedirs(work, exist_ok=True)
    P = json.load(open(os.path.join(pod, 'piano_fortfix.json'))); nw = P['nw']; n = P['n']; iv = P['intervals']
    NT = int(arg('--nt', '14521')); NF = int(arg('--nf', str(n)))
    day, night, mix = (os.path.join(work, x) for x in ('day', 'night', 'mix'))
    RS.fill(os.path.join(pod, 'ff_plan_day.json'), os.path.join(pod, 'ff_day_r'), day, jobs)
    has_night = os.path.exists(os.path.join(pod, 'ff_plan_night.json'))
    if has_night:
        RS.fill(os.path.join(pod, 'ff_plan_night.json'), os.path.join(pod, 'ff_night_r'), night, jobs)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'dusk.py'), day, night, mix, str(NT), str(NF)], check=True)
    # una cartella per intervallo: a..b, giorno prima di NT, tramonto/notte dopo
    segs = []
    for k, (a, b) in enumerate(iv):
        d = os.path.join(work, f'seg{k}'); os.makedirs(d, exist_ok=True)
        for f in range(a, b + 1):
            nm = f'{f:0{nw}d}.jpg'; src = os.path.join(mix if (has_night and f >= NT) else day, nm)
            if not os.path.exists(src): raise SystemExit(f'MANCA {src}')
            dst = os.path.join(d, nm)
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(os.path.abspath(src), dst)
        segs.append((a, b, d))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', video or 'VIDEO.mp4']; parts = []; labels = []; pos = 1   # pos = primo fotogramma (1-based) del video vecchio non ancora copiato
    for k, (a, b, d) in enumerate(segs):
        cmd += ['-framerate', '24', '-start_number', str(a), '-i', os.path.join(d, f'%0{nw}d.jpg')]
        if a > pos:
            parts.append(f'[0:v]trim=start_frame={pos - 1}:end_frame={a - 1},setpts=PTS-STARTPTS,format=yuv420p[o{k}]'); labels.append(f'[o{k}]')
        parts.append(f'[{k + 1}:v]trim=end_frame={b - a + 1},setpts=PTS-STARTPTS,format=yuv420p[n{k}]'); labels.append(f'[n{k}]'); pos = b + 1
    if pos <= n:
        parts.append(f'[0:v]trim=start_frame={pos - 1}:end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[oz]'); labels.append('[oz]')
    parts.append(''.join(labels) + f'concat=n={len(labels)}:v=1:a=0,fps=24[v]')
    fg = os.path.join(work, 'filter.txt'); open(fg, 'w').write(';\n'.join(parts))
    cmd += ['-filter_complex_script', fg, '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out]
    print(' '.join(cmd))
    if not video:
        print('(senza --video: fotogrammi pronti in', work, ')'); return
    subprocess.run(cmd, check=True)
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    print(f'fotogrammi in uscita {r}, attesi {n}', 'OK' if r == str(n) else 'DIVERSI: NON usare')


if __name__ == '__main__':
    main()
