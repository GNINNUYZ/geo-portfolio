import csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, icp
from test_icp_noise import noise_make, valid_check

rows = []
for s in (0, 1, 2):
    for cut in (0, .3, .6):
        src, dst, _, tr, tt, hold = noise_make(.05, cut, seed=s)
        R, t, i, tu, err = icp.icp(src, dst)
        tre, th, et = valid_check(hold, R, t, tr, tt)
        rows.append([s, 1-cut, err, tre.mean(), tre.max(), th, et, i, tu, "tol" if i < 49 else "max_iter"])

with open("icp_overlap_3seed.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("seed keep error tre_mean tre_max theta err_t iters t_use stop".split())
    w.writerows(rows)

a = np.array([r[:9] for r in rows], float)
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for k, col in enumerate((2, 3)):
    for s in (0, 1, 2):
        m = a[:, 0] == s
        ax[k].plot(a[m, 1], a[m, col], "o-", label=f"seed {s}")
    ax[k].invert_xaxis(); ax[k].set_xlabel("keep"); ax[k].set_ylabel(("error", "TRE mean")[k] + " (mm)"); ax[k].legend()
fig.tight_layout(); fig.savefig("icp_overlap_3seed.png", dpi=150)
