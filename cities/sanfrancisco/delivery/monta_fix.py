"""Stampa la riga cmd che inserisce le clip rifatte nel video: python monta_fix.py fix_ranges.txt [video] [uscita]"""
import sys
R = [tuple(map(int, l.split())) for l in open(sys.argv[1]) if l.strip()]
src = sys.argv[2] if len(sys.argv) > 2 else 'sanfrancisco_full.mp4'
out = sys.argv[3] if len(sys.argv) > 3 else 'sanfrancisco_full_fix.mp4'
inp = ''.join(' -i fix_%02d.mp4' % (i + 1) for i in range(len(R)))
# ogni clip e' spostata al suo posto e coperta sul video; prima e dopo passa il video originale
f = ['[%d:v]setpts=PTS-STARTPTS+%d/24/TB[c%d]' % (i + 1, a - 1, i + 1) for i, (a, b) in enumerate(R)]
last = '[0:v]'
for i in range(len(R)):
    f.append('%s[c%d]overlay=eof_action=pass[v%d]' % (last, i + 1, i + 1)); last = '[v%d]' % (i + 1)
print('ffmpeg -y -i %s%s -filter_complex "%s" -map "%s" -map 0:a? -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy %s' % (src, inp, ';'.join(f), last, out))
