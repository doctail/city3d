"""Marsiglia Long 'camera alta rotante' (formula Timelapse Cities, adattata da cities/nyc/orbit/make_orbit.py): genera lo schedule dalla storia live con regia.camera=orbit_high.
Uso (dalla radice del repo): python3 cities/marseille/orbit/make_orbit.py [data_dir] [out_dir]
La storia live (cities/marseille/story.json) NON viene modificata: gli override stanno qui."""
import json, sys
from kit import regia_kit as RK
OVR = {'camera': 'orbit_high', 'duration': 620, 'night_t': 605, 'orbit': {'deg_s': 0.9, 'alt': 1400, 'el': 38, 'zoom_in': 3.0, 'zoom_out': 3.0, 'hold_min': 2.0, 'terrain_z': True,
 'alt_path': [[-600, 450], [-300, 550], [0, 700], [1000, 950], [1700, 1150], [1850, 1500], [1900, 1900], [1950, 2200], [2026, 2300]],
 'c_path': [[-600, -500, 340], [1000, -480, 300], [1700, -280, 200], [1800, -100, 150], [1850, 50, 250], [1900, 250, 380], [1950, 450, 450], [2026, 500, 500]]}}
st = json.load(open('cities/marseille/story.json'))
st['regia'].update(OVR); st['regia'].pop('drone', None); st['regia'].pop('max_duration', None)
if not OVR['orbit']['c_path']: st['regia']['orbit'].pop('c_path')
RK.run(st, data_dir=sys.argv[1] if len(sys.argv) > 1 else 'data_marseille', out_dir=sys.argv[2] if len(sys.argv) > 2 else 'cities/marseille/orbit/out', write=True, quiet=False)
