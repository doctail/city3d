#!/usr/bin/env python3
"""Valencia Long (camera alta): file di montaggio dalla schedule in long/. story.json NON viene modificata.
Uso (radice repo, serve bpy): uv run --no-project --with bpy python cities/valencia/orbit/make_montaggio.py
Scrive montaggio/{years,eventi,labels,labs,landmarks}_valencia.json, long/story_montaggio.json (override solo per il montaggio),
out/schedule_sfx_valencia.json e montaggio/public/kit_valencia*.json.
Poi:  STORY=cities/valencia/orbit/long/story_montaggio.json bash montaggio/ov_kit.sh valencia
      python3 montaggio/sfx_kit.py valencia --A waking.mp3 --B monument.mp3 --story cities/valencia/orbit/long/story_montaggio.json --schedule cities/valencia/orbit/long/schedule_sfx.json"""
import gzip, json, os, subprocess, sys

ORB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(ORB)))
os.chdir(ROOT)
SCHED = os.path.join(ORB, 'long', 'schedule_long.json'); STORY = os.path.join(ORB, 'long', 'story_montaggio.json')
S = json.load(open(SCHED)); st = json.load(open('cities/valencia/story.json'))

# override di montaggio (story_first): titolo sul primo cartello, Subscribe nel vuoto 73-82 s, marchio del canale
st['montaggio'].update({'subscribe_t': 75.0, 'brand': 'TIMELAPSE CITIES',
                        'label_area': [260, 1660, 230, 900]})
st['montaggio']['sources_card']['items'] = [   # in inglese: i titoli di story.sources sono in parte in italiano
    'Ajuntament de València: city walls, towers, Cathedral and bridges (heritage files)', 'UNESCO: La Lonja de la Seda, the Water Tribunal, the Falles',
    'Universitat Politècnica de València: historic bridges', 'Wikipedia (ES, EN, CA): history of Valencia and its monuments',
    'INE censuses; M. Ardit Lucas, population estimates', 'Buildings: Dirección General del Catastro (CC BY 4.0)',
    'Terrain: Copernicus DEM; sea and port: ESA WorldCover 2021 (CC BY 4.0)', 'Streets, water and walls: © OpenStreetMap contributors (ODbL)',
    '3D models (CC BY 4.0): wipek, see the video description', 'Music: "Waking to Reality", Unicorn Heads; "Monument", TrackTribe']
# effetti sonori: solo le soste rimaste nella schedule, nello stesso ordine
caps = [x[4] for x in S['soste']]
by = {s.get('caption'): s for s in st['regia']['soste']}
st['regia']['soste'] = [by[c] for c in caps]
json.dump(st, open(STORY, 'w'), ensure_ascii=False, indent=1)
# sfx_kit prende l'arrivo del riavvolgimento da soste[0]: copia con l'arrivo in testa
os.makedirs('out', exist_ok=True)
sfx = {**S, 'soste': [[S['title_t'], S['title_t'], 1238, 1238, 'arrival']] + S['soste']}
for p_ in ('out/schedule_sfx_valencia.json', os.path.join(ORB, 'long', 'schedule_sfx.json')):   # la copia in long/ e' in git: serve sul PC
    json.dump(sfx, open(p_, 'w'))

# etichette: monumenti della schedule nuova, finestre = zoom sul monumento
lm = json.load(gzip.open(os.path.join(ORB, 'long', 'landmarks.json.gz')))['labels']
lm = {d['name']: [d['x'], d['y'], d['z'], int(d['from'])] for d in lm}
lm['Mercat Central'][3] = 1915   # la sosta tiene l'anno a 1915: con 1916 l'etichetta non comparirebbe
json.dump(lm, open('montaggio/landmarks_valencia.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'labs': [[a, b, [n]] for a, b, n in S['zoom_t']], 'end': {}}, open('montaggio/labs_valencia.json', 'w'), ensure_ascii=False)
subprocess.run([sys.executable, 'montaggio/labels_cam.py', SCHED, 'montaggio/landmarks_valencia.json', 'montaggio/labels_valencia.json'], check=True)

for k in ('years', 'eventi'):
    p = f'montaggio/{k}_valencia.json'
    if os.path.exists(p): os.remove(p)
subprocess.run([sys.executable, 'montaggio/kit_city.py', 'valencia', '--story', STORY, '--schedule', SCHED], check=True)
