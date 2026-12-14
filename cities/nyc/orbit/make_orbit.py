"""NYC Long 'camera alta rotante' (prova 11/12/2026): genera schedule_nyc_orbit.json dalla storia live con regia.camera=orbit_high.
Uso (dalla radice del repo, dopo `kit build`): python3 cities/nyc/orbit/make_orbit.py [data_dir] [out_dir]
La storia live (cities/nyc/story.json) NON viene modificata: gli override stanno qui."""
import json, sys
from kit import regia_kit as RK
OVR = {'camera': 'orbit_high', 'duration': 700, 'night_t': 590, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'c_path': [[1640, -2500, -6100], [1800, -2400, -5700], [1880, -2000, -5000], [1930, -1300, -3300], [2026, -1300, -3300]]}}
st = json.load(open('cities/nyc/story.json'))
st['regia'].update(OVR); st['regia'].pop('drone', None); st['regia'].pop('max_duration', None)
RK.run(st, data_dir=sys.argv[1] if len(sys.argv) > 1 else 'data_nyc', out_dir=sys.argv[2] if len(sys.argv) > 2 else 'cities/nyc/orbit/out', write=True, quiet=True)
