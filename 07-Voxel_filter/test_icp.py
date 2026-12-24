#check_icp
import icp
import numpy as np

rng = np.random.default_rng(0)

pts = rng.random((1000,3)) *10
hold = pts[-10:]
src = pts[:-10]

c, s = np.cos(0.3), np.sin(0.3)
true_r = np.array([[c, -s, 0],
                   [s,  c, 0],
                   [0,  0, 1]])

true_t = np.array([1, 2, 3])
dst = src @ true_r.T + true_t

R, t, i, t_use, _ = icp.icp(src, dst)

calc_hold = hold @ R.T + t

hold_dst = hold @ true_r.T + true_t

error = np.sqrt(np.mean((calc_hold - hold_dst) ** 2))

print(error, R, t)