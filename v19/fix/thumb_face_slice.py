import sys, trimesh, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
before, after, out = sys.argv[1:4]
fig, axs = plt.subplots(2, 2, figsize=(14, 9))
for col, (nm, p) in enumerate([("before (judged seam)", before), ("after (fix)", after)]):
    m = trimesh.load(p)
    for row, (xl, yl) in enumerate([((44, 66), (-134, -126)), ((40, 120), (-135, -55))]):
        ax = axs[row, col]
        for z, c in [(1, "tab:blue"), (7, "k"), (13, "tab:red")]:
            sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
            for e in sec.discrete:
                ax.plot(e[:, 0], e[:, 1], "-", color=c, lw=1.2)
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal"); ax.grid(True, lw=0.3); ax.set_title(nm)
    sec = m.section(plane_origin=[0, 0, 7], plane_normal=[0, 0, 1]); v = np.vstack(sec.discrete)
    band = v[(v[:, 0] > 44) & (v[:, 0] < 66) & (v[:, 1] < -128)]
    print(nm, "thumb face Y range X44-66 z7:", band[:, 1].min().round(3), band[:, 1].max().round(3))
    for z in (1, 7, 13):
        v = np.vstack(m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete)
        b = v[(v[:, 0] > 44) & (v[:, 0] < 66) & (v[:, 1] < -128)]
        print("  z", z, "max setback from -133:", round(float(b[:, 1].max() + 133), 3))
plt.tight_layout(); plt.savefig(out, dpi=70)
