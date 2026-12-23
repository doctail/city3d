"""Preset regia.preset="story_first" e gate citta' in campo, su dati sintetici. Uso: python kit/tests/test_story_first.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from kit import regia_kit as RK, regia_check as RC, view_gate as VG   # noqa: E402


def story(n=60):
    cards = [{'y': round(1200 + i * 13.9, 1), 'title': f'Event {i}', 'lines': ['One line.'], 'kind': 'people' if i % 2 else 'place'} for i in range(n)]
    return {'city': {'slug': 'syn', 'name': 'Syn', 'lat0': 45.0, 'lon0': 9.0, 'start_year': 1200, 'title': 'Syn: Between Two Rivers'},
            'regia': {'preset': 'story_first', 'open': {'year': 2026, 'rewind_to': 1200}},
            'montaggio': {'cards': cards, 'chapters': [{'y': 1200 + k * 200, 'title': f'C{k}'} for k in range(1, 5)]}}


def main():
    d = tempfile.mkdtemp()
    town = [{'y': 1200 if i < 300 else 1200 + i % 800, 'r': [[x, y], [x + 20, y], [x + 20, y + 20]]}
            for i in range(1500) for x, y in [((i % 40) * 25 - 500, (i // 40) * 25 - 450)]]
    json.dump(town, open(os.path.join(d, 'buildings.json'), 'w'))
    path = os.path.join(d, 'schedule_syn.json')

    def run(S):
        RK.run(S, data_dir=d, out_dir=d, regia_dir=d, quiet=True, write=True)
        return json.load(open(path))

    S = story(); sc = run(S)
    assert all(abs(y - 1200) < 1 for t, y in sc['years'] if t < 1.0), 'niente rewind'
    assert 'night_t' not in sc and sc['camera'] == 'orbit_high' and sc['end_plan']['recap']
    assert sc['cards'][0]['t_in'] <= 5.0, sc['cards'][0]['t_in']
    assert VG.check(sc, d) == [], VG.check(sc, d)
    assert RC.story_first_checks(S, sc) == [], RC.story_first_checks(S, sc)

    a, b = sc['end_plan']['recap']
    rk = [k for k in sc['cam'] if a <= k[0] <= b]
    assert rk and all(k[1] == rk[0][1] and k[2] == rk[0][2] for k in rk), 'recap: camera ferma'
    blind = json.loads(json.dumps(sc))
    for c in blind['cam']:
        if a <= c[0] <= b: c[1][0] += 8000; c[2][0] += 8000
    assert VG.check(blind, d), 'il gate deve guardare anche il recap'

    lost = json.loads(json.dumps(sc))   # camera che guarda 8 km a fianco: il gate deve vederlo, lock deve correggerlo
    for c in lost['cam']:
        if 100 <= c[0] <= 130: c[1][0] += 8000; c[2][0] += 8000
    assert VG.check(lost, d), 'il gate non vede la camera sul vuoto'
    VG.lock(lost, VG.points(d))
    assert VG.check(lost, d) == [], VG.check(lost, d)

    bad = story(8); bad['city']['title'] = 'EVOLUTION OF SYN'; bad['montaggio']['chapters'] = []
    for c in bad['montaggio']['cards']: c.pop('kind')
    e = ' | '.join(RC.story_first_checks(bad, run(bad)))
    assert all(w in e for w in ('titolo', 'capitoli', 'vuoto', 'storie di persone')), e

    plain = story(); plain['regia'] = {'pacing': 'story', 'camera': 'orbit_high', 'duration': 300, 'open': {'year': 2026, 'rewind_to': 1200}}
    assert abs(run(plain)['years'][0][1] - 2026) < 1, 'senza preset: invariato'
    print('OK')


if __name__ == '__main__':
    main()
