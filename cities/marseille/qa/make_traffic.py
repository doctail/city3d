"""Genera cities/marseille/traffic.json (navi decorative per epoca). Corsie in metri locali (x est, y nord da lat0/lon0), convertite in lat/lon."""
import json, math
LAT0, LON0 = 43.2953, 5.3745
KX = math.cos(math.radians(LAT0)) * 111320.0; KY = 110540.0
def ll(pts): return [[round(LAT0 + y / KY, 5), round(LON0 + x / KX, 5)] for x, y in pts]
lanes = {
  'vieux_port': {'line': ll([(-940, -118), (-860, -100), (-700, -95), (-400, -60), (-250, -50)]), 'width': 60},
  'approach':   {'line': ll([(-5200, -250), (-3800, -50), (-2700, 0), (-1900, 40), (-1300, 20), (-1180, 0), (-1140, -40), (-1100, -80), (-1020, -100), (-940, -118)]), 'width': 300},
  'roadstead':  {'line': ll([(-2900, -350), (-2600, 500), (-2450, 1400), (-2300, 2300), (-2500, 3300)]), 'width': 450},
  'port_inner': {'line': ll([(-2300, 3800), (-2100, 3600), (-1950, 3400), (-1850, 3250), (-1750, 3000), (-1700, 2900), (-1650, 2800), (-1600, 2700), (-1550, 2600), (-1500, 2500)]), 'width': 80, 'from': 1853},
  'offshore':   {'line': ll([(-4800, 3800), (-3600, 2600), (-3100, 1400), (-3000, 300), (-3200, -600)]), 'width': 500},
  'if_ferry':   {'line': ll([(-940, -118), (-1020, -100), (-1100, -80), (-1140, -40), (-1180, 0), (-1300, 20), (-1900, 40), (-2300, -200), (-3000, -900), (-3480, -1540)]), 'width': 60},
}
def d(*p): return [list(map(float, q)) for q in p]
classes = {
 # 600-100 BC: pentekonters and triremes (Phocaean Massalia, Greek) [conf: low, decorative]
 'greek':        {'model': 'oared', 'lanes': ['vieux_port', 'roadstead', 'approach'], 'len': [40, 52], 'speed': [1.2, 2.5], 'mode': 'pingpong',
                  'density': d((-601, 0), (-600, 2), (-500, 4), (-400, 6), (-300, 7), (-200, 5), (-110, 2), (-60, 0))},
 # 100 BC-400: Roman galleys and cargo ships (onerariae)
 'roman_galley': {'model': 'oared', 'lanes': ['vieux_port', 'roadstead', 'approach'], 'len': [44, 58], 'speed': [1.5, 2.8], 'mode': 'pingpong',
                  'density': d((-120, 0), (-80, 2), (0, 5), (100, 6), (250, 4), (400, 2), (600, 1), (800, 1), (950, 1), (1000, 0))},
 'roman_cargo':  {'model': 'roundship', 'lanes': ['approach', 'roadstead', 'vieux_port'], 'len': [42, 60], 'speed': [1.0, 2.2],
                  'density': d((-120, 0), (-50, 3), (100, 6), (250, 5), (400, 3), (600, 2), (800, 2), (1000, 3), (1100, 1), (1150, 0))},
 # 400-1500: medieval round ships, cogs, galleys
 'cog':          {'model': 'cog', 'lanes': ['approach', 'roadstead', 'vieux_port'], 'len': [42, 56], 'speed': [0.9, 2.0],
                  'density': d((900, 0), (1100, 2), (1250, 5), (1350, 6), (1450, 7), (1550, 6), (1650, 3), (1700, 0))},
 'med_galley':   {'model': 'galley', 'lanes': ['vieux_port', 'roadstead', 'approach'], 'len': [44, 54], 'speed': [1.6, 2.8], 'mode': 'pingpong',
                  'density': d((1150, 0), (1250, 2), (1400, 4), (1500, 5), (1530, 4), (1560, 0))},
 # 1500-1748: the King's galleys, Marseille arsenal port of galleys (Corps des galeres abolished 1748)
 'king_galley':  {'model': 'galley', 'lanes': ['vieux_port', 'roadstead', 'vieux_port'], 'len': [46, 58], 'speed': [1.4, 2.6], 'mode': 'pingpong',
                  'density': d((1500, 0), (1530, 5), (1600, 8), (1660, 14), (1700, 16), (1740, 10), (1748, 6), (1752, 0))},
 # 1700-1850 (tail to 1930): square-rigged sailing ships
 'sail':         {'model': 'sail', 'lanes': ['approach', 'roadstead', 'vieux_port'], 'len': [48, 72], 'speed': [1.5, 3.5],
                  'density': d((1680, 0), (1700, 3), (1750, 8), (1800, 12), (1850, 16), (1890, 9), (1915, 3), (1935, 0))},
 # 1830-1950: steamers and steamships
 'steam':        {'model': 'steam', 'lanes': ['approach', 'roadstead', 'port_inner', 'roadstead', 'offshore'], 'len': [60, 95], 'speed': [4, 8], 'mode': 'pingpong',
                  'density': d((1825, 0), (1850, 2), (1880, 10), (1910, 16), (1935, 14), (1950, 6), (1975, 0))},
 'tug':          {'model': 'tug', 'lanes': ['port_inner', 'vieux_port'], 'len': [40, 46], 'speed': [3, 5],
                  'density': d((1855, 0), (1890, 3), (1930, 5), (1980, 5), (2025, 4))},
 # 1950-today: ferries, cargo ships, cruise ships
 'ferry':        {'model': 'ferry', 'lanes': ['if_ferry', 'if_ferry', 'roadstead'], 'len': [45, 70], 'speed': [5, 7], 'mode': 'pingpong',
                  'density': d((1948, 0), (1965, 2), (1990, 3), (2025, 4))},
 'cargo':        {'model': 'cargo', 'lanes': ['roadstead', 'offshore'], 'len': [120, 220], 'speed': [5, 9],
                  'density': d((1948, 0), (1970, 3), (2000, 6), (2025, 8))},
 'cruise':       {'model': 'cruise', 'lanes': ['offshore', 'roadstead'], 'len': [160, 240], 'speed': [4, 7],
                  'density': d((1958, 0), (1985, 1), (2005, 3), (2025, 4))},
}
note = ("Traffic is DECORATION (not a historical source): lanes, counts and speeds are art-directed; ship models are generic and sizes are scaled up to stay readable from the drone (min 40 m). "
 "Types per epoch (confidence [Likely] for the period and kind of vessel, [Guessing] for counts and exact routes): "
 "600-100 BC Phocaean/Greek pentekonters and triremes (S1-class sources on Massalia as a trading port; oared long ships) | "
 "100 BC-400 Roman oared galleys and round cargo ships (onerariae) | 900-1700 medieval cogs (1100-1500) and galleys (1150-1530) | "
 "1500-1748 the King's galleys (Marseille was the port of the galleys; the Corps des galeres was abolished in 1748; Vieux-Port arsenal) | "
 "1680-1935 square-rigged sailing ships (peak 1850) | 1825-1975 steamers (Joliette basin from 1853, Arenc from 1860: those lanes open only then) | "
 "1948-today ferries (Vieux-Port to Chateau d'If and Frioul), container ships and cruise ships. Positions: Lacydon/Vieux-Port, the roadstead west of the port, "
 "Joliette and Arenc lanes after their basins; the land check drops any ship whose path touches the land of the years in which it exists.")
cfg = {'version': 1, 'note': note, 'time_scale': 2.0, 'seed': 11, 'land_margin_m': 30, 'keepout_m': 250, 'lanes': lanes, 'classes': classes}
json.dump(cfg, open('cities/marseille/traffic.json', 'w'), indent=1)
