# Venezia, dati grezzi: Overture Maps (bucket ufficiale, accesso anonimo) sulla laguna. Uso: python fetch_venezia.py RAW_DIR
import os, sys, pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
s3 = fs.S3FileSystem(anonymous=True, region='us-west-2')
R = 'overturemaps-us-west-2/release/2026-12-16.0/'
X0, Y0, X1, Y1 = 12.20, 45.36, 12.48, 45.52
F = (pc.field('bbox', 'xmin') < X1) & (pc.field('bbox', 'xmax') > X0) & (pc.field('bbox', 'ymin') < Y1) & (pc.field('bbox', 'ymax') > Y0)
for t in ('base/land', 'base/water', 'base/land_use', 'buildings/building', 'transportation/segment'):
    th, ty = t.split('/'); f = f'{OUT}/{ty}.parquet'
    if os.path.exists(f): continue
    d = ds.dataset(R + f'theme={th}/type={ty}/', filesystem=s3, format='parquet')
    cols = [c for c in ('id', 'geometry', 'height', 'num_floors', 'subtype', 'class', 'road_flags') if c in d.schema.names]
    tb = d.to_table(filter=F, columns=cols); pq.write_table(tb, f + '.part'); os.rename(f + '.part', f); print(ty, tb.num_rows, flush=True)
