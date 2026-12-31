"""Utility comuni del kit: caricamento story, conversione [lat, lon] -> metri locali e ritorno."""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def story_path(slug):
    return os.path.join(ROOT, 'cities', slug, 'story.json')


def load_story(slug_or_path):
    p = slug_or_path if slug_or_path.endswith('.json') else story_path(slug_or_path)
    with open(p) as f:
        s = json.load(f)
    s['_path'] = os.path.abspath(p)
    s['_dir'] = os.path.dirname(s['_path'])
    return apply_preset(s)


def apply_preset(s):
    """regia.preset="story_first" (22/12/2026, KIT: REGIA_STORY_FIRST.md): si parte dal passato (niente "oggi" +
    riavvolgimento), camera alta che tiene la citta' in campo, niente notte, cartello compatto, recap di 20 s.
    Durata: numero esplicito in regia.duration = invariata; assente o "auto" = dai cartelli.
    Idempotente; senza la chiave la story resta identica."""
    R = s.get('regia') or {}
    if R.get('preset') != 'story_first': return s
    y0 = s['city']['start_year']
    R['pacing'] = 'story'; R['camera'] = 'orbit_high'; R['night'] = False
    if not isinstance(R.get('duration'), (int, float)) or not R['duration']:   # nessuna durata fissa (proprietario, 30/12/2026): la decide il contenuto
        n_ = len((s.get('montaggio') or {}).get('cards') or [])
        if n_: R['duration'] = round(n_ * 10.7 + 20); R['duration_computed'] = True   # 10,7 s a cartello + recap 20 s
    R['open'] = {**(R.get('open') or {}), 'year': y0, 'rewind_to': y0, 'hold': 0.5, 'title_t': 1.0}
    R['open'].setdefault('story_lead', 3.4)
    M = s.setdefault('montaggio', {})
    M.setdefault('style', 'mattia'); M.setdefault('label_years', True)
    M.setdefault('recap', {'seconds': 20, 'text': f"{2026 - int(y0):,} years from one spot"})
    return s


class Proj:
    """Proiezione locale equirettangolare, identica a build_render.py (KX = cos(lat0)*111320, KY = 110540)."""

    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.KX = math.cos(math.radians(lat0)) * 111320
        self.KY = 110540

    @classmethod
    def of(cls, story):
        return cls(story['city']['lat0'], story['city']['lon0'])

    def L(self, lat, lon):
        return ((lon - self.lon0) * self.KX, (lat - self.lat0) * self.KY)

    def inv(self, x, y):
        return (self.lat0 + y / self.KY, self.lon0 + x / self.KX)

    def ring(self, latlons):
        return [list(self.L(a, b)) for a, b in latlons]


def data_dir(story):
    """Cartella DATA della città: city.data_dir (relativa alla radice del repo) o data_<slug>."""
    d = story['city'].get('data_dir') or f"data_{story['city']['slug']}"
    return d if os.path.isabs(d) else os.path.join(ROOT, d)
