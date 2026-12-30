# Rilievo SF (Copernicus GLO-30) -> DATA/dem.npz {D,x0,y0,cell}. Uso: python dem_sf.py DEM_DIR DATA_DIR
# Apertura piccola (210 m): toglie i palazzi dal DSM senza spianare le colline. Esagerazione 1,4.
import glob, json, math, re, sys
import numpy as np, tifffile
from scipy import ndimage as nd
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import contains_xy
DEMD, DATA = sys.argv[1:3]
LAT0, LON0 = 37.7749, -122.4194; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
HALF, C = 20000.0, 30.0; FLAT, EXAG, TAPER, OPEN = 2.0, 1.4, 100.0, 210.0
xs = np.arange(-HALF, HALF + 1, C); GX, GY = np.meshgrid(xs, xs); lon = LON0 + GX / KX; lat = LAT0 + GY / KY
S = np.zeros(GX.shape)
for f in glob.glob(f'{DEMD}/*_DEM.tif'):
    m = re.search(r'_N(\d+)_00_W(\d+)_00_DEM', f); la, lo = int(m[1]), -int(m[2])
    t = tifffile.imread(f).astype(np.float64); ny, nx = t.shape; k = (lat >= la) & (lat < la + 1) & (lon >= lo) & (lon < lo + 1)
    if k.any(): S[k] = nd.map_coordinates(t, [(la + 1 - lat[k]) * (ny - 1), (lon[k] - lo) * (nx - 1)], order=1)
G = nd.gaussian_filter(nd.grey_opening(S, size=(int(OPEN / C), int(OPEN / C))), 2)
lr = json.load(open(f'{DATA}/land.json'))
water = ~contains_xy(unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in lr]), GX, GY)
Rr = np.where(water, 0.0, np.maximum(G, 0.0)); wet = nd.binary_dilation(water, iterations=1)
tp = np.clip(nd.distance_transform_edt(~wet) * C / TAPER, 0, 1); tp = tp * tp * (3 - 2 * tp)
e = np.clip((HALF - np.maximum(np.abs(GX), np.abs(GY))) / 2500.0, 0, 1)
D = EXAG * np.maximum(Rr - FLAT, 0) * tp * e * e * (3 - 2 * e)
np.savez_compressed(f'{DATA}/dem.npz', D=D.astype(np.float32), x0=float(xs[0]), y0=float(xs[0]), cell=C)
for n, (a, o) in {'Twin Peaks': (37.7544, -122.4477), 'Nob Hill': (37.793, -122.416), 'Telegraph Hill': (37.8025, -122.4058), 'Ferry Building': (37.7955, -122.3937), 'Ocean Beach': (37.76, -122.509)}.items():
    print(n, round(float(D[int(((a - LAT0) * KY + HALF) / C), int(((o - LON0) * KX + HALF) / C)]), 1))
print('D max', float(D.max()))
