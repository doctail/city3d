"""Test di kit/monument_water.py su dati sintetici: nessun bpy, nessun DATA reale.
Uso:  python -m pytest kit/tests/test_monument_water.py -q     oppure   python -m unittest kit.tests.test_monument_water -v"""
import json, os, tempfile, unittest

from kit import monument_water as mw


def sq(x0, y0, x1, y1): return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def prism(name, ring, y=1500.0, d=None):
    p = {'name': name, 't': 'prism', 'r': ring, 'y': y, 'z0': 0.0, 'z1': 10.0, 'c': '#ddd0b2', 'a': 0.05}
    if d is not None: p['d'] = d
    return p


class TestMonumentWater(unittest.TestCase):
    def _data(self, tmp, parts, phases=(), reclaim=()):
        # terra: quadrato 0..1000 (x) x 0..1000 (y); il mare e' x > 1000
        json.dump([{'ext': sq(0, 0, 1000, 1000), 'holes': []}], open(os.path.join(tmp, 'land.json'), 'w'))
        json.dump({'parts': parts}, open(os.path.join(tmp, 'landmarks.json'), 'w'))
        json.dump(list(phases), open(os.path.join(tmp, 'landphases.json'), 'w'))
        json.dump(list(reclaim), open(os.path.join(tmp, 'reclaim.json'), 'w'))

    def _story(self, *names, **kw):
        return {'city': {'slug': 'zz_synth', 'end_year': 2026}, 'landmarks': [dict({'name': n, 'kind': 'castle'}, **kw) for n in names]}

    def _run(self, tmp, story, **kw):
        rows, info = mw.measure(story, tmp, city_json={'land_close': 1}, **kw)
        return rows, mw.summarize(rows)

    def test_on_land_passes(self):
        with tempfile.TemporaryDirectory() as t:
            self._data(t, [prism('Keep', sq(400, 400, 440, 440))])
            rows, (st, _) = self._run(t, self._story('Keep'))
            self.assertEqual(st, mw.PASS); self.assertTrue(rows and all(r['water_m2'] == 0 for r in rows))

    def test_half_in_sea_fails_with_numbers(self):
        with tempfile.TemporaryDirectory() as t:
            self._data(t, [prism('Fort', sq(980, 400, 1020, 440))])   # 40x40: meta' a mare
            rows, (st, det) = self._run(t, self._story('Fort'))
            self.assertEqual(st, mw.FAIL)
            r = rows[0]; self.assertEqual(r['landmark'], 'Fort')
            self.assertAlmostEqual(r['fp_m2'], 44 * 44, delta=15)                  # +2 m di margine per lato
            self.assertAlmostEqual(r['water_m2'], 22 * 44, delta=15)              # x > 1000: 22 m x 44 m
            self.assertAlmostEqual(r['pct'], 50.0, delta=0.5); self.assertIn('Fort', det)

    def test_rock_base_landphase_fixes_it(self):
        with tempfile.TemporaryDirectory() as t:
            ph = [{'r': sq(1000, 390, 1030, 450), 'from': 1499.0, 'to': 2030, 'c': 'rock', 'name': 'Fort rock base'}]
            self._data(t, [prism('Fort', sq(980, 400, 1020, 440))], phases=ph)
            rows, (st, _) = self._run(t, self._story('Fort'))
            self.assertEqual(st, mw.PASS, rows)

    def test_phase_window_respected(self):
        with tempfile.TemporaryDirectory() as t:       # la base esiste solo da 1600: prima di allora il forte e' sull'acqua
            ph = [{'r': sq(1000, 390, 1030, 450), 'from': 1600.0, 'to': 2030, 'c': 'rock'}]
            self._data(t, [prism('Fort', sq(980, 400, 1020, 440))], phases=ph)
            rows, _ = self._run(t, self._story('Fort'), years=[1550, 1650])
            by = {r['year']: r for r in rows}
            self.assertGreater(by[1550.0]['water_m2'], 150); self.assertEqual(by[1650.0]['water_m2'], 0)

    def test_thresholds(self):
        with tempfile.TemporaryDirectory() as t:
            # impronta 20x20 (+2 m = 24x24, 576 m2): A sborda di 0,5 m oltre la riva (~12 m2, 2% -> WARN); B di 0,05 m (~0,2% -> PASS)
            self._data(t, [prism('A', sq(978.5, 400, 998.5, 420)), prism('B', sq(978.05, 400, 998.05, 420))])
            rows, _ = self._run(t, self._story('A', 'B'))
            st = {r['landmark']: (r['status'], r['pct'], r['water_m2']) for r in rows}
            self.assertEqual(st['A'][0], mw.WARN, st); self.assertEqual(st['B'][0], mw.PASS, st)

    def test_big_area_fails_even_under_5_percent(self):
        with tempfile.TemporaryDirectory() as t:
            self._data(t, [prism('Big', sq(500, 100, 1030, 900))])   # 530x800: 30 m x 800 m = 24 000 m2 = 5,6% -> oltre i 150 m2 comunque
            rows, (st, _) = self._run(t, self._story('Big'))
            self.assertEqual(st, mw.FAIL)

    def test_excluded_kinds_and_water_ok(self):
        with tempfile.TemporaryDirectory() as t:
            self._data(t, [prism('Pier', sq(990, 400, 1100, 420)), prism('Bridge', sq(990, 500, 1100, 520))])
            story = self._story('Pier', water_ok=True); story['landmarks'].append({'name': 'Bridge', 'kind': 'bridge_arches'})
            rows, info = mw.measure(story, t, city_json={'land_close': 1})
            self.assertEqual(rows, [])

    def test_demolished_part_stops_counting(self):
        with tempfile.TemporaryDirectory() as t:
            self._data(t, [prism('Old', sq(980, 400, 1020, 440), y=1500, d=1700)])
            rows, _ = self._run(t, self._story('Old'), years=[1600, 1800])
            self.assertEqual([r['year'] for r in rows], [1500.0, 1600.0])         # 1800: non esiste piu', nessuna riga

    def test_table_collapses_identical_rows(self):
        rows = [{'landmark': 'F', 'year': y, 'fp_m2': 100, 'water_m2': 50, 'pct': 50.0, 'status': 'FAIL'} for y in (1, 2, 3)]
        t = '\n'.join(mw.table_md(rows)); self.assertIn('1-3 (3 samples)', t)


if __name__ == '__main__':
    unittest.main()
