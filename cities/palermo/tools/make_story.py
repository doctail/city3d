# Genera cities/palermo/story.json. Le modifiche alla story si fanno QUI e poi: python cities/palermo/tools/make_story.py
import json, math
LAT0, LON0 = 38.1157, 13.3615
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
def ll(x, y): return [round(LAT0 + y / KY, 5), round(LON0 + x / KX, 5)]
def xy(la, lo): return ((lo - LON0) * KX, (la - LAT0) * KY)
P0, P1 = xy(38.11215, 13.35268), xy(38.11966, 13.37126)   # Porta Nuova -> Porta Felice: asse del Cassaro
def strip(s0, s1, hw, n=5):
    ux, uy = P1[0] - P0[0], P1[1] - P0[1]; L = math.hypot(ux, uy); vx, vy = -uy / L, ux / L
    a = [(s0 + (s1 - s0) * i / n) for i in range(n + 1)]
    def pt(s, t): return ll(P0[0] + ux * s + vx * t, P0[1] + uy * s + vy * t)
    k = lambda i: hw * (0.75 if i in (0, n) else 1.0)
    return [pt(s, k(i)) for i, s in enumerate(a)] + [pt(s, -k(i)) for i, s in reversed(list(enumerate(a)))]
OLD = [[38.1108, 13.3522], [38.1208, 13.3553], [38.1222, 13.3601], [38.1210, 13.3668], [38.1197, 13.3712], [38.1148, 13.3738],
       [38.1112, 13.3728], [38.1092, 13.3662], [38.1078, 13.3590], [38.1092, 13.3538]]

def path(pts, w):   # fiume: linea [lat, lon] allargata di w metri
    from shapely.geometry import LineString
    return LineString([xy(a, b) for a, b in pts]).buffer(w / 2, join_style=2, cap_style=2)
PAPIRETO = path([[38.1166, 13.3488], [38.1178, 13.3525], [38.1190, 13.3565], [38.1193, 13.3610], [38.1195, 13.3650], [38.1199, 13.3685]], 45)
KEMONIA = path([[38.1072, 13.3500], [38.1092, 13.3545], [38.1110, 13.3575], [38.1128, 13.3610], [38.1150, 13.3640], [38.1170, 13.3660], [38.1190, 13.3685]], 40)
def rings(g): return [[ll(x, y) for x, y in list(q.exterior.coords)[:-1]] for q in getattr(g, 'geoms', [g])]
def split_old():
    from shapely.geometry import Polygon
    g = Polygon([xy(a, b) for a, b in OLD]).difference(PAPIRETO.union(KEMONIA).buffer(8))
    return [q for q in rings(g) if len(q) > 3]
src = lambda u, t: {'url': u, 'title': t}
W = 'https://en.wikipedia.org/wiki/'; I = 'https://it.wikipedia.org/wiki/'
sources = {
 'S1': src(W + 'Palermo', 'Wikipedia EN, Palermo'), 'S2': src(I + 'Storia_di_Palermo', 'Wikipedia IT, Storia di Palermo'),
 'S3': src(I + 'Via_Roma_(Palermo)', 'Wikipedia IT, Via Roma'), 'S4': src(I + 'Castello_a_Mare_(Palermo)', 'Wikipedia IT, Castello a Mare'),
 'S5': src(I + 'Teatro_Massimo_Vittorio_Emanuele', 'Wikipedia IT, Teatro Massimo'), 'S6': src(I + 'Palermo_Football_Club', 'Wikipedia IT, Palermo FC'),
 'S7': src(I + 'Kemonia', 'Wikipedia IT, Kemonia and Papireto'), 'S8': src(W + 'Via_Maqueda', 'Wikipedia EN, Via Maqueda and Cassaro'),
 'S9': src(W + 'Sack_of_Palermo', 'Wikipedia EN, Sack of Palermo'), 'S10': src(W + 'Bombing_of_Palermo_in_World_War_II', 'Wikipedia EN, Bombing of Palermo'),
 'S11': src(I + 'Peste_di_Palermo_del_1624-25', 'Wikipedia IT, plague of 1624'), 'W-70': src('https://en.wikipedia.org/wiki/In_Verrem', 'In_Verrem'), 'W100': src('https://en.wikipedia.org/wiki/In_Verrem', 'In_Verrem'), 'W900': src('https://www.smarteducationunescosicilia.it/?p=48303', '?p=48303'), 'W937': src('https://en.wikipedia.org/wiki/Kalsa', 'Kalsa'), 'W973': src('https://www.smarteducationunescosicilia.it/?p=48303', '?p=48303'), 'W1000': src('https://en.wikipedia.org/wiki/Cassata', 'Cassata'), 'W1154': src('https://en.wikipedia.org/wiki/Muhammad_al-Idrisi', 'Muhammad_al-Idrisi'), 'W1174': src('https://en.wikipedia.org/wiki/Monreale_Cathedral', 'Monreale_Cathedral'), 'W1230': src('https://en.wikipedia.org/wiki/Sicilian_School', 'Sicilian_School'), 'W1450': src('https://en.wikipedia.org/wiki/Pani_c%C3%A2_meusa', 'Pani_c%C3%A2_meusa'), 'W1492': src('https://en.wikipedia.org/wiki/Expulsion_of_the_Jews_from_Sicily', 'Expulsion_of_the_Jews_from_Sicily'), 'W1535': src('https://en.wikipedia.org/wiki/Porta_Nuova_(Palermo)', 'Porta_Nuova_(Palermo)'), 'W1575': src('https://arthistory.dartmouth.edu/sites/art_history.prod/files/art_history/wysiwyg/kassler-taub_urban_waterscape.pdf', 'kassler-taub_urban_waterscape.pdf'), 'W1700': src('https://en.wikipedia.org/wiki/Genius_of_Palermo', 'Genius_of_Palermo'), 'W1787': src('https://en.wikipedia.org/wiki/Mount_Pellegrino', 'Mount_Pellegrino'), 'W1801': src('https://en.wikipedia.org/wiki/Ceres_(dwarf_planet)', 'Ceres_(dwarf_planet)'), 'W1828': src('https://en.wikipedia.org/wiki/Opera_dei_Pupi', 'Opera_dei_Pupi'), 'W1874': src('https://en.wikipedia.org/wiki/Teatro_Politeama,_Palermo', 'Teatro_Politeama,_Palermo'), 'W1906': src('https://en.wikipedia.org/wiki/Targa_Florio', 'Targa_Florio'), 'W1912': src('https://en.wikipedia.org/wiki/Mondello', 'Mondello'), 'W1937': src('https://en.wikipedia.org/wiki/Technetium', 'Technetium'), 'W1992': src('https://en.wikipedia.org/wiki/Giovanni_Falcone', 'Giovanni_Falcone'), 'W2001': src('https://en.wikipedia.org/wiki/Opera_dei_Pupi', 'Opera_dei_Pupi'), 'S12': src('general reference, to verify', 'To verify before publishing')}

C = []   # (anno, titolo, riga1, riga2, kind, src, bersaglio, capitolo)
def c(y, t, a, b='', kind=None, s='S12', tg=None, ch=None): C.append((y, t, a, b, kind, s, tg, ch))
OA = 'area:[38.11330,13.35700,260]'; CA = 'area:[38.11560,13.36150,300]'; HB = 'area:[38.11950,13.36800,300]'; KA = 'area:[38.11420,13.36900,300]'
c(-734, 'A ridge between two rivers', 'Phoenician sailors settle a spur of rock between the Kemonia and the Papireto.', 'The date 734 BC is traditional.', s='S1', tg=OA, ch='Phoenicians and Romans')
c(-600, 'Ziz, "the flower"?', 'Coins point to the name Ziz. Its meaning, "flower",', 'is still debated.', 'legend', 'S1', OA)
c(-480, 'The Greeks call it "All Harbor"', 'Panormos: the sea reached deep inside, up the two river mouths.', '', 'saying', 'S1', HB)
c(-409, 'Raided by Syracuse', 'The Greek general Hermocrates loots the countryside.', '', None, 'S1', OA)
c(-350, 'Two towns in one', 'The old town up the ridge, the "new town" down toward the harbor.', '', 'people', 'S1', OA)
c(-276, 'Pyrrhus passes through', 'The Greek king takes the city. A year later Carthage is back.', '', 'people', 'S1', OA)
c(-254, 'Rome takes Panormus', 'A Roman fleet besieges the city. It falls in 254 BC.', '', 'people', 'S2', OA)
c(-70, 'Cicero vs the governor', 'Cicero prosecutes Verres for plundering Sicily.', '', 'people', 'W-70', OA)
c(-27, 'A Roman colony', 'Theatre and mosaic houses rise near today\'s Piazza Vittoria.', '', None, 'S2', OA)
c(-250, 'Carthage tries again', 'A Carthaginian army attacks the city and is beaten.', '', None, 'S1', OA)
c(100, 'Grain for Rome', 'Sicily is one of the great grain provinces that feed Rome.', '', 'food', 'W100', HB)
c(250, 'Behind Punic walls', 'The Roman city still lives inside the old double ring.', '', None, 'S1', CA)
c(440, 'The Vandals arrive', 'Geiseric\'s fleet takes the city.', '', None, 'S1', OA)
c(535, 'Byzantine again', 'Belisarius sails in and wins it for Constantinople.', '', 'people', 'S2', HB)
c(488, 'Under the Goths', 'Theodoric\'s Ostrogoths rule Sicily.', '', None, 'S1', CA)
c(700, 'A fortress town', 'For three centuries the city answers to Constantinople.', '', None, 'S2', OA)
c(831, 'The Arabs take Balarm', 'The city becomes the capital of Islamic Sicily.', '', None, 'S2', CA, 'The Arab capital')
c(900, 'Street markets are born', 'Ballaro: some food markets still sit where Arab writers saw them.', 'Still loud today.', 'food', 'W900', 'area:[38.11250,13.36000,200]')
c(937, 'The Kalsa', 'The emirs build a walled quarter by the sea:', 'al-Khalisa, "the chosen one".', 'people', 'W937', KA)
c(973, 'A city of mosques', 'The traveller Ibn Hawqal writes of hundreds of them.', '', 'people', 'W973', CA)
c(1000, 'A sweet in a bowl', 'Legend: cassata takes its name from the Arabic "qas\'a", a bowl.', '', 'food', 'W1000', CA)
c(1072, 'The Normans break in', 'Robert Guiscard and Roger take Palermo after a long siege.', '', 'people', 'S1', KA, 'Normans and Swabians')
c(1130, 'A kingdom is born', 'Roger II is crowned king. Palermo is his capital.', '', 'people', 'S2', 'Norman Palace')
c(1154, 'The world, drawn in Palermo', 'The geographer al-Idrisi maps the known world for King Roger.', '', 'people', 'W1154', 'Norman Palace')
c(1174, 'Monreale on the hill', 'William II builds a cathedral covered in gold mosaics.', '', 'legend', 'W1174', 'area:[38.11100,13.35330,200]')
c(1230, 'Poetry at court', 'Under Frederick II, poets write love lyrics in a Sicilian vernacular.', 'The sonnet is born in this circle.', 'tradition', 'W1230', 'Norman Palace')
c(1282, 'The Vespers', 'At evening prayer, a revolt against French rule spreads from Palermo.', '', 'people', 'S2', CA, 'Kings from abroad')
c(1330, 'A shrunken capital', 'From many times more under the Arabs: about 51,000 people.', '', None, 'S1', CA)
c(1450, 'The spleen sandwich', 'Pane ca\' meusa: tradition says Jewish butchers first sold it.', 'Still a street food.', 'food', 'W1450', 'area:[38.11700,13.36600,200]')
c(1492, 'The Jews are expelled', 'A community of centuries is forced to leave Sicily.', '', 'people', 'W1492', 'area:[38.11250,13.36300,200]')
c(1535, 'An emperor at the gate', 'Charles V enters the city on his way back from Tunis.', 'New bastions follow.', 'people', 'W1535', 'Porta Nuova', 'The viceroys')
c(1557, 'The river strikes back', 'The Kemonia floods the old city.', '', None, 'S7', OA)
c(1575, 'A new pier', 'The harbor moves north: a new mole goes out into open sea.', '', None, 'W1575', 'area:[38.12800,13.37200,400]')
c(1581, 'The Cassaro reaches the sea', 'The ancient main street is stretched down to the shore.', '', None, 'S8', 'Porta Felice')
c(1591, 'The old port is filled', 'Silted by the rivers, the inner harbor becomes land.', '', None, 'S7', HB)
c(1600, 'Via Maqueda', 'A straight new street cuts the city into four quarters.', '', None, 'S8', CA)
c(1608, 'Quattro Canti', 'Four curved facades: seasons, kings and patron saints.', '', 'tradition', 'S8', CA)
c(1624, 'Plague, and a saint', 'Bones found on Monte Pellegrino are hailed as Saint Rosalia\'s.', 'The plague fades.', 'legend', 'S11', CA, 'Saints and theatres')
c(1625, 'U Fistinu', 'Every July a giant float carries the "Santuzza" down the Cassaro.', '', 'tradition', 'S11', 'Porta Felice')
c(1700, 'The Genius of Palermo', 'An old man nursing a snake: the city\'s unofficial patron.', '', 'legend', 'W1700', 'area:[38.11700,13.36550,200]')
c(1787, 'Goethe steps ashore', 'He praises Monte Pellegrino as a most beautiful headland.', '', 'people', 'W1787', HB)
c(1801, 'A new world from the palace roof', 'Giuseppe Piazzi discovers Ceres from the Palermo observatory.', '', 'people', 'W1801', 'Norman Palace')
c(1828, 'Paladins on strings', 'The Sicilian puppet theatre fills the alleys at night.', '', 'tradition', 'W1828', CA)
c(1860, 'Garibaldi takes the city', 'He enters on 27 May. Bourbon guns shell the streets.', '', 'people', 'S1', 'area:[38.11100,13.36900,250]', 'The modern city')
c(1866, 'Seven and a half days', 'A revolt against the new Italian state is crushed.', '', None, 'S2', CA)
c(1874, 'A theatre for the people', 'The Politeama opens, with a bronze chariot over the door.', '', None, 'W1874', 'Politeama')
c(1891, 'The National Exhibition', 'The Florio family puts Palermo on Europe\'s stage.', '', 'people', 'S2', 'area:[38.12800,13.35500,400]')
c(1897, 'Teatro Massimo', 'Twenty-two years of work. It opens with Verdi\'s Falstaff.', '', None, 'S5', 'Teatro Massimo')
c(1900, 'A football club', 'Founded with English residents. Pink and black arrive in 1907.', '', 'sport', 'S6', 'area:[38.14000,13.35000,500]')
c(1906, 'Targa Florio', 'Vincenzo Florio launches a road race through the mountains.', '', 'sport', 'W1906', 'area:[38.13500,13.35500,600]')
c(1910, 'Via Roma', 'A new avenue tears through palaces, convents and alleys.', '', None, 'S3', 'area:[38.11800,13.36300,250]')
c(1912, 'Mondello, out of the marsh', 'A drained swamp becomes the city\'s beach.', '', 'tradition', 'W1912', 'area:[38.20000,13.32500,600]')
c(1922, 'The sea castle comes down', 'The old harbor fortress is demolished.', '', None, 'S4', 'Castello a Mare')
c(1937, 'A new element', 'Technetium, the first man-made element, is identified in Palermo.', '', 'people', 'W1937', CA)
c(1943, 'Bombs on the old city', 'Air raids wreck the harbor and whole quarters of the center.', '', None, 'S10', HB, 'War and sack')
c(1947, 'Capital of an island region', 'The Sicilian Parliament sits in the Norman Palace.', '', None, 'S2', 'Norman Palace')
c(1960, 'The Sack of Palermo', 'Villas and orange groves give way to concrete blocks.', '', None, 'S9', 'area:[38.14000,13.34500,500]')
c(1970, 'The last orchards', 'The Conca d\'Oro, the golden basin of citrus, shrinks fast.', '', 'food', 'S9', 'area:[38.13000,13.32000,700]')
c(1981, 'About 700,000 people', 'The census peak.', '', None, 'S1', 'area:[38.13500,13.34000,900]')
c(1992, '1992', 'Judges Giovanni Falcone and Paolo Borsellino are killed by the Mafia.', '', 'people', 'W1992', 'area:[38.14500,13.34800,500]')
c(2001, 'The puppets are heritage', 'UNESCO lists the Sicilian puppet theatre.', '', 'tradition', 'W2001', CA)
c(2015, 'Arab-Norman Palermo', 'Palaces, churches and a bridge join the UNESCO list.', '', 'tradition', 'S1', 'San Cataldo')

cards = []
for y, t, a, b, kind, s, tg, ch in C:
    d = {'y': y, 'title': t, 'lines': [a] + ([b] if b else []), 'hold_s': 5, 'src': [s], 'conf': 'low' if s == 'S12' else 'medium', 'target': tg, 'shot': 'medium'}
    if kind: d['kind'] = kind
    if ch: d['chapter'] = ch
    cards.append(d)

def lm(name, kind, at, y0, y1, s='S12', fp='none', demol=None, **p):
    d = {'name': name, 'kind': kind, 'at': at, 'footprint': fp, 'params': p, 'phases': [{'y': y0, 'y1': y1}], 'label': True, 'src': [s], 'conf': 'low' if s == 'S12' else 'medium'}
    if demol: d['demolished'] = demol
    return d
landmarks = [
 lm('Norman Palace', 'palace_courtyard', [38.11107, 13.35334], 1130, 1140, 'S2', l=125, w=85, h=26, ang=27, corner_towers=True),
 lm('Cathedral', 'cathedral', [38.11433, 13.35599], 1180, 1185, 'S2', l=120, w=56, nave_h=30, tower_h=55, ang=27),
 lm('San Cataldo', 'palermo_domes', [38.11475, 13.36247], 1155, 1160, ang=27, n=3, r=7, h=18),
 lm('San Giovanni degli Eremiti', 'palermo_domes', [38.10957, 13.35470], 1132, 1140, ang=0, n=4, r=6, h=13),
 lm('Zisa', 'palace_courtyard', [38.11677, 13.34106], 1165, 1175, l=48, w=26, h=30, ang=0),
 lm('Porta Nuova', 'gate_towers', [38.11215, 13.35268], 1583, 1669, h=30, tower_r=6, gap=10, depth=10, arch_w=7, arch_h=12, ang=117),
 lm('Porta Felice', 'gate_towers', [38.11966, 13.37126], 1582, 1637, h=28, tower_r=6, gap=12, depth=8, arch_w=10, arch_h=1, ang=117),
 lm('Castello a Mare', 'castle', [38.12203, 13.36694], 900, 1100, 'S4', demol=[1922, 1923], l=90, w=90),
 lm('Steri', 'palace_courtyard', [38.11759, 13.37013], 1310, 1330, l=55, w=45, h=20, ang=27),
 lm('Politeama', 'palermo_politeama', [38.12517, 13.35677], 1867, 1874, r=36, ang=150),
 lm('Teatro Massimo', 'palermo_massimo', [38.12016, 13.35714], 1875, 1897, 'S5', l=130, w=84, ang=120),
]
def sosta(y, cap, tg, shot='medium', fx='bell', s='S12', lm0=None, dur=6, weight=7):
    d = {'y0': y, 'y1': y + 0.6, 'dur': dur, 'caption': cap, 'target': tg, 'shot': shot, 'fx': fx, 'src': [s], 'conf': 'low' if s == 'S12' else 'medium', 'weight': weight}
    if lm0: d['lm_y0'] = d['lm_y1'] = lm0
    return d
soste = [
 sosta(-500, 'The town on the ridge (500 BC)', 'area:[38.11330,13.35700,260]', fx='hammer', s='S1'),
 sosta(1143, 'The royal palace (1140)', 'Norman Palace', fx='hammer', s='S2', lm0=1145),
 sosta(1162, 'Red domes of San Cataldo (1160)', 'San Cataldo', shot='close', lm0=1162),
 sosta(1177, 'The Zisa, a summer palace (1175)', 'Zisa', fx='water', lm0=1177),
 sosta(1187, 'The cathedral (1185)', 'Cathedral', s='S2', lm0=1188, weight='max'),
 sosta(1640, 'Porta Felice on the sea (1637)', 'Porta Felice', fx='water', lm0=1640),
 sosta(1671, 'Porta Nuova (1669)', 'Porta Nuova', shot='close', fx='hammer', lm0=1672),
 sosta(1875.5, 'The Politeama (1874)', 'Politeama', fx='crowd', lm0=1876),
 sosta(1898, 'Teatro Massimo (1897)', 'Teatro Massimo', fx='crowd', s='S5', lm0=1899, weight='max'),
]
hist = {
 'zones': [
  {'name': 'Paleapolis', 'ring': strip(0.0, 0.27, 230), 'born': [-734, -734], 'seed': None, 'era_height': [[-800, 3, 5], [800, 6, 10], [1200, 9, 15]], 'src': ['S1'], 'conf': 'low'},
  {'name': 'Neapolis', 'ring': strip(0.27, 0.62, 240), 'born': [-550, -300], 'seed': list(ll(*P0)), 'era_height': [[-600, 3, 5], [800, 6, 10], [1200, 9, 15]], 'src': ['S1'], 'conf': 'low'},
  {'name': 'Kalsa', 'ring': [[38.1167, 13.3658], [38.1172, 13.3716], [38.1138, 13.3732], [38.1120, 13.3692], [38.1135, 13.3655]], 'born': [937, 960], 'seed': None, 'era_height': [6, 11], 'src': ['S12'], 'conf': 'low'},
  *[{'name': f'Arab suburbs {i}', 'ring': r, 'born': [835, 1060], 'seed': [38.1140, 13.3590], 'era_height': [[800, 5, 9], [1400, 9, 15]], 'src': ['S2'], 'conf': 'low'} for i, r in enumerate(split_old(), 1)],
  {'name': 'Monreale', 'ring': [[38.0838, 13.2888], [38.0840, 13.2945], [38.0800, 13.2950], [38.0795, 13.2895]], 'born': [1180, 1350], 'seed': None, 'era_height': [7, 12], 'src': ['S12'], 'conf': 'low'}],
 'walls': [
  {'name': 'Punic walls', 'ring': strip(0.0, 0.62, 250), 'built': [-520, -450], 'demolished': 1100, 'height': 9, 'width': 3.5, 'towers_every_m': 90, 'src': ['S1'], 'conf': 'low'},
  {'name': 'Bastions of the viceroys', 'ring': OLD, 'built': [1536, 1575], 'demolished': 1870, 'height': 11, 'width': 5, 'towers_every_m': 160, 'src': ['S12'], 'conf': 'low'}],
 'gutting': [
  {'name': 'Via Maqueda', 'ring': [[38.10905, 13.36595], [38.12000, 13.35735], [38.12010, 13.35755], [38.10915, 13.36620]], 'from': -734, 'until': 1600, 'src': ['S8'], 'conf': 'low'},
  {'name': 'Via Roma', 'ring': [[38.11022, 13.36673], [38.12242, 13.35903], [38.12248, 13.35917], [38.11028, 13.36687]], 'from': -734, 'until': 1910, 'src': ['S3'], 'conf': 'low'}],
 'lost': [], 'bridges': [],
 'water': [{'name': 'Inner harbor filled in 1591', 'ring': [[38.1212, 13.3690], [38.1188, 13.3698], [38.1174, 13.3668], [38.1166, 13.3641], [38.1178, 13.3640], [38.1196, 13.3666]], 'from': 1591, 'to': 9999, 'c': 'field', 'src': ['S7'], 'conf': 'low'}],
 'floods': [{'name': f'{n} {i}', 'ring': r, 'y': -734, 'y1': y1, 'depth': 1.5, 'src': ['S7'], 'conf': 'low'} for n, g, y1 in (('Papireto', PAPIRETO, 1591), ('Kemonia', KEMONIA, 1560)) for i, r in enumerate(rings(g), 1)],
 'fires': [
  {'name': 'Shelling of 1860', 'ring': [[38.1135, 13.3610], [38.1140, 13.3660], [38.1110, 13.3660], [38.1105, 13.3610]], 'y': 1860.4, 'y1': 1860.5, 'destroy': False, 'flames': 25, 'smoke': 5, 'src': ['S1'], 'conf': 'low'},
  {'name': 'Air raids of 1943', 'ring': [[38.1230, 13.3640], [38.1215, 13.3725], [38.1150, 13.3720], [38.1160, 13.3640]], 'y': 1943.0, 'y1': 1943.6, 'destroy': False, 'flames': 45, 'smoke': 9, 'src': ['S10'], 'conf': 'medium'}]}

# colori naturali (ordine del proprietario: niente arancio/giallo da cartone): tufo chiaro, coppi spenti
# colori dalla foto del proprietario (24/12): muri crema/ocra, cotto chiaro, terrazze piane; mare blu; monti di roccia e macchia
WALL = ['#d9c5a1', '#cdb28a', '#e2d7bd', '#c2a57d', '#e9e1cf', '#d0bfa3', '#be9a73', '#dcceaf', '#e5dcc8', '#cbb291']
ROOF = ['#ae7a5f', '#ba8a6c', '#a07059', '#c2997c', '#ae8872', '#b38165', '#a97a65', '#c6a68c']
FLAT = ['#cfc8bb', '#c2bbad', '#d9d2c4', '#b7aea2', '#cebda6', '#bc9d87']
STYLE = {'flood_water': '#2b7396', 'flood_rough': 0.06, 'wall_old': WALL, 'wall_new': WALL, 'low': WALL, 'mid': WALL, 'wall_anc': WALL[:5],
         'roof_old': ROOF, 'roof_new': ROOF, 'old_roof': ROOF, 'roof': ROOF, 'era_split': 1900,
         'roof_mix': {'flat_old': 0.18, 'flat_new': 0.75, 'flat': FLAT, 'shade': 0.1, 'patio': 0.15, 'patio_col': ['#8d8474', '#5f6e3f']},
         'water': '#1d5a80', 'water2': '#2b7b9c', 'water_coat': 0.5, 'water_glint': 0.12, 'tree': '#36522a', 'grass': '#5c7438',
         'urban': ['#d3c4a8', '#c9ba9e', '#d9ccb2', '#c4b497', '#cfc0a2', '#bdae92'], 'urban_dark': '#dbcfb8', 'street': '#cfc6b4',
         'hill': {'z0': 60.0, 'z1': 750.0, 'maquis': '#3c4a2c', 'rock': '#706a5f', 'n0': 0.55, 'n1': 0.8}, 'haze': [0.60, 0.72, 0.86]}
def harbour():   # moli e dighe moderni: terra visibile solo dal 1575
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    land = unary_union([Polygon(q['ext'], q['holes']) for q in json.load(open('data_palermo/land.json'))]).buffer(0)
    box = Polygon([xy(a, b) for a, b in [(38.1212, 13.3712), (38.1250, 13.3690), (38.1300, 13.3695), (38.1390, 13.3735), (38.1390, 13.3920), (38.1205, 13.3920)]])
    far = Polygon([xy(a, b) for a, b in [(38.1150, 13.3690), (38.1700, 13.3690), (38.1700, 13.4100), (38.1150, 13.4100)]])
    thin = land.difference(land.buffer(-70).buffer(72)).intersection(far)
    g = unary_union([land.intersection(box), thin])
    return [[ll(x, y) for x, y in list(q.simplify(3).exterior.coords)[:-1]] for q in getattr(g, 'geoms', [g]) if q.area > 400]
for i, r in enumerate(harbour(), 1):
    hist['water'].append({'name': f'Modern piers {i}', 'ring': r, 'from': 1575, 'to': 9999, 'c': 'field', 'src': ['S12'], 'conf': 'low'})
city = {'slug': 'palermo', 'name': 'Palermo', 'country': 'Italy', 'lat0': LAT0, 'lon0': LON0, 'radius_m': 10000, 'start_year': -734, 'end_year': 2026,
 'title': 'Palermo: A Port City That Buried Its Rivers | 2,700 Years in a 3D Timelapse', 'data_source': 'custom', 'data_dir': 'data_palermo', 'style_preset': 'mediterranean',
 'population': [[-734, 1000, 'rough estimate'], [-250, 15000, 'rough estimate'], [500, 10000, 'rough estimate'], [973, 150000, 'rough estimate'], [1150, 120000, 'rough estimate'],
                [1330, 51000, 'historical estimate'], [1480, 25000, 'rough estimate'], [1600, 100000, 'rough estimate'], [1798, 140000, 'rough estimate'],
                [1861, 199911, 'census'], [1901, 309566, 'census'], [1931, 379905, 'census'], [1951, 490692, 'census'], [1981, 701782, 'census'], [2001, 686722, 'census'], [2021, 635439, 'census']],
 'pop_src': ['S1'], 'data_reliable_from': 1919, 'style': STYLE,
 'dem_exag': 1.7,
 'look': {'sun_el': 38, 'exposure': -2.45, 'sky_tint': [0.93, 0.97, 1.06], 'sky_gain': 2.4,
          'sky_ramp': [[0.55, 0.68, 0.84], [0.07, 0.22, 0.62], [0.70, 0.80, 0.92], [0.36, 0.56, 0.86], [0.17, 0.40, 0.80]], 'field_colors': ['#77814a', '#8a8f55', '#9b955f', '#6d7a43', '#a59c6a']},
 'city_overrides': {'haze_k': 42000, 'haze_start': 3500, 'tree_scale': [2.4, 4.2], 'ships': 'cities/palermo/traffic.json',
                    'marina': [{'line': [[38.12105, 13.36860], [38.12105, 13.37060]], 'from': 1955}, {'line': [[38.12165, 13.36870], [38.12165, 13.37090]], 'from': 1965},
                               {'line': [[38.12045, 13.36900], [38.12045, 13.37070]], 'from': 1975}, {'line': [[38.12225, 13.36930], [38.12225, 13.37130]], 'from': 1985}]},
 'eras': [[-734, 'Phoenician Ziz', '#c9a24a'], [-254, 'Roman Panormus', '#a50f15'], [831, 'Arab Balarm', '#2f6b3a'], [1072, 'Norman kingdom', '#b5654a'],
          [1282, 'Aragon and Spain', '#a03a3a'], [1734, 'Bourbons', '#7cb06a'], [1861, 'Italy', '#c98a4a']],
 'polities': [{'y': y, 'name': n, 'flag_colors': f, **({'flag': k[0]} if k else {}), 'src': ['S1'], 'conf': 'medium'} for y, n, f, *k in [
   (-734, 'Phoenician and Punic city', ['#6b3a8a', '#c9a24a']), (-254, 'Roman Republic and Empire', ['#a50f15', '#d4af37']), (440, 'Vandals and Goths', ['#7a1f1f', '#d4af37']),
   (535, 'Byzantine Empire', ['#5b2a86', '#d4af37']), (831, 'Emirate of Sicily', ['#2f6b3a', '#ffffff']), (1072, 'Norman Sicily', ['#b22222', '#ffffff']),
   (1194, 'Hohenstaufen Kingdom', ['#111111', '#d4af37']), (1266, 'House of Anjou', ['#1f3f9e', '#d4af37']), (1282, 'Crown of Aragon', ['#fcdd09', '#da121a']),
   (1516, 'Spanish viceroys', ['#c60b1e', '#ffc400']), (1734, 'Bourbon kingdom', ['#f4f2ea', '#1f3f9e']), (1861, 'Kingdom of Italy', ['#008c45', '#f4f5f0', '#cd212a'], 'v3savoy'), (1946, 'Italy', ['#008c45', '#f4f5f0', '#cd212a'], 'v3')]]}
qa = {'accept': [{'check': 'nastri', 'reason': 'ritagli di strada ai bordi del taglio di via Roma (circa 160 m2)'}]}
story = {'version': 1, 'qa': qa, 'city': city, 'sources': sources, 'history': hist, 'landmarks': landmarks,
 'regia': {'preset': 'story_first', 'music': 'waking_monument', 'duration': 660, 'soste': soste, 'rmin': 0.5, 'rmax': 8.0, 'lm_recap': True,
           'orbit': {'deg_s': 2.0, 'el': 36, 'dem': True, 'terrain_z': True,
                     'horizon': {'from_year': -734, 'mm': 30, 'pitch': 9, 'el_city': 20, 'az': [75, 215], 'period': 130, 'ramp': 3.5,
                                 'c_path': [[-734, -550, -250], [800, -150, -100], [1600, 100, 0], [1860, -100, 300], [1930, -400, 900], [1970, -1000, 2000], [2026, -1100, 2100]],
                                 'h_path': [[-734, 1000], [800, 1500], [1600, 1800], [1860, 2200], [1930, 2700], [1970, 3300], [2026, 3600]], 'below': 4.0, 'pitch_max': 14},
                     'hero': [{'target': 'Zisa', 'titles': ['The Zisa, a summer palace (1175)'], 'd': 170, 'h': 75, 'sweep': 60, 'blend': 2.5, 'blend_out': 2.5, 'city': [0, 0]}],
                     'c_path': [[-734, -550, -250], [800, -150, -100], [1600, 100, 0], [1860, -100, 300], [1930, -400, 900], [1970, -1000, 2000], [2026, -1100, 2100]],
                     'alt_path': [[-734, 550], [800, 1100], [1600, 1600], [1860, 2100], [1930, 2900], [1970, 3700], [2026, 4000]]}},
 'montaggio': {'style': 'mattia', 'channel': 'Timelapse Cities', 'open': [], 'title': ['PALERMO', '734 BC TO NOW'], 'end': ['PALERMO · 2,700 YEARS', 'WHICH CITY NEXT?'],
   'label_years': True, 'cards': cards, 'events': [], 'recap': {'seconds': 20, 'text': '2,700 years between two vanished rivers'},
   'cta': 'Which city should grow next? Tell me in the comments',
   'sources_card': {'seconds': 8, 'max': 14, 'no_ai': 'NO AI: every frame is rendered from open data', 'items': [
       'Buildings, streets, parks: © OpenStreetMap contributors (ODbL)', 'Building periods: Comune di Palermo, street-number survey 2010 (CC BY 4.0)',
       'Terrain: Copernicus GLO-30', 'History: Wikipedia and local sources', 'Ancient city: approximate reconstruction']}, 'subscribe_t': 120}}
json.dump(story, open('cities/palermo/story.json', 'w'), indent=1, ensure_ascii=False)
print('cards', len(cards), 'human', sum(1 for x in cards if x.get('kind')), 'to verify', sum(1 for x in cards if x['src'] == ['S12']))
