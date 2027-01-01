# Genera cities/boston/story.json (unica fonte: questo file). Uso: python cities/boston/tools/make_story.py
# Costa storica: tools/shoreline.geojson.gz (livello "Boston Historic Shoreline", ArcGIS, autore presso Northeastern University; licenza non dichiarata -> citata).
import gzip, json, math, os, random
from shapely.geometry import shape, Polygon, box, LineString
from shapely.ops import unary_union, split
from shapely.validation import make_valid
HERE = os.path.dirname(os.path.abspath(__file__)); CITY = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(CITY))
LAT0, LON0 = 42.3585, -71.0600
KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
def XY(lon, lat): return ((lon - LON0) * KX, (lat - LAT0) * KY)
def LL(x, y): return [round(y / KY + LAT0, 6), round(x / KX + LON0, 6)]
def parts(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty] if g.geom_type != 'GeometryCollection' else [q for h in g.geoms for q in parts(h)]

# ---------------- acqua a fasi ----------------
def water():
    F = json.load(gzip.open(HERE + '/shoreline.geojson.gz'))['features']
    E = {}
    for f in F:
        g = shape(f['geometry'])
        E[f['properties']['year']] = unary_union([make_valid(Polygon([XY(*c[:2]) for c in p.exterior.coords], [[XY(*c[:2]) for c in h.coords] for h in p.interiors])) for p in g.geoms])
    modern = unary_union([make_valid(Polygon(r)) for r in json.load(gzip.open(ROOT + '/data_boston_src/land.json.gz'))])
    b = E[1630].bounds; area = box(b[0] + 30, b[1] + 30, b[2] - 30, b[3] - 30)
    # (inizio di validita', terra): ogni mappa vale fino alla successiva
    SEG = [(-9999, E[1630]), (1800, E[1795]), (1830, E[1852]), (1868, E[1880]), (1898, E[1916]), (1925, E[1934]), (1942, E[1950]), (1968, E[1995]), (1996, modern)]
    atoms = [((), area)]
    for _, land in SEG:
        nxt = []
        for v, g in atoms:
            for flag, h in ((1, g.intersection(land)), (0, g.difference(land))):
                if not h.is_empty and h.area > 1: nxt.append((v + (flag,), h))
        m = {}
        for v, g in nxt: m.setdefault(v, []).append(g)
        atoms = [(v, unary_union(g)) for v, g in m.items()]
    starts = [s for s, _ in SEG] + [99999]
    out = []
    backbay = Polygon([XY(*p) for p in [(-71.0985, 42.3440), (-71.0700, 42.3440), (-71.0700, 42.3565), (-71.0985, 42.3565)]])
    def emit(g, a, b_, name):
        g = make_valid(g).buffer(2, join_style=2)   # anche le strisce sottili vanno a fasi (lasciate fisse restavano righe di terra in acqua)
        stack = parts(g)
        while stack:
            p = stack.pop()
            if p.area < 450: continue
            if p.interiors:   # il render disegna solo il contorno
                big = [h for h in p.interiors if Polygon(h).area > 1500]
                p = Polygon(p.exterior, big)   # pozze minuscole: riempite
                if big:
                    x = Polygon(big[0]).representative_point().x
                    cut = parts(split(p, LineString([(x, -1e5), (x, 1e5)])))
                    if len(cut) > 1 or len(cut[0].interiors) < len(p.interiors): stack += cut; continue
                    p = Polygon(p.exterior)   # il taglio non avanza: niente ciclo infinito
            out.append({'name': name, 'ring': [LL(*c) for c in list(p.simplify(6).exterior.coords)[:-1]], 'from': a, 'to': b_, 'c': 'field'})
    for v, g in atoms:
        if all(v) or not any(v): continue
        i = 0
        while i < len(v):
            if not v[i]: i += 1; continue
            j = i
            while j < len(v) and v[j]: j += 1
            a, b_ = starts[i], starts[j]
            if a == 1868:   # Back Bay: riempita da est verso ovest, 1857-1882
                inside = g.intersection(backbay); x1 = XY(-71.0700, 42.35)[0]; x0 = XY(-71.0985, 42.35)[0]; n = 8
                for k in range(n):
                    strip = box(x1 - (x1 - x0) * (k + 1) / n, -1e5, x1 - (x1 - x0) * k / n, 1e5)
                    emit(inside.intersection(strip), 1858 + 24 * k / (n - 1), b_, 'Back Bay fill')
                emit(g.difference(backbay), 1860, b_, 'Landfill 1852-1880')
            else: emit(g, a, b_, f'Shore {a}-{b_}')
            i = j
    return out

def ring(*pts): return [list(p) for p in pts]
def zone(name, born, h, pts, src='W_History', conf='low'):
    """Contorno irregolare (ellisse frastagliata sul riquadro dato) e crescita dal centro: niente quartieri a rettangolo."""
    R = random.Random(name); la = [p[0] for p in pts]; lo = [p[1] for p in pts]
    cy, cx = (min(la) + max(la)) / 2, (min(lo) + max(lo)) / 2; ry, rx = (max(la) - min(la)) / 2, (max(lo) - min(lo)) / 2
    rg = [[round(cy + ry * k * math.sin(i * math.tau / 28), 5), round(cx + rx * k * math.cos(i * math.tau / 28), 5)] for i, k in ((i, R.uniform(0.85, 1.3)) for i in range(28))]
    return {'name': name, 'ring': rg, 'born': born, 'seed': [round(cy, 5), round(cx, 5)] if born[1] > born[0] else None, 'era_height': h, 'src': [src], 'conf': conf}
ZONES = [
    zone('First houses of 1630', [1630, 1630], [3, 5], [(42.3565, -71.0590), (42.3570, -71.0535), (42.3615, -71.0530), (42.3610, -71.0590)]),
    zone('Town Cove and North End', [1630, 1665], [4, 7], [(42.3555, -71.0590), (42.3570, -71.0515), (42.3625, -71.0500), (42.3685, -71.0545), (42.3650, -71.0575), (42.3600, -71.0605)]),
    zone('South part of the old town', [1640, 1720], [5, 8], [(42.3510, -71.0620), (42.3530, -71.0535), (42.3590, -71.0515), (42.3605, -71.0600), (42.3575, -71.0645)]),
    zone('West slope', [1720, 1820], [6, 9], [(42.3560, -71.0700), (42.3575, -71.0605), (42.3660, -71.0580), (42.3668, -71.0690), (42.3605, -71.0720)]),
    zone('Charlestown', [1630, 1700], [4, 7], [(42.3700, -71.0660), (42.3700, -71.0560), (42.3790, -71.0550), (42.3800, -71.0650)]),
    zone('Cambridge village', [1636, 1780], [4, 7], [(42.3695, -71.1250), (42.3695, -71.1110), (42.3790, -71.1110), (42.3790, -71.1250)]),
    zone('Roxbury', [1632, 1820], [4, 7], [(42.3250, -71.0950), (42.3250, -71.0800), (42.3355, -71.0800), (42.3355, -71.0950)]),
    zone('Dorchester', [1632, 1850], [4, 7], [(42.2900, -71.0720), (42.2900, -71.0550), (42.3080, -71.0550), (42.3080, -71.0720)]),
    {'name': 'South End on the Neck', 'ring': ring((42.3340, -71.0800), (42.3420, -71.0610), (42.3500, -71.0600), (42.3505, -71.0690), (42.3470, -71.0755), (42.3400, -71.0840)),
     'born': [1800, 1860], 'seed': [42.3490, -71.0620], 'era_height': [8, 12], 'src': ['W_History'], 'conf': 'low'},
    zone('South Boston', [1805, 1865], [6, 10], [(42.3300, -71.0560), (42.3300, -71.0300), (42.3400, -71.0300), (42.3400, -71.0560)]),
    zone('East Boston', [1835, 1870], [6, 10], [(42.3680, -71.0450), (42.3680, -71.0300), (42.3800, -71.0300), (42.3800, -71.0450)]),
    zone('Cambridgeport and East Cambridge', [1800, 1865], [6, 10], [(42.3600, -71.1100), (42.3600, -71.0750), (42.3740, -71.0750), (42.3740, -71.1100)]),
    zone('Somerville farms and village', [1780, 1870], [5, 8], [(42.3800, -71.1100), (42.3800, -71.0850), (42.3920, -71.0850), (42.3920, -71.1100)]),
]

def lm(name, kind, lat, lon, y, params, src, fp='auto', label=None, demolished=None):
    d = {'name': name, 'kind': kind, 'at': [lat, lon], 'footprint': fp, 'params': params, 'phases': [{'y': y - 2, 'y1': y}],
         'label': True, 'label_name': label or name, 'src': [src], 'conf': 'high'}
    if demolished: d['demolished'] = demolished
    return d
LANDMARKS = [
    lm('Old State House', 'church', 42.35876, -71.05783, 1713, {'l': 34, 'w': 12, 'nave_h': 11, 'tower_h': 24}, 'W_OldStateHouse'),
    dict(lm('Old North Church', 'boston_old_north', 42.366331, -71.054577, 1723, {'ang': -31.5, 'windows': False}, 'W_OldNorth', fp='none'), phases=[{'y': 1723, 'y1': 1724, 'groups': ['tower', 'church']}, {'y': 1740, 'y1': 1741, 'groups': ['spire1'], 'd': 1804.8}, {'y': 1806, 'y1': 1807, 'groups': ['spire2'], 'd': 1954.66}, {'y': 1955, 'y1': 1955.8, 'groups': ['spire3']}]),
    lm('Faneuil Hall', 'hall_market', 42.36004, -71.05618, 1742, {}, 'W_Faneuil'),
    dict(lm('Massachusetts State House', 'boston_state_house', 42.358168, -71.063683, 1798, {'windows': False}, 'W_StateHouse', fp='none'), phases=[{'y': 1796, 'y1': 1798, 'groups': ['bulfinch', 'lantern']}, {'y': 1797.8, 'y1': 1798, 'groups': ['dome_wood'], 'd': 1802}, {'y': 1802, 'y1': 1802.1, 'groups': ['dome_copper'], 'd': 1874}, {'y': 1874, 'y1': 1874.1, 'groups': ['dome_gold']}, {'y': 1893, 'y1': 1895, 'groups': ['rear1895']}, {'y': 1914, 'y1': 1917, 'groups': ['wings1917']}]),
    lm('Bunker Hill Monument', 'tower_square', 42.37634, -71.06075, 1843, {'h': 67, 'w': 9, 'c': 'stone', 'belfry': False}, 'W_BunkerHill', fp='none'),
    lm('Trinity Church', 'church_dome', 42.34996, -71.07548, 1877, {'size': 40, 'base_h': 20, 'drum_r': 8}, 'W_Trinity'),
    dict(lm('Fenway Park', 'boston_fenway', 42.34666, -71.097224, 1912, {'windows': False}, 'W_Fenway', fp='none'), phases=[{'y': 1911, 'y1': 1912.3, 'groups': ['field', 'facade']}, {'y': 1911.2, 'y1': 1912.3, 'groups': ['wood'], 'd': 1934}, {'y': 1911.5, 'y1': 1912.3, 'groups': ['wall12'], 'd': 1934}, {'y': 1934, 'y1': 1934.8, 'groups': ['concrete']}, {'y': 1934.2, 'y1': 1934.8, 'groups': ['wall34'], 'd': 1947}, {'y': 1946, 'y1': 1947, 'groups': ['press']}, {'y': 1947, 'y1': 1947.6, 'groups': ['wall47', 'lights']}, {'y': 2003, 'y1': 2003.5, 'groups': ['monster']}]),
    dict(lm('Custom House Tower', 'boston_custom_house', 42.359042, -71.053562, 1847, {'ang': 12.4, 'windows': False}, 'W_CustomHouse', fp='none'), phases=[{'y': 1837, 'y1': 1847, 'groups': ['base']}, {'y': 1844, 'y1': 1847, 'groups': ['dome37'], 'd': 1913}, {'y': 1913, 'y1': 1915, 'groups': ['tower']}]),
    lm('Prudential Tower', 'skyscraper', 42.34714, -71.08248, 1964, {'h': 228, 'crown': 'mast'}, 'W_Prudential'),
    lm('200 Clarendon (Hancock Tower)', 'skyscraper', 42.34938, -71.07479, 1976, {'h': 241, 'setbacks': []}, 'W_Hancock', label='John Hancock Tower'),
]

PAGES = {'W_History': 'History of Boston', 'W_Boston': 'Boston', 'W_Shawmut': 'Shawmut Peninsula', 'W_Blackstone': 'William Blaxton', 'W_Common': 'Boston Common',
 'W_Latin': 'Boston Latin School', 'W_Harvard': 'Harvard University', 'W_OldStateHouse': 'Old State House (Boston)', 'W_OldNorth': 'Old North Church', 'W_Faneuil': 'Faneuil Hall',
 'W_Fire1760': 'Great Boston Fire of 1760', 'W_Massacre': 'Boston Massacre', 'W_Tea': 'Boston Tea Party', 'W_Revere': "Paul Revere's Midnight Ride", 'W_Siege': 'Siege of Boston',
 'W_Franklin': 'Benjamin Franklin', 'W_StateHouse': 'Massachusetts State House', 'W_Cod': 'Sacred Cod', 'W_RevereHouse': 'Paul Revere House', 'W_Light': 'Boston Light', 'W_Quincy': 'Quincy Market',
 'W_Oyster': 'Union Oyster House', 'W_Liberator': 'The Liberator (newspaper)', 'W_PublicGarden': 'Public Garden (Boston)', 'W_Irish': 'History of Irish Americans in Boston', 'W_BunkerHill': 'Bunker Hill Monument',
 'W_Parker': 'Omni Parker House', 'W_BackBay': 'Back Bay, Boston', 'W_Trinity': 'Trinity Church (Boston)', 'W_Fire1872': 'Great Boston Fire of 1872', 'W_Telephone': 'Alexander Graham Bell',
 'W_Marathon': 'Boston Marathon', 'W_Subway': 'Tremont Street subway', 'W_WorldSeries': '1903 World Series', 'W_Fenway': 'Fenway Park', 'W_CustomHouse': 'Custom House Tower',
 'W_Molasses': 'Great Molasses Flood', 'W_Ruth': 'Curse of the Bambino', 'W_Ducklings': 'Make Way for Ducklings', 'W_Logan': 'Logan International Airport', 'W_Artery': 'Central Artery',
 'W_WestEnd': 'West End, Boston', 'W_GovCenter': 'Government Center, Boston', 'W_Prudential': 'Prudential Tower', 'W_Hancock': '200 Clarendon Street', 'W_BigDig': 'Big Dig',
 'W_Curse': '2004 World Series', 'W_Strong': 'Boston Strong', 'W_Citgo': 'Citgo sign (Boston)', 'W_Beans': 'Boston baked beans', 'W_CreamPie': 'Boston cream pie', 'W_Hutchinson': 'Anne Hutchinson', 'W_Christmas': 'Christmas in Puritan New England', 'W_Publick': 'Publick Occurrences Both Forreign and Domestick', 'W_OldSouth': 'Old South Meeting House', 'W_Quake': '1755 Cape Ann earthquake', 'W_Emerald': 'Emerald Necklace', 'W_Garden': 'Boston Garden', 'W_Hub': 'Boston nicknames', 'W_Seaport': 'South Boston Waterfront'}

# (anno, titolo, riga1, riga2, fonte, tipo, capitolo, bersaglio)
CARDS = [
 (1630, 'A peninsula called Shawmut', 'Boston starts as a small, hilly peninsula,', 'tied to the mainland by one thin neck.', 'W_Shawmut', None, 'The Puritan Town', 'area:[42.3585,-71.0600,900]'),
 (1630.5, 'The hermit on the hill', 'William Blaxton lived here alone, then', 'invited the Puritans over for fresh water.', 'W_Blackstone', 'people', None, 'area:[42.3575,-71.0665,400]'),
 (1634, 'Cows on the Common', 'The town buys 44 acres to graze cattle:', 'Boston Common is born.', 'W_Common', 'tradition', None, 'area:[42.3550,-71.0655,400]'),
 (1635, 'The first public school', 'Boston Latin opens. It is still teaching today.', '', 'W_Latin', 'people', None, None),
 (1636, 'A college across the river', 'A school is founded in what becomes Cambridge.', 'It takes the name of John Harvard.', 'W_Harvard', 'people', None, 'area:[42.3745,-71.1170,500]'),
 (1680, 'The oldest house downtown', 'A wooden house goes up in North Square.', 'It is still standing.', 'W_RevereHouse', None, None, 'area:[42.3637,-71.0537,250]'),
 (1716, 'A light in the harbor', 'Ships are guided in by the first lighthouse', 'built in the colonies.', 'W_Light', None, None, None),
 (1760, 'Fire sweeps the town', 'Hundreds of buildings burn in a single night.', '', 'W_Fire1760', None, None, 'area:[42.3570,-71.0545,450]'),
 (1770, 'Five dead on King Street', 'British soldiers fire into a crowd', 'below the Old State House.', 'W_Massacre', 'people', 'Revolution', 'Old State House'),
 (1773.95, 'Tea in the harbor', '342 chests go over the side.', 'Nobody pays for them.', 'W_Tea', 'legend', None, 'area:[42.3530,-71.0510,400]'),
 (1775.3, 'Paul Revere rides', 'Two lanterns in the North Church steeple:', 'the British are coming by water.', 'W_Revere', 'legend', None, 'Old North Church'),
 (1776.2, 'Evacuation Day', 'The British sail away on March 17.', 'Boston still takes the day off.', 'W_Siege', 'tradition', None, 'area:[42.3335,-71.0460,700]'),
 (1803.5, 'Boston makes new land', 'Hilltops are carted into the water.', 'The city starts growing into its harbor.', 'W_History', None, 'Made Land', 'area:[42.3650,-71.0620,450]'),
 (1826, 'Quincy Market', 'A granite market hall rises on new land', 'behind Faneuil Hall.', 'W_Quincy', 'food', None, 'Faneuil Hall'),
 (1826.8, 'Oysters since 1826', 'The Union Oyster House opens', 'and never really closes.', 'W_Oyster', 'food', None, None),
 (1831, 'The Liberator', 'William Lloyd Garrison prints a call', 'to end slavery now.', 'W_Liberator', 'people', None, None),
 (1837, 'A garden on the mud', 'The Public Garden is laid out on the edge', 'of the tidal flats.', 'W_PublicGarden', None, None, 'area:[42.3540,-71.0705,400]'),
 (1847, 'The Irish arrive', 'Famine sends tens of thousands to Boston.', 'They will change its politics for good.', 'W_Irish', 'people', None, 'area:[42.3660,-71.0530,500]'),
 (1856, 'Boston cream pie', 'A hotel kitchen invents a "pie"', 'that is really a cake.', 'W_CreamPie', 'food', None, None),
 (1857, 'Filling the Back Bay', 'Trains haul gravel day and night.', 'A stinking marsh becomes a neighborhood.', 'W_BackBay', None, 'The Back Bay', 'area:[42.3510,-71.0760,900]'),
 (1858.5, 'The Hub of the Solar System', 'A Boston author crowns the State House.', 'The nickname "the Hub" sticks.', 'W_Hub', 'saying', None, 'Massachusetts State House'),
 (1865, 'Beantown', 'Beans, molasses and salt pork, baked all night,', 'give the city a nickname.', 'W_Beans', 'food', None, None),
 (1872.87, 'The Great Fire', 'In two days the business district burns:', '65 acres of downtown.', 'W_Fire1872', None, 'Fire and Iron', 'area:[42.3550,-71.0565,450]'),
 (1876, '"Mr. Watson, come here"', 'Alexander Graham Bell makes the first', 'telephone call in a Boston lab.', 'W_Telephone', 'people', None, None),
 (1897, 'The first marathon', 'Fifteen runners start out for Boston.', 'They still come every April.', 'W_Marathon', 'sport', None, None),
 (1897.7, "America's first subway", 'Trolleys dive under Tremont Street', 'and the Common.', 'W_Subway', None, None, 'area:[42.3555,-71.0635,400]'),
 (1903, 'The first World Series', 'Boston beats Pittsburgh.', '', 'W_WorldSeries', 'sport', None, None),
 (1919.04, 'The Molasses Flood', 'A giant tank bursts in the North End.', '21 people die in the wave.', 'W_Molasses', 'legend', 'The Modern City', 'area:[42.3685,-71.0560,350]'),
 (1920, 'The Curse of the Bambino', 'The Red Sox send Babe Ruth to New York.', 'Then they wait 86 years.', 'W_Ruth', 'legend', None, 'Fenway Park'),
 (1923, 'An airfield on the flats', 'A runway opens on new land', 'in East Boston: today Logan Airport.', 'W_Logan', None, None, 'area:[42.3650,-71.0100,1500]'),
 (1941, 'Make Way for Ducklings', 'A children\'s book makes a mother duck', 'the most famous walker in town.', 'W_Ducklings', 'legend', None, 'area:[42.3540,-71.0705,350]'),
 (1954, 'The other Green Monster', 'An elevated highway cuts downtown', 'off from its own waterfront.', 'W_Artery', None, None, 'area:[42.3590,-71.0535,600]'),
 (1958, 'The West End is razed', 'A whole neighborhood is cleared', 'for "urban renewal".', 'W_WestEnd', 'people', None, 'area:[42.3640,-71.0660,400]'),
 (1965, 'The Citgo sign', 'A gas station ad becomes', "the skyline's favorite landmark.", 'W_Citgo', 'saying', None, 'area:[42.3490,-71.0955,350]'),
 (1968, 'Brick and concrete', 'Scollay Square disappears under', 'Government Center.', 'W_GovCenter', None, 'Tower Age', 'area:[42.3605,-71.0590,350]'),
 (1991, 'The Big Dig', 'The highway goes underground.', 'It takes about 15 years.', 'W_BigDig', None, None, 'area:[42.3580,-71.0530,900]'),
 (2004.8, 'The curse is broken', 'The Red Sox sweep the World Series.', '', 'W_Curse', 'sport', None, 'Fenway Park'),
 (2013.3, 'Boston Strong', 'After the Marathon bombing, two words', 'hold the city together.', 'W_Strong', 'saying', None, 'area:[42.3498,-71.0788,350]'),
 (2019, 'The Seaport', 'Parking lots on 19th-century landfill', 'turn into a new district.', 'W_Seaport', None, None, 'area:[42.3505,-71.0440,700]'),

 (1638, 'Banished for speaking', 'Anne Hutchinson preaches at home and is', 'thrown out of the colony.', 'W_Hutchinson', 'people', None, 'area:[42.3575,-71.0590,350]'),
 (1659, 'Christmas is illegal', 'Puritan Massachusetts fines anyone', 'caught celebrating it.', 'W_Christmas', 'tradition', None, 'area:[42.3590,-71.0575,500]'),
 (1690, 'The first newspaper', 'Publick Occurrences prints one issue.', 'The government shuts it down.', 'W_Publick', 'people', None, None),
 (1706, 'Born on Milk Street', 'Benjamin Franklin arrives, the son of', 'a candle maker.', 'W_Franklin', 'people', None, 'area:[42.3570,-71.0580,300]'),
 (1729, 'Old South Meeting House', 'The biggest room in town.', 'The tea protest will start here.', 'W_OldSouth', None, None, 'area:[42.3569,-71.0586,250]'),
 (1755.88, 'The earth shakes', 'The Cape Ann earthquake knocks down', 'chimneys all over town.', 'W_Quake', 'legend', None, 'area:[42.3600,-71.0570,700]'),
 (1795.5, 'A time capsule', 'Samuel Adams and Paul Revere hide it', 'in the State House cornerstone.', 'W_StateHouse', 'legend', None, 'Massachusetts State House'),
 (1822, 'From town to city', 'Boston finally elects a mayor.', '', 'W_History', None, None, 'area:[42.3588,-71.0578,600]'),
 (1878, 'The Emerald Necklace', 'Frederick Law Olmsted strings parks', 'around the city.', 'W_Emerald', None, None, 'area:[42.3390,-71.0960,1200]'),
 (1928, 'Boston Garden', 'One arena for hockey, boxing and,', 'later, the Celtics.', 'W_Garden', 'sport', None, 'area:[42.3662,-71.0621,350]'),
]
SOSTE = [('Old State House', 1713, 1714, 'Old State House (1713)'), ('Old North Church', 1723, 1724, 'Old North Church (1723)'), ('Faneuil Hall', 1742, 1743, 'Faneuil Hall (1742)'),
 ('Massachusetts State House', 1798, 1799, 'The golden dome (1798)'), ('Bunker Hill Monument', 1842, 1843.4, 'Bunker Hill Monument (1843)'), ('Trinity Church', 1876, 1877.3, 'Trinity Church (1877)'),
 ('Fenway Park', 1911, 1912.3, 'Fenway Park (1912)'), ('Custom House Tower', 1914, 1915.2, 'Custom House Tower (1915)'), ('Prudential Tower', 1963, 1964.3, 'Prudential Tower (1964)'),
 ('200 Clarendon (Hancock Tower)', 1975, 1976.3, 'John Hancock Tower (1976)')]

def story():
    cards = []
    for y, t, l1, l2, src, kind, chap, tgt in sorted(CARDS, key=lambda c: c[0]):
        c = {'y': y, 'title': t, 'lines': [x for x in (l1, l2) if x], 'hold_s': 6, 'src': [src]}
        if kind: c['kind'] = kind
        if chap: c['chapter'] = chap
        if tgt: c['target'] = tgt
        cards.append(c)
    pop = [[1630, 0, 'rough estimate'], [1650, 2000, 'historical estimate'], [1700, 7000, 'historical estimate'], [1742, 16000, 'historical estimate']]
    pop += [[y, n, 'census'] for y, n in [(1790, 18320), (1800, 24937), (1810, 33787), (1820, 43298), (1830, 61392), (1840, 93383), (1850, 136881), (1860, 177840), (1870, 250526), (1880, 362839), (1890, 448477), (1900, 560892), (1910, 670585), (1920, 748060), (1930, 781188), (1940, 770816), (1950, 801444), (1960, 697197), (1970, 641071), (1980, 562994), (1990, 574283), (2000, 589141), (2010, 617594), (2020, 675647)]]
    return {'version': 1,
      'city': {'slug': 'boston', 'name': 'Boston', 'country': 'United States', 'lat0': LAT0, 'lon0': LON0, 'radius_m': 11000, 'start_year': 1630, 'end_year': 2026,
               'title': 'Boston: The City That Built Itself on the Sea | 396 Years in a 3D Timelapse', 'data_source': 'custom', 'data_dir': 'data_boston', 'urban_tile': 1000, 'urban_ground_timed': True, 'style': {'street': '#a9a294', 'site_ground': '#968d7d', 'glint_free': True}, 'style_preset': 'central',
               'population': pop, 'pop_src': ['W_Boston'], 'data_reliable_from': 1870,
               'eras': [[1630, 'Puritan town', '#c9a24a'], [1775, 'Revolution', '#b4553d'], [1800, 'Port city', '#7d9c5a'], [1872, 'Industrial city', '#8a8f99'], [1950, 'Modern Boston', '#6aa0c8']],
               'polities': [{'y': 1630, 'name': 'Massachusetts Bay Colony', 'flag_colors': ['#f4f1e8']}, {'y': 1692, 'name': 'Province of Massachusetts Bay', 'flag_colors': ['#f4f1e8']}, {'y': 1776.5, 'name': 'United States', 'flag_colors': ['#3c3b6e', '#f4f1e8', '#b22234'], 'flag': 'usa'}]},
      'sources': {k: {'title': f'Wikipedia: {v}', 'url': 'https://en.wikipedia.org/wiki/' + v.replace(' ', '_')} for k, v in PAGES.items()},
      'history': {'zones': ZONES, 'walls': [], 'lost': [], 'floods': [], 'bridges': [], 'water': water(),
        'gutting': [{'name': 'West End', 'ring': ring((42.3610, -71.0690), (42.3610, -71.0620), (42.3665, -71.0620), (42.3665, -71.0690)), 'from': 1820, 'until': 1959, 'src': ['W_WestEnd'], 'conf': 'low'},
                    {'name': 'Central Artery corridor', 'ring': ring((42.3525, -71.0592), (42.3555, -71.0553), (42.3600, -71.0535), (42.3650, -71.0575), (42.3645, -71.0590), (42.3598, -71.0553), (42.3560, -71.0570), (42.3528, -71.0603)), 'from': 1700, 'until': 1951, 'src': ['W_Artery'], 'conf': 'low'}],
        'fires': [{'name': 'Great Boston Fire of 1760', 'ring': ring((42.3545, -71.0565), (42.3550, -71.0520), (42.3590, -71.0525), (42.3585, -71.0575)), 'y': 1760.22, 'y1': 1760.24, 'destroy': True, 'rebuild_years': 4, 'flames': 30, 'smoke': 6, 'src': ['W_Fire1760'], 'conf': 'low'},
                  {'name': 'Great Boston Fire of 1872', 'ring': ring((42.3522, -71.0600), (42.3530, -71.0530), (42.3578, -71.0515), (42.3575, -71.0592)), 'y': 1872.86, 'y1': 1872.87, 'destroy': True, 'rebuild_years': 3, 'flames': 45, 'smoke': 9, 'src': ['W_Fire1872'], 'conf': 'medium'}]},
      'landmarks': LANDMARKS,
      'regia': {'preset': 'story_first', 'music': 'waking_monument', 'duration': 515, 'orbit': {'deg_s': 1.7, 'c_path': [[1630, 0, 0], [1800, -200, -100], [1850, -500, -500], [1880, -1200, -900], [1920, -1800, -1500], [1960, -1200, -1000], [2026, -800, -600]]}, 'rmin': 0.5, 'rmax': 8.0,
                'soste': [{'y0': a, 'y1': b, 'dur': 6, 'caption': c, 'target': n, 'shot': 'medium', 'fx': 'hammer', 'src': next(l['src'] for l in LANDMARKS if l['name'] == n), 'conf': 'high'} for n, a, b, c in SOSTE]},
      'montaggio': {'channel': 'Timelapse Cities', 'open': ['BOSTON, 1630', 'a hilly peninsula', '396 YEARS', 'Open data, reconstruction before 1870'], 'title': ['BOSTON', '1630 TO NOW'],
                    'end': ['BOSTON · 396 YEARS', 'WHICH CITY NEXT?'], 'cards': cards, 'cta': 'Which city should grow next? Tell me in the comments',
                    'sources_card': {'seconds': 8, 'max': 14, 'no_ai': 'NO AI: every frame is rendered from open data', 'items': [
                        'Buildings and years: City of Boston (Analyze Boston), MassGIS property tax parcels and structures', 'Shoreline 1630-1995: Boston Historic Shoreline layer (ArcGIS Online, Northeastern University)',
                        'Present coast: U.S. Census Bureau TIGER', 'Before 1870 and for buildings that no longer stand: approximate reconstruction', 'History: Wikipedia EN', 'Population: U.S. census figures as listed on Wikipedia']}}}

if __name__ == '__main__':
    s = story(); json.dump(s, open(CITY + '/story.json', 'w'), ensure_ascii=False, indent=1)
    print('water', len(s['history']['water']), 'cards', len(s['montaggio']['cards']), 'human', sum(1 for c in s['montaggio']['cards'] if c.get('kind')), 'soste', len(s['regia']['soste']), 'MB', round(os.path.getsize(CITY + '/story.json') / 1e6, 2))
