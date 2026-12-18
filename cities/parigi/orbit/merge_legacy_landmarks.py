"""Parigi: unisce landmarks_legacy.json (ponti, mura, stazioni, 'clear', etichette, fires del Year Built) al landmarks.json del kit (20 monumenti con profili).
Uso (da city3d/): python3 -m kit.landmarks_kit build parigi data_parigi && python3 cities/parigi/orbit/merge_legacy_landmarks.py data_parigi
Le parti legacy dei monumenti che il kit ricostruisce (Pont Neuf, Pont Alexandre III, Gare du Nord) si scartano. Idempotente: riparte sempre dal kit build."""
import json, sys
D = sys.argv[1] if len(sys.argv) > 1 else 'data_parigi'
K = json.load(open(f'{D}/landmarks.json')); L = json.load(open(f'{D}/landmarks_legacy.json'))
if K.get('_kit', {}).get('merged_legacy'): sys.exit('gia unito: rilancia prima kit.landmarks_kit build')
DROP = {'Pont Neuf', 'Pont Alexandre III', 'Gare du ', 'Gare du _roof'}
keep = [p for p in L['parts'] if p.get('name') not in DROP]
K['parts'] = K['parts'] + keep
for k in ('clear', 'labels', 'fires'):
    if isinstance(L.get(k), list): K[k] = list(K.get(k, [])) + L[k]
K['_kit']['merged_legacy'] = len(keep)
json.dump(K, open(f'{D}/landmarks.json', 'w'), separators=(',', ':'))
print('parti', len(K['parts']), 'legacy tenute', len(keep), 'clear', len(K['clear']), 'labels', len(K['labels']), 'fires', len(K.get('fires', [])))
