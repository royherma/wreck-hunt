import os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from areas import OUTA


def shade(z, cell):
    z = np.where(np.abs(z) > 1e4, np.nan, z.astype(float))
    gy, gx = np.gradient(np.nan_to_num(z, nan=np.nanmedian(z)), cell)
    return np.hypot(gx, gy)


def panel(ax, row):
    d = np.load(f"{OUTA}/fine/{row.id}.npz"); cell = float(d["cell"]); s = shade(d["z"], cell)
    h = s.shape[0] * cell / 2
    ax.imshow(s, cmap="magma", vmax=np.nanpercentile(s, 99), extent=(-h, h, -h, h))
    tag = "CHARTED" if row.group == "charted" else "lead"
    ax.set_title(f"{tag} {row.id[1:]}\n{row.length_m:.0f}x{row.width_m:.0f} m h{row.height_m:.1f} at {row.depth_fine_m:.0f} m", fontsize=8)


f = pd.read_csv(f"{OUTA}/private/fine_scored.csv")
ch = f[f.group == "charted"]
for lid in sys.argv[1:]:
    r = f[f.id == lid].iloc[0]
    k = ch.loc[((ch.ox - r.ox) ** 2 + (ch.oy - r.oy) ** 2).idxmin()]
    km = np.hypot(k.ox - r.ox, k.oy - r.oy) / 1000
    fig, ax = plt.subplots(1, 2, figsize=(8, 4.4))
    panel(ax[0], r); panel(ax[1], k)
    fig.suptitle(f"nearest charted close-up {km:.1f} km away", fontsize=9)
    dst = f"{OUTA}/compare_{lid}.png"
    fig.tight_layout(); fig.savefig(dst, dpi=110); plt.close(fig)
    print(dst)
