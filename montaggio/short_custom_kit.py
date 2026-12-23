#!/usr/bin/env python3
"""Short su intervallo personalizzato: copia public/kit_<slug>.json cambiando solo short{n,a,b} e il testo di intestazione.
Uso: python short_custom_kit.py <slug> <tag> <a> <b> "<TESTO TAG>" <durata_s> [NOME]  (es. rotterdam s1 449.5 469.5 "ERASMUS BRIDGE" 20) -> public/kit_<slug>_<tag>.json, poi: bash ov_kit.sh <slug>_<tag> short
n = durata_s*24; l'anno mostrato segue l'intervallo lineare a->b su (durata-1.5) s, come nel montaggio ffmpeg (SP = (durata-1.5)/(b-a))."""
import json, os, sys
slug, tag, a, b, head = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
dur = float(sys.argv[6]); name = sys.argv[7] if len(sys.argv) > 7 else None
H = os.path.dirname(os.path.abspath(__file__)); k = json.load(open(f'{H}/public/kit_{slug}.json'))
k['short'] = {'n': round(dur * 24), 'a': a, 'b': b}; k['text']['short_tag'] = head
if name: k['text']['short_name'] = name
E = k['city']['ERAS']
if slug == 'rotterdam' and not any(e[0] == 1813 for e in E):  # kit_rotterdam: 'French era' 1795-1872 sbagliata dopo il 1813
    E[:] = [[e[0], 'Batavian and French era', e[2]] if e[0] == 1795 else e for e in E]; E.insert(E.index(next(e for e in E if e[0] == 1795)) + 1, [1813, 'Kingdom of the Netherlands', '#8fa7bd'])
k['files'] = dict(k['files']); json.dump(k, open(f'{H}/public/kit_{slug}_{tag}.json', 'w'), ensure_ascii=False, indent=1)
print('ok', f'public/kit_{slug}_{tag}.json', 'SP =', round((dur - 1.5) / (b - a), 5))
