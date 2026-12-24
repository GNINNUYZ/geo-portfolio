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

theta = np.arccos(np.clip(((np.trace(R.T @ true_r) - 1) / 2 ), -1, 1))

err_t = np.linalg.norm(t - true_t)
print(theta, err_t)

d_i = np.linalg.norm((hold @ R.T + t - hold_dst), axis=1)
print(d_i)

dst1 = src
R1, t1, _, _, _ = icp.icp(src, dst1)

R2, t2, _, _, _ = icp.icp(dst, src)
assert np.allclose(R2, R.T)
assert np.allclose(t2, -(R.T) @ t)

print(error, R, t)
print(R1, t1)