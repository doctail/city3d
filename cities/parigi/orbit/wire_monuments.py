"""Collega i modelli v2 (tools/paris_profiles.py) ai landmark di cities/parigi/story.json. Idempotente. Uso: python cities/parigi/orbit/wire_monuments.py"""
import json
P = 'cities/parigi/story.json'; st = json.load(open(P))
W = {  # nome landmark -> (file, params extra, fasi)
 'Notre-Dame': ('notredame', {'c': '#d9cdb2', 'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [
     {'y': 1190, 'y1': 1345, 'groups': ['body', 'buttress']},
     {'y': 1250, 'y1': 1345, 'groups': ['roof'], 'd': 2019.29},
     {'y': 1859, 'y1': 1860, 'groups': ['spire'], 'd': 2019.29},
     {'y': 2023.5, 'y1': 2024.9, 'groups': ['roof2', 'spire2']}]),
 'Eiffel Tower': ('eiffel', {'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1887.07, 'y1': 1889.35}]),
 'Arc de Triomphe': ('arc', {'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1806, 'y1': 1836}]),
 'Sacré-Cœur': ('sacrecoeur', {'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1875, 'y1': 1914}]),
 'Les Invalides': ('invalides', {'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1671, 'y1': 1706}]),
 'Panthéon': ('pantheon', {'facade': 'stone', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1758, 'y1': 1790}]),
 'Tour Montparnasse': ('montparnasse', {'facade': 'glass', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1969, 'y1': 1973}]),
 'Centre Pompidou': ('pompidou', {'facade': 'glass', 'cornice': False, 'crown_z': 999.0, 'steel_z': 999.0}, [{'y': 1971, 'y1': 1977}]),
}
for l in st['landmarks']:
    if l['name'] in W:
        f, pr, ph = W[l['name']]
        l['kind'] = 'profile_stack'; l['params'] = dict(pr, file=f'cities/parigi/models/{f}.json'); l['phases'] = ph; l['footprint'] = 'auto'
        l['conf'] = 'medium'; l['note'] = (l.get('note') or '') + ' | v2: modello parametrico tools/paris_profiles.py (quote da Wikipedia, orientamento dai ring OSM legacy)'
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', [l['name'] for l in st['landmarks'] if l['kind'] == 'profile_stack'])
