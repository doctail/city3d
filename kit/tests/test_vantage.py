"""Test sintetico della regia vantage (kit/vantage_kit.py): citta' a dischi concentrici che cresce, camera con un solo percorso monotono, hover con l'evento in quadro.
Uso: python kit/tests/test_vantage.py   (o pytest)"""
import json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from kit import vantage_kit as V, drone_kit as DK, vantage_check as VC   # noqa: E402


def make_data(d):
    rng = np.random.default_rng(1); B = []
    for k in range(6000):          # citta' a dischi: raggio che cresce con l'anno (1000 -> 2000), densita' alta
        y = 1000 + 1000 * (k / 6000.0); r = 60 + 2400 * (k / 6000.0) ** 0.7 + rng.random() * 40; a = rng.random() * 6.283
        x0, y0 = r * np.cos(a), r * np.sin(a)
        B.append({'r': [[x0, y0], [x0 + 12, y0], [x0 + 12, y0 + 12], [x0, y0 + 12]], 'h': 8.0, 'y': float(y)})
    for k in range(2500):          # nucleo fitto
        x0, y0 = rng.normal(0, 90), rng.normal(0, 90); B.append({'r': [[x0, y0], [x0 + 12, y0], [x0 + 12, y0 + 12], [x0, y0 + 12]], 'h': 8.0, 'y': 1000.0 + rng.random() * 50})
    json.dump(B, open(os.path.join(d, 'buildings.json'), 'w'))


def test_plan():
    with tempfile.TemporaryDirectory() as d:
        make_data(d); M = V.CityMask(d, half=4000.0); dem = DK.load_dem(d)
        Yr = [(0.0, 2000.0), (4.0, 1000.0), (40.0, 2000.0), (50.0, 2000.0)]
        yat = lambda t: float(np.interp(t, [a for a, _ in Yr], [b for _, b in Yr]))
        stays = [dict(t0=15.0, t1=20.0, x=300.0, y=-200.0, name='evento')]
        cfg = V.cfg_of({}); cfg['lens'] = 32.0; cfg['d_min'] = 250.0
        ts, P, L, info = V.plan(M, dem, yat, 50.0, 4.0, 1000.0, stays, cfg)
        d_ = np.linalg.norm(P - L, axis=1)
        base = np.linalg.norm(info['Pb'] - info['Lb'], axis=1)
        assert (np.diff(base) >= -1e-6 * base[:-1]).all(), 'distanza di base non monotona'
        assert base[-1] > 2 * base[0], 'la camera non si allontana'
        pitch = np.degrees(np.arctan2(-(L[:, 2] - P[:, 2]) * -1, np.hypot(*(L - P)[:, :2].T)))
        assert np.percentile(pitch, 95) < 45.0
        i = int(np.argmin(abs(ts - 17.5))); u, v, _ = V.project(np.array([[300.0, -200.0, 0.0]]), P[i], L[i], 32.0)
        assert max(abs(u[0]), abs(v[0])) <= 0.7, 'evento fuori quadro in hover'
        sh = [V.city_share(M, yat(ts[k]), P[k], L[k], 32.0, dem)[0] for k in range(int(10 * 24), len(ts), 48)]
        assert min(sh) >= 0.3, f'quota citta\' troppo bassa: {min(sh):.2f}'


if __name__ == '__main__':
    test_plan(); print('ok')
