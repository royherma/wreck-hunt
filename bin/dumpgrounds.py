import glob, os, sys
import geopandas as gpd, pandas as pd, pyogrio
from areas import AREA, DATA, CFG

W, S, E, N = CFG["bbox"]
PAD = 0.3
parts = []
for cell in glob.glob(f"{DATA}/enc/**/*.000", recursive=True):
    if "DMPGRD" not in [l for l, _ in pyogrio.list_layers(cell)]:
        continue
    g = gpd.read_file(cell, layer="DMPGRD")
    g = g[g.geom_type.isin(["Polygon", "MultiPolygon"])]
    if len(g):
        g = g.set_crs(4326, allow_override=True).cx[W - PAD:E + PAD, S - PAD:N + PAD]
        parts.append(g.assign(cell=os.path.basename(cell))[["cell", "geometry"] + [c for c in ("CATDPG", "OBJNAM") if c in g.columns]])
out = f"{DATA}/dump_areas.gpkg"
if parts:
    d = pd.concat(parts, ignore_index=True)
    gpd.GeoDataFrame(d, crs=4326).to_file(out, driver="GPKG")
    print(len(d), "dumping-ground polygons from", d.cell.nunique(), "cells ->", out)
else:
    print("0 dumping-ground polygons", file=sys.stderr)
