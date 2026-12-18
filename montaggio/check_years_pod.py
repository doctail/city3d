#!/usr/bin/env python3
"""Confronta years.json del pod con montaggio/years_<slug>.json (quello dell'overlay). Uso: python montaggio/check_years_pod.py <slug> <years_pod.json>
OK = stessi fotogrammi e differenza massima < 0,05 anni. Altrimenti stampa cosa fare (le schede e il contatore dell'overlay seguono years_<slug>.json)."""
import json, os, sys
slug, pod = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, f'years_{slug}.json'))); B = json.load(open(pod))
print(f'overlay: {len(A)} fotogrammi, pod: {len(B)} fotogrammi')
common = sorted(set(A) & set(B), key=int)
d = max((abs(A[k] - B[k]) for k in common), default=0)
worst = max(common, key=lambda k: abs(A[k] - B[k])) if common else None
print(f'differenza massima {d:.4f} anni (fotogramma {worst}); mancanti nel pod: {len(set(A) - set(B))}, in piu\' nel pod: {len(set(B) - set(A))}')
if d < 0.05 and len(A) == len(B): print('OK: overlay e video hanno gli stessi anni.')
else:
    print('DIVERSI: copia years.json del pod su montaggio/years_%s.json, rilancia kit_city.py e rifai l\'overlay (ov_kit.sh riprende i pezzi: cancella out/%s_overlay_pezzi).' % (slug, slug)); sys.exit(1)
