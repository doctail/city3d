# Genera cities/toulouse/story.json. Le modifiche si fanno QUI, poi: python cities/toulouse/tools/make_story.py [raw_toulouse/osm]
import json, math, sys
LAT0, LON0 = 43.6045, 1.4440
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
RAW = sys.argv[1] if len(sys.argv) > 1 else '/workspace/raw_toulouse/osm'
def xy(la, lo): return ((lo - LON0) * KX, (la - LAT0) * KY)
def ll(x, y): return [round(LAT0 + y / KY, 5), round(LON0 + x / KX, 5)]
def u(url, t): return {'url': url, 'title': t}
sources = {
 'WH': u('https://fr.wikipedia.org/wiki/Histoire_de_Toulouse', 'Histoire de Toulouse'),
 'LAR': u('https://www.larousse.fr/encyclopedie/ville/wd/147167', 'Larousse, Toulouse'),
 'MET': u('https://metropole.toulouse.fr/sortir/patrimoine/histoire-de-toulouse', 'Toulouse Metropole, history'),
 'GOLD': u('https://en.wikipedia.org/wiki/Gold_of_Tolosa', 'Gold of Tolosa'),
 'REM': u('https://fr.wikipedia.org/wiki/Remparts_de_Toulouse', 'Remparts de Toulouse'),
 'BRI': u('https://www.toulouse-brique.com/antiquite.html', 'Toulouse et la brique'),
 'TAUR': u('https://www.wikipedia.org/wiki/Notre-Dame_du_Taur', 'Notre-Dame du Taur'),
 'SER': u('https://en.wikipedia.org/wiki/Basilica_of_Saint-Sernin,_Toulouse', 'Basilica of Saint-Sernin'),
 'HER': u('https://www.herodote.net/25_juin_1218-evenement-12180625.php', 'Herodote, 25 June 1218'),
 'TL': u('https://en.wikipedia.org/wiki/Timeline_of_Toulouse', 'Timeline of Toulouse'),
 'JAC': u('https://en.wikipedia.org/wiki/Church_of_the_Jacobins', 'Church of the Jacobins'),
 'ISA': u('https://en.wikipedia.org/wiki/Cl%C3%A9mence_Isaure', 'Clemence Isaure'),
 'CAP': u('https://en.wikipedia.org/wiki/Capitole_de_Toulouse', 'Capitole de Toulouse'),
 'CAL': u('https://fr.wikipedia.org/wiki/Affaire_Calas', 'Affaire Calas'),
 'BRN': u('https://en.wikipedia.org/wiki/Brienne_Canal', 'Brienne Canal'),
 'INS': u('https://www.insee.fr/fr/statistiques/4218308', 'INSEE'),
 'CRU': u('https://metropole.toulouse.fr/sites/toulouse-fr/files/2024-11/presentation_150_crue13_10_24_v2.pdf', '1875 flood, Toulouse Metropole'),
 'VIO': u('https://www.toulouse-tourisme.com/les-specialites-culinaires-de-toulouse/', 'Toulouse specialities'),
 'ST': u('https://www.wikipedia.com/wiki/Stade_Toulouse', 'Stade Toulousain'),
 'LAT': u('https://en.wikipedia.org/wiki/Pierre-Georges_Lat%C3%A9co%C3%A8re', 'Latecoere'),
 'ESP': u('https://archives.toulouse.fr/documents/10184/544182/Panneau_7.pdf', 'Spanish exile, Archives de Toulouse'),
 'BOM': u('https://archives.toulouse.fr/bombardements-de-toulouse/', 'Archives de Toulouse, 1944 raids'),
 'AER': u('https://www.toulouse-tourisme.com/a-voir-a-faire/capitale-aerospatiale/pourquoi-toulouse-est-la-capitale-mondiale-de-laeronautique/', 'Aerospace capital'),
 'MIR': u('https://cnes.fr/geoimage/toulouse-une-ville-pleine-revolution-urbaine', 'CNES, urban growth'),
 'AZF': u('https://archives.toulouse.fr/explosion-de-lusine-azf/', 'Archives de Toulouse, AZF'),
 'GAR': u('https://wikipedia.com/wiki/Toulouse-Matabiau', 'Toulouse-Matabiau station'),
 'OSM': u('https://www.openstreetmap.org/copyright', 'OpenStreetMap contributors'),
 'BDNB': u('https://bdnb.io', 'BDNB open building database'),
}
def area(la, lo, r): return f'area:[{la},{lo},{r}]'
ROM = [[43.6042, 1.4398], [43.6052, 1.4432], [43.6045, 1.4478], [43.6010, 1.4508], [43.5972, 1.4498], [43.5935, 1.4462], [43.5942, 1.4425], [43.5978, 1.4408]]
BOURG = [[43.6042, 1.4398], [43.6072, 1.4375], [43.6102, 1.4400], [43.6105, 1.4448], [43.6080, 1.4462], [43.6052, 1.4432]]
CYP = [[43.6010, 1.4335], [43.6005, 1.4368], [43.5968, 1.4375], [43.5945, 1.4350], [43.5958, 1.4305], [43.5990, 1.4300]]
NOW = area(43.6010, 1.4440, 450); CAPI = area(43.6044, 1.4443, 250); SER = area(43.6084, 1.4420, 250); PN = area(43.5992, 1.4385, 300)
AIR = area(43.6290, 1.3700, 900); MON = area(43.5730, 1.4830, 600); STA = area(43.6113, 1.4537, 350); CYPA = area(43.5980, 1.4330, 400)

C = []   # (anno, titolo, riga1, riga2, kind, src, bersaglio, capitolo)
def c(y, t, a, b, s, tg=NOW, kind=None, ch=None, conf='medium'): C.append((y, t, a, b, kind, s, tg, ch, conf))
c(-10, 'A city on the plain', 'The Volcae Tectosages held a hill 9 km to the south.', 'Roman Tolosa grows down here, on the Garonne.', 'LAR', ch='Roman Tolosa')
c(2, 'The cursed gold', '"He has the gold of Toulouse": a Roman saying', 'for treasure that brings ruin.', 'GOLD', kind='legend')
c(30, 'Three kilometres of wall', 'A Roman brick rampart rings the city, more for prestige than war.', '', 'REM')
c(60, "Queen Pedauque's aqueduct", 'Legend gave the arches in Saint-Cyprien to a queen.', 'They carried Roman water.', 'BRI', CYPA, 'legend')
c(85, 'Palladia Tolosa', 'Emperor Domitian puts the city under Pallas Athena.', '', 'MET', CAPI)
c(110, 'Games at Purpan', 'An amphitheatre and baths stand west of the city.', '', 'MET', area(43.6150, 1.3960, 500))
c(250, 'The bishop and the bull', 'Saturninus, tied to a bull, is dragged through the streets.', 'Rue du Taur remembers him.', 'TAUR', SER, 'legend')
c(418, 'Capital of the Visigoths', 'For nearly a century, a kingdom is ruled from here.', '', 'MET', NOW, ch='Visigoths and Counts')
c(507, 'Clovis wins at Vouille', 'The Visigoths lose Toulouse and move on to Spain.', '', 'MET')
c(721, 'The siege is broken', 'Duke Eudes of Aquitaine routs the army of al-Samh.', '', 'LAR')
c(1080, 'Saint-Sernin begins', 'A vast brick church for pilgrims on the road to Santiago.', '', 'SER', 'Saint-Sernin')
c(1096, 'A pope at the altar', 'Urban II consecrates the new church.', '', 'SER', SER)
c(1180, 'Shares in a watermill', 'The Bazacle mills are run by partners who own shares.', '', 'TL', area(43.6055, 1.4320, 200), 'food', conf='low')
c(1190, 'The Capitouls', 'The city council moves into its own house: the Capitole.', '', 'MET', CAPI, ch='Crusade and Capitouls')
c(1218, 'A stone thrown by women', 'Simon de Montfort besieges Toulouse. A catapult worked by', 'women kills him, says the chronicle.', 'HER', area(43.5940, 1.4450, 300), 'people')
c(1229, 'Peace and a university', 'The treaty of 1229 also founds the university.', '', 'MET', SER)
c(1230, 'The Jacobins', "The Dominicans' mother church rises in brick.", '', 'JAC', area(43.60375, 1.44035, 180))
c(1324, 'Seven poets', 'Seven troubadours hold a poetry contest.', 'The Floral Games still exist.', 'ISA', CAPI, 'tradition')
c(1369, 'A saint comes to rest', 'The relics of Thomas Aquinas arrive at the Jacobins.', '', 'JAC', area(43.60375, 1.44035, 180), 'people')
c(1443, 'A Parliament of its own', 'The first royal high court outside Paris is confirmed.', '', 'MET', area(43.5940, 1.4450, 300))
c(1463, 'The great fire', 'A blaze starts in a bakery. Two thirds of the city burn.', '', 'MET', NOW, ch='Woad and brick', conf='high')
c(1500, 'The woman who never was?', 'Clemence Isaure, patron of the poets.', 'Historians doubt she existed.', 'ISA', CAPI, 'legend')
c(1544, 'A bridge begins', 'The Pont-Neuf will take 88 years to finish.', '', 'TL', PN)
c(1556, 'Blue gold', 'Woad, a blue dye plant, pays for palaces', 'like that of the merchant Pierre Assezat.', 'TL', 'Hotel d\'Assezat', 'people')
c(1562, 'War in the streets', 'Catholics and Protestants fight inside the city.', '', 'TL', CAPI)
c(1619, 'Burned for his ideas', 'The philosopher Vanini is executed for impiety.', '', 'TL', area(43.5940, 1.4455, 250), 'people')
c(1629, 'The plague', 'Plague returns again and again. Thousands die.', '', 'TL', CYPA, 'people', conf='low')
c(1632, 'A duke beheaded', 'Montmorency, who rose against Richelieu, dies at the Capitole.', '', 'CAP', CAPI, 'people', conf='high')
c(1681, 'The Canal of Two Seas', 'Riquet\'s canal links Toulouse to the Mediterranean.', '', 'TL', area(43.6115, 1.4530, 500), ch='Canals and Revolution', conf='high')
c(1750, 'A new face for the Capitole', 'The long pink and white facade goes up.', '', 'CAP', 'Capitole')
c(1762, 'The Calas affair', 'A Protestant is executed on false grounds.', 'Voltaire fights to clear his name.', 'CAL', CAPI, 'people', conf='high')
c(1776, 'Canal de Brienne', 'A short canal feeds the waterways from the Garonne.', '', 'BRN', area(43.6075, 1.4280, 350))
c(1800, 'About 50,000 people', 'A city of brick after the Revolution.', '', 'INS', NOW)
c(1814, 'The last battle', 'Wellington and Soult clash on 10 April,', 'days after Napoleon gave up.', 'TL', area(43.6156, 1.4637, 500))
c(1850, 'The violet', 'Story goes: a soldier brought it home from Parma.', 'Now the city\'s flower.', 'VIO', area(43.6400, 1.4400, 600), 'legend')
c(1856, 'The railway arrives', 'Trains link Toulouse to Bordeaux and the sea.', '', 'GAR', STA, ch='Rails, flood, wings', conf='high')
c(1875, 'The Garonne rises', 'Saint-Cyprien is swept away: 209 dead,', '1,140 houses destroyed.', 'CRU', CYPA, conf='high')
c(1907, 'Red and black', 'Stade Toulousain is born. It will become rugby royalty.', '', 'ST', area(43.6100, 1.4200, 500), 'sport', conf='high')
c(1917, 'Planes at Montaudran', 'Latecoere builds aircraft on the edge of town.', '', 'LAT', MON)
c(1927, 'Mail across the desert', 'Aeropostale pilots, Saint-Exupery among them,', 'fly from here toward Africa.', 'AER', MON, 'people')
c(1939, 'Exiles from Spain', 'Republican refugees arrive. Many stay for good.', '', 'ESP', CAPI, 'people')
c(1944, 'Bombs on the factories', 'Allied raids in April and May hit the aircraft works.', '', 'BOM', MON, conf='high')
c(1955, 'The Caravelle', 'The first jet built for short routes takes off here.', '', 'AER', AIR, ch='Aerospace city', conf='high')
c(1961, 'Le Mirail', 'A whole new district is planned for a booming city.', '', 'MIR', area(43.5750, 1.4000, 900))
c(1969, 'Concorde', 'The supersonic airliner makes its first flight from Toulouse.', '', 'AER', AIR, conf='high')
c(1972, 'Airbus', 'The A300 takes shape at Blagnac.', 'Europe\'s answer to American giants.', 'AER', AIR)
c(1993, 'The metro opens', 'Driverless trains run under the pink city.', '', 'LAR', CAPI)
c(2001, 'AZF', 'A fertilizer plant explodes on 21 September:', 'around 30 dead, thousands injured.', 'AZF', area(43.5665, 1.4290, 500), conf='high')
c(2022, 'Cassoulet defenders', 'Toulouse gets its own cassoulet brotherhood,', 'to rival Carcassonne and Castelnaudary.', 'VIO', CAPI, 'food')
c(170, 'A city of brick', 'Good stone is far away, river clay is everywhere.', 'Toulouse learns to build in brick.', 'BRI', NOW, 'tradition', conf='low')
c(325, "A poet's school days", 'The Latin poet Ausonius studies here', 'with his uncle, a teacher of rhetoric.', 'WH', CAPI, 'people')
c(360, 'A tomb that draws crowds', 'The first bishop rests where Saint-Sernin now stands.', '', 'MET', SER)
c(405, 'The bishop who held the gates', 'Exuperius is remembered for defending the city.', '', 'WH', NOW, 'people')
c(450, 'The golden church', 'Gold mosaics give the Daurade, "the golden", its name.', '', 'MET', area(43.6012, 1.4398, 150), 'legend')
c(476, 'King Euric', 'The Visigoth kingdom declares itself fully independent.', '', 'WH', NOW, 'people')
c(500, 'Laws for a kingdom', "Alaric II has Roman law gathered in one book: his Breviary.", '', 'WH', CAPI)
c(630, 'A capital again', "Charibert, a king's brother, rules Aquitaine from here.", '', 'WH', NOW, 'people')
c(844, 'A king at the walls', 'Charles the Bald besieges Toulouse.', '', 'WH', area(43.5940, 1.4450, 300))
c(848, 'Vikings up the river', 'Norman raiders come up the Garonne and take the city.', '', 'WH', PN, conf='low')
c(852, 'The house of Toulouse', 'Count Raymond I founds a line that will rule for centuries.', '', 'WH', CAPI, 'people')
c(1105, 'A count who went east', 'Raymond IV leaves on crusade and never comes home.', '', 'WH', SER, 'people')
c(1271, 'Now part of France', 'The last heirs die and the county passes to the crown.', '', 'WH', CAPI)
c(585, 'A bishop says no', 'Bishop Magnulf refuses to back a pretender to the throne', 'and is thrown out of his own city.', 'WH', SER, 'people', conf='low')
c(778, 'A kingdom of Aquitaine', 'Charlemagne creates it. Toulouse gets its counts.', '', 'WH', CAPI)
c(804, 'The count turns monk', 'William of Gellone leaves power and founds an abbey.', 'Epic songs make him a hero.', 'WH', CAPI, 'legend')
c(924, 'Counts of Toulouse', 'Their lands will stretch from here toward the Rhone.', '', 'WH', CAPI, conf='low')
c(979, 'Taillefer', 'Count William III begins one of the longest reigns in the city.', '', 'WH', CAPI, 'people', conf='low')
c(1030, 'A wedding that pays', "Marriage to Emma of Provence enlarges the count's lands.", '', 'WH', CAPI, 'people', conf='low')
c(1126, 'The road to Santiago', 'Pilgrims stop here on the long walk to Spain.', '', 'MET', SER, 'tradition')
c(1337, 'The palm tree', 'One column opens into a fan of 22 ribs.', 'Look up inside the Jacobins.', 'JAC', area(43.60375, 1.44035, 180))
c(1270, 'The tower grows', 'Two new storeys rise on the Saint-Sernin bell tower.', '', 'SER', SER)
c(1478, 'A stone spire', 'Saint-Sernin gets the spire that crowns it today.', '', 'SER', SER)
C.sort(key=lambda r: r[0])
cards = []
for y, t, a, b, kind, s, tg, ch, conf in C:
    d = {'y': y, 'title': t, 'lines': [a] + ([b] if b else []), 'hold_s': 5, 'src': [s], 'conf': conf, 'target': tg, 'shot': 'medium'}
    if kind: d['kind'] = kind
    if ch: d['chapter'] = ch
    cards.append(d)

def lm(name, kind, at, y0, y1, s, fp='none', **p):
    p.setdefault('roof_c', '#c19481')
    return {'name': name, 'kind': kind, 'at': at, 'footprint': fp, 'params': p, 'phases': [{'y': y0, 'y1': y1}], 'label': True, 'src': [s], 'conf': 'medium'}
BR = '#d5a797'; BR2 = '#ca9a8a'   # mattone rosato spento (mai arancio)
landmarks = [
 lm('Saint-Sernin', 'cathedral', [43.60838, 1.44197], 1080, 1120, 'SER', l=115, w=64, nave_h=22, aisle_h=14, crossing='none', facade_towers=0, facade_proud=0.8, ang=8, c=BR),
 lm('Saint-Sernin tower', 'bell_tower', [43.60840, 1.44225], 1100, 1120, 'SER', plan='octagon', style='gothic', w=13, h=65, c=BR, cornice_c=BR),
 lm('Jacobins', 'church', [43.60375, 1.44035], 1230, 1335, 'JAC', l=80, w=22, nave_h=30, facade_towers=0, facade_proud=0.8, ang=0, c=BR2),
 lm('Jacobins tower', 'bell_tower', [43.60391, 1.44055], 1294, 1299, 'JAC', plan='octagon', style='gothic', w=9, h=45, c=BR2, cornice_c=BR2),
 lm('Cathedral', 'cathedral', [43.60000, 1.45070], 1272, 1310, 'TL', l=100, w=40, nave_h=28, tower_h=45, facade_proud=0.8, ang=5, c=BR),
 lm('Hotel d\'Assezat', 'palace_courtyard', [43.60038, 1.44188], 1555, 1562, 'TL', l=40, w=35, h=18, ang=10, c=BR),
 lm('Capitole', 'toulouse_capitole', [43.60450, 1.44455], 1750, 1760, 'CAP', l=128, w=70, h=18, ang=277, c=BR, clear_fine=True),
 lm('La Grave dome', 'church_dome', [43.60081, 1.43298], 1758, 1845, 'TL', size=34, c=BR, dome_c='#5f8f7c'),
 lm('Matabiau station', 'station', [43.61140, 1.45360], 1903, 1905, 'GAR', l=110, w=50, h=16, ang=80),
]
def sosta(y, cap, tg, s, shot='medium', fx='bell', dur=6, weight=7, lm0=None):
    d = {'y0': y, 'y1': y + 0.6, 'dur': dur, 'caption': cap, 'target': tg, 'shot': shot, 'fx': fx, 'src': [s], 'conf': 'medium', 'weight': weight}
    if lm0: d['lm_y0'] = d['lm_y1'] = lm0
    return d
soste = [
 sosta(45, 'Roman Tolosa (1st century)', NOW, 'REM', fx='hammer'),
 sosta(1125, 'Saint-Sernin (1096)', 'Saint-Sernin', 'SER', lm0=1125, weight='max'),
 sosta(1336, 'The Jacobins (14th century)', 'Jacobins', 'JAC', lm0=1336),
 sosta(1463.4, 'The great fire (1463)', NOW, 'MET', shot='wide', fx='fire'),
 sosta(1633, 'The Pont-Neuf (1632)', PN, 'TL', fx='water'),
 sosta(1761, 'The Capitole (1750)', 'Capitole', 'CAP', fx='crowd', lm0=1761, weight='max'),
 sosta(1875.5, 'The flood (1875)', CYPA, 'CRU', fx='water'),
 sosta(1906, 'Matabiau station (1905)', 'Matabiau station', 'GAR', fx='crowd', lm0=1906),
 sosta(1969.2, 'Where Concorde flew (1969)', AIR, 'AER', shot='wide', fx='crowd'),
]
def ring_fire(la, lo, r): return [ll(xy(la, lo)[0] + r * math.cos(a), xy(la, lo)[1] + r * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]]
# acque: i canali prima dello scavo sono terra; ponti da OSM
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
W = json.load(open(f'{RAW}/water_raw.json')); R = json.load(open(f'{RAW}/roads_raw.json'))
water = []
for nm, built, s, conf in (('Canal du Midi', 1670, 'TL', 'medium'), ('Canal de Brienne', 1774, 'BRN', 'high'), ('Canal Latéral à la Garonne', 1856, 'OSM', 'low')):
    g = unary_union([LineString([xy(p[1], p[0]) for p in w['line']]).buffer(13, cap_style=2) for w in W if w.get('n') == nm and 'line' in w])
    g = g.intersection(Point(0, 0).buffer(9000))
    for i, q in enumerate(getattr(g, 'geoms', [g]), 1):
        q = q.simplify(3)
        water.append({'name': f'{nm} before digging {i}', 'ring': [ll(x, y) for x, y in list(q.exterior.coords)[:-1]], 'from': -9999, 'to': built, 'c': 'field', 'src': [s], 'conf': conf})
def bridge(nm, y, s, w, label, conf='low'):
    pts = [p for r in R if r.get('br') and r.get('n') == nm for p in r['g']]
    a, b = max(((p, q) for p in pts for q in pts), key=lambda pq: math.dist(xy(pq[0][1], pq[0][0]), xy(pq[1][1], pq[1][0])))
    return {'name': label, 'line': [[a[1], a[0]], [b[1], b[0]]], 'w': w, 'y': y, 'd': None, 'src': [s], 'conf': conf}
bridges = [bridge('Pont Neuf', 1632, 'TL', 18, 'Pont-Neuf', 'high'), bridge('Pont Saint-Michel', 1844, 'OSM', 14, 'Pont Saint-Michel'),
           bridge('Pont Saint-Pierre', 1852, 'OSM', 9, 'Pont Saint-Pierre'), bridge('Pont des Catalans', 1908, 'OSM', 14, 'Pont des Catalans')]
hist = {
 'zones': [
  {'name': 'First Tolosa', 'ring': [[43.6000 + (a - 43.6000) * 0.55, 1.4440 + (b - 1.4440) * 0.55] for a, b in ROM], 'born': [-10, -10], 'seed': None, 'era_height': [[0, 4, 7], [800, 6, 10], [1400, 8, 14]], 'src': ['REM'], 'conf': 'low'},
  {'name': 'Roman city', 'ring': ROM, 'born': [10, 150], 'seed': [43.6000, 1.4440], 'era_height': [[0, 4, 7], [800, 6, 10], [1400, 8, 14]], 'src': ['REM'], 'conf': 'low'},
  {'name': 'Bourg Saint-Sernin', 'ring': BOURG, 'born': [400, 1200], 'seed': [43.6050, 1.4420], 'era_height': [[400, 4, 8], [1200, 7, 12]], 'src': ['REM'], 'conf': 'low'},
  {'name': 'Saint-Cyprien', 'ring': CYP, 'born': [1100, 1400], 'seed': [43.5992, 1.4370], 'era_height': [5, 10], 'src': ['MET'], 'conf': 'low'}],
 'walls': [
  {'name': 'Roman wall', 'ring': ROM, 'built': [10, 40], 'demolished': 1229, 'height': 9, 'width': 3, 'towers_every_m': 70, 'color': '#c4a08f', 'tower_color': '#b59080', 'src': ['REM'], 'conf': 'low'},
  {'name': 'Medieval wall with the bourg', 'ring': BOURG[:5] + ROM[2:] , 'built': [1250, 1350], 'demolished': 1830, 'height': 10, 'width': 3.5, 'towers_every_m': 80, 'color': '#c4a08f', 'tower_color': '#b59080', 'src': ['REM'], 'conf': 'low'}],
 'gutting': [], 'lost': [], 'bridges': bridges, 'water': water,
 'floods': [{'name': 'Flood of 1875', 'ring': CYP, 'y': 1875.4, 'y1': 1875.55, 'depth': 2.0, 'src': ['CRU'], 'conf': 'medium'}],
 'fires': [
  {'name': 'Great fire of 1463', 'ring': ring_fire(43.6020, 1.4445, 500), 'y': 1463.35, 'y1': 1463.45, 'destroy': False, 'flames': 45, 'smoke': 9, 'src': ['MET'], 'conf': 'medium'},
  {'name': 'Raids of 1944', 'ring': ring_fire(43.5730, 1.4830, 400), 'y': 1944.25, 'y1': 1944.4, 'destroy': False, 'flames': 30, 'smoke': 7, 'src': ['BOM'], 'conf': 'medium'},
  {'name': 'AZF', 'ring': ring_fire(43.5665, 1.4290, 200), 'y': 2001.72, 'y1': 2001.8, 'destroy': False, 'flames': 20, 'smoke': 10, 'src': ['AZF'], 'conf': 'high'}]}
# colori naturali (mai arancio/giallo saturi): mattone rosato spento, coppi spenti
WALL = ['#c9998a', '#d0a595', '#bd8d7d', '#d6ad9c', '#c39282', '#dcbbaa', '#e6d8cc', '#cb9d8c', '#b98a7b', '#eadfd4']
ROOF = ['#c2917c', '#cc9c86', '#b48470', '#d2a591', '#bb8c78', '#c49582', '#a98174', '#d6ae9a']
FLAT = ['#cfc8bb', '#c2bbad', '#d9d2c4', '#b7aea2', '#c4b3a6', '#a9998c']
STYLE = {'flood_water': '#7a7058', 'flood_rough': 0.12, 'wall_old': WALL, 'wall_new': WALL, 'low': WALL, 'mid': WALL, 'wall_anc': WALL[:5],
         'roof_old': ROOF, 'roof_new': ROOF, 'old_roof': ROOF, 'roof': ROOF, 'era_split': 1945, 'no_windows_before': 1850,
         'roof_mix': {'flat_old': 0.1, 'flat_new': 0.6, 'flat': FLAT, 'shade': 0.1, 'patio': 0.1, 'patio_col': ['#8d8474', '#5f6e3f']},
         'water': '#3d6e78', 'water2': '#578a93', 'water_coat': 0.5, 'water_glint': 0.12, 'tree': '#3a5230', 'grass': '#62743f',
         'urban': ['#cdbfae', '#c3b4a3', '#d3c6b5', '#bfae9e', '#c9b9a8', '#b8a899'], 'urban_dark': '#d2c6b8', 'street': '#c8bfb2',
         'haze': [0.62, 0.72, 0.84]}
CP = [[-10, 0, -350], [1100, -100, 0], [1700, -100, 0], [1860, 100, 0], [1930, 0, -300], [1975, -900, 0], [2026, -900, 0]]
city = {'slug': 'toulouse', 'name': 'Toulouse', 'country': 'France', 'lat0': LAT0, 'lon0': LON0, 'radius_m': 9000, 'start_year': -10, 'end_year': 2026,
 'title': 'Toulouse: The Pink Brick City That Learned to Fly | 2,000 Years in a 3D Timelapse', 'data_source': 'custom', 'data_dir': 'data_toulouse', 'style_preset': 'mediterranean',
 'population': [[-10, 10000, 'rough estimate'], [1335, 35000, 'rough estimate'], [1695, 43000, 'historical estimate'], [1790, 64000, 'historical estimate'],
                [1800, 50171, 'census'], [1841, 90368, 'census'], [1856, 103144, 'census'], [2023, 514819, 'census']],
 'pop_src': ['INS'], 'data_reliable_from': 1919, 'style': STYLE, 'dem_exag': 1.6,
 'look': {'sun_el': 38, 'exposure': -2.55, 'sun_color': [1.0, 0.96, 0.92], 'sky_tint': [0.93, 0.97, 1.06], 'sky_gain': 2.4,
          'sky_ramp': [[0.55, 0.68, 0.84], [0.07, 0.22, 0.62], [0.70, 0.80, 0.92], [0.36, 0.56, 0.86], [0.17, 0.40, 0.80]], 'field_colors': ['#6f7a58', '#7d8463', '#888a6c', '#657052', '#908d74']},
 'city_overrides': {'haze_k': 42000, 'haze_start': 3500, 'tree_scale': [2.4, 4.2]},
 'eras': [[-10, 'Roman Tolosa', '#a50f15'], [418, 'Visigoths', '#7a5a9a'], [507, 'Franks and Counts', '#b5654a'], [1271, 'Kingdom of France', '#2f55a0'], [1792, 'Republic', '#c98a4a']],
 'polities': [{'y': y, 'name': n, 'flag_colors': f, 'flag': 'v3' if n == 'French Republic' else 'none', 'src': ['LAR'], 'conf': 'medium'} for y, n, f in [
   (-10, 'Roman Empire', ['#a50f15', '#d4af37']), (418, 'Visigothic Kingdom', ['#7a1f1f', '#d4af37']), (507, 'Frankish rule', ['#2f55a0', '#d4af37']),
   (900, 'County of Toulouse', ['#b22222', '#f2c230']), (1271, 'Kingdom of France', ['#1f3f9e', '#d4af37']), (1792, 'French Republic', ['#0055a4', '#ffffff', '#ef4135'])]]}
story = {'version': 1, 'city': city, 'sources': sources, 'history': hist, 'landmarks': landmarks,
 'regia': {'preset': 'story_first', 'music': 'waking_monument', 'duration': 540, 'soste': soste, 'rmin': 0.5, 'rmax': 8.0, 'lm_recap': True,
           'orbit': {'deg_s': 2.5, 'el': 36, 'spin': {'until_t': 143, 'deg_s': 4.0, 'ramp': 14}, 'early': {'until_t': 135, 'deg_s': 2.5, 'pan': 0.6, 'pull': 0.2}, 'alt_pull': True, 'dem': True, 'terrain_z': True, 'c_path': CP,
                     'alt_path': [[-10, 600], [1100, 900], [1700, 1300], [1860, 1900], [1930, 2600], [1975, 3600], [2026, 4000]]}},
 'montaggio': {'style': 'mattia', 'channel': 'Timelapse Cities', 'open': [], 'title': ['TOULOUSE', '10 BC TO NOW'], 'end': ['TOULOUSE · 2,000 YEARS', 'WHICH CITY NEXT?'], 'label_years': True, 'cards': cards}}
for L_ in landmarks:
    if L_['name'].endswith(' tower'): L_['label'] = False
    if L_['name'] == 'Saint-Sernin tower':   # piani romanici XII sec., gotici 1260-1280, guglia 1478
        L_['phases'] = [{'y': 1100, 'y1': 1120}, {'y': 1260, 'y1': 1280, 'groups': ['belfry', 'roof']}, {'y': 1478, 'y1': 1479, 'groups': ['spire']}]
json.dump(story, open('cities/toulouse/story.json', 'w'), indent=1, ensure_ascii=False)
print('cards', len(cards), 'human', sum(1 for d in cards if d.get('kind')), 'soste', len(soste), 'water', len(water))
