"""Effetti dello Short monumento (8 s, uguali per tutti: la regia e' la stessa). Scrive tools/monument_short/fx.m4a."""
import os, sys, subprocess, tempfile, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'montaggio'))
import sfx_kit as S

out = np.zeros(8 * S.SR)


def put(t, x, g):
    i = int(t * S.SR); x = S.norm(x)[:len(out) - i]; out[i:i + len(x)] += g * x


put(0.30, S.whoosh(1.2, up=True), .45)                                  # si riavvolge: dalla notte al cantiere vuoto
for k, t in enumerate((1.35, 2.25, 3.15, 4.05)):                        # costruzione 1,35-5,0 s
    put(t, S.hammer(3, .28), .30 + .04 * k)
put(4.98, S.boom(2.6), .80)                                             # finito
put(5.00, S.bell(2.9), .40)
put(6.35, S.whoosh(1.0, up=True), .18)                                  # si accendono le luci
out[-int(.25 * S.SR):] *= np.linspace(1, 0, int(.25 * S.SR))
wav = os.path.join(tempfile.mkdtemp(), 'fx.wav')
with wave.open(wav, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes((np.clip(S.norm(out, .9), -1, 1) * 32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '160k', os.path.join(HERE, 'fx.m4a')], check=True)
