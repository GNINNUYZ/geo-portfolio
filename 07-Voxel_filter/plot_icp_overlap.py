# ICP overlap comparison: 3 seeds x 3 overlap levels -> CSV + figure
import csv

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

import icp
from test_icp_noise import noise_make, valid_check

SEEDS = (0, 1, 2)
CUTS = (0.0, 0.3, 0.6)          # fraction cut from dst -> keep 100% / 70% / 40%

rows = []
for seed in SEEDS:
    for cut in CUTS:
        src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(0.05, cut, seed=seed)
        R, t, i, t_use, error = icp.icp(src, dst_cut)
        TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
        rows.append(dict(seed=seed, keep=len(dst_cut) / len(src), n_dst=len(dst_cut),
                         error=float(error), tre_mean=float(TRE_i.mean()), tre_max=float(TRE_i.max()),
                         theta=float(theta), err_t=float(err_t), iters=int(i),
                         t_use=float(t_use), stop=("tol" if i < 49 else "max_iter")))

with open("icp_overlap_3seed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for ax, key, ylabel in ((axes[0], "error", "拟合残差 error (mm)"),
                        (axes[1], "tre_mean", "留出 TRE 均值 (mm)")):
    for seed in SEEDS:
        d = [r for r in rows if r["seed"] == seed]
        ax.plot([r["keep"] for r in d], [r[key] for r in d], "o-", label=f"seed {seed}")
    ax.set_xlabel("保留比例 (overlap)")
    ax.set_ylabel(ylabel)
    ax.set_xticks([1.0, 0.7, 0.4])
    ax.invert_xaxis()
    ax.grid(alpha=0.3)
    ax.legend()

fig.suptitle("ICP 重叠率对照 · 3 个种子 (sigma=0.05)", fontsize=12)
fig.tight_layout()
fig.savefig("icp_overlap_3seed.png", dpi=150)
print("saved icp_overlap_3seed.png, icp_overlap_3seed.csv")

worst = max(rows, key=lambda r: r["tre_mean"])
print("worst by tre_mean:", {k: round(v, 6) if isinstance(v, float) else v for k, v in worst.items()})
