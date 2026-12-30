# ICP experiments: noise, overlap and initial rotation (December 2026)

Synthetic point-cloud experiments on the hand-written ICP in this folder.
Distances are in **mm**; rotation errors are in **rad** (degrees in parentheses).

## Setup

- 1000 points, uniform in `[0, 10]^3`:
  `np.random.default_rng(seed).random((1000, 3)) * 10`.
- The last 10 points are held out (`hold = pts[-10:]`); `src = pts[:-10]`
  (990 points) is the only input given to ICP.
- Ground-truth transform: rotation of 0.3 rad about z, `t = (1, 2, 3)`.
  `dst = src @ true_r.T + true_t`; Gaussian noise (if any) is added to `dst`.
- ICP: point-to-point, nearest neighbour from the KD-tree, SVD rigid step,
  hand-written in `icp.py`. Defaults: `max_iter=50`, `tol=1e-6`.
  It starts from `R=I, t=0` unless `R0` / `t0` are passed.
- Errors reported:
  - `error` — matching residual returned by `icp()`: RMS coordinate difference
    between transformed src and its nearest dst points.
  - `theta` — rotation error `arccos(clip((trace(R.T @ true_r) - 1) / 2, -1, 1))`.
  - `err_t` — `norm(t - true_t)`.
  - `TRE` — per-point distance on the 10 held-out points:
    `norm(hold @ R.T + t - hold @ true_r.T - true_t)`; report mean / max.

## Files

| file | what it does |
|---|---|
| `icp.py` | point-to-point ICP (SVD), now accepts `R0`, `t0`; main block guarded by `if __name__ == "__main__"` |
| `kdtree.py` | hand-written KD-tree used for nearest neighbours |
| `voxel_filter.py` | voxel averaging (used only by the original real-data main block of `icp.py`) |
| `test_icp.py` | baseline: identity test, inverse test, rotation / translation error, hold-out TRE |
| `test_icp_noise.py` | noise sweep, overlap sweep, initial-angle sweep, near-collinear counterexample |
| `plot_icp_overlap.py` | 3 seeds x 3 overlap levels -> CSV + 2-panel figure |
| `icp_overlap_3seed.csv` | the 9 result rows (seed, keep, error, TRE, theta, err_t, iters, ...) |
| `icp_overlap_3seed.png` | matching residual and hold-out TRE versus overlap, one line per seed |

## Reproduce

```
cd 07-Voxel_filter
python test_icp.py
python test_icp_noise.py
python plot_icp_overlap.py
```

Needs: numpy, matplotlib (for the figure). `icp.py` also imports `laspy`
at module level for the original real-data main block; it is not used by the
synthetic tests. `time`, `os`, `heapq` are standard library.

Verified from a clean copy holding only
`icp.py`, `kdtree.py`, `voxel_filter.py`, `test_icp.py`,
`test_icp_noise.py`, `plot_icp_overlap.py`:
all three commands exit 0 and regenerate the CSV and PNG
(Python 3.11, numpy 2.4.6, matplotlib 3.11.1).
`MPLBACKEND=Agg` is recommended on a headless run.

## Seeds and parameters

- `test_icp.py`: `default_rng(0)` for points; no noise.
- `noise_make(sigma, hold_percen, seed)`:
  `rng = default_rng(seed)` for the points, `rng_n = default_rng(seed)`
  for the Gaussian noise (same seed value, two separate generators).
  Seeds used: 0, 1, 2.
- Overlap and initial-angle sweeps: `sigma = 0.05`.
  `hold_percen` in {0, 0.3, 0.6} = fraction cut from the end of `dst`
  -> keep 100% / 70% / 40%. Actual ratio printed as `len(dst_cut)/len(src)`.
- Stop reason: `'tol'` if `i < 49` else `'max_iter'` (`max_iter=50`).

## What is my own code / dependencies

- Self-written: `icp.py`, `kdtree.py`, `voxel_filter.py`.
- Dependencies: numpy (SVD, linear algebra, RNG), matplotlib (figure),
  laspy (only for the original real-data example in the `__main__` block
  of `icp.py`), Python stdlib (`time`, `os`, `heapq`).

## Results (seed 0 unless noted)

### 1. Noise sigma — full overlap, seed 0

| sigma | error | theta (rad) | err_t | i | stop |
|---|---|---|---|---|---|
| 0 | ~1e-14 | 0 | ~1e-14 | 49 | max_iter |
| 0.05 | 0.049458 | 0.000484 | 0.00437 | 20 | tol |
| 0.5 | 0.320528 | 0.038595 | 0.38018 | 49 | max_iter |

At sigma = 0 the residual is at machine precision. `i = 49` (max_iter):
the relative-change test divides by `prev_error = inf` on the first
iteration (`RuntimeWarning` at `icp.py` line 50), so the `tol` break is
never taken — a known behaviour, not a failure.

### 2. Overlap — seed 0, sigma = 0.05

| keep | error | theta | err_t | i | stop |
|---|---|---|---|---|---|
| 1.0 | 0.049458 | 0.000484 | 0.00437 | 20 | tol |
| 0.7 | 0.226575 | 0.001142 | 0.02714 | 22 | tol |
| 0.4 | 0.380094 | 0.009311 | 0.09634 | 20 | tol |

### 3. Initial rotation delta — full overlap, sigma = 0.05

| delta (deg) | theta (rad) | i | stop |
|---|---|---|---|
| 0 | 0.000484 | 20 | tol |
| 10 | 0.000484 | 18 | tol |
| 20 | 0.000484 | 18 | tol |
| 30 | 0.000484 | 19 | tol |
| 45 | 0.000484 | 27 | tol |
| 60 | 0.950768 | 49 | max_iter |
| 90 | 1.584265 | 49 | max_iter |
| 120 | 1.598836 | 49 | max_iter |
| 180 | 3.111450 | 49 | max_iter |

Converges to the same answer for delta <= 45 deg; fails from 60 deg on.
The boundary lies between 45 and 60 deg.

### 4. Near-collinear counterexample

`t = linspace(0, 10, 200)`, `y, z ~ N(0, 0.05^2)`,
truth = 0.3 rad about z, `t = (1, 2, 3)`, ICP from identity:

```
theta  2.527427 rad  (~144.8 deg)
error  0.047508
i      49  (max_iter)
err_t  0.34373
```

The error rotation is about the line direction (x). With jitter 0.5 instead
of 0.05 the same test gives `theta ~ 0` and `error ~ 3.9e-15`.
Interpretation: for near-collinear points the rotation about the line is
unconstrained, so a small residual does not imply the transform is right.

### 5. Three seeds x three overlap levels

See `icp_overlap_3seed.csv` / `icp_overlap_3seed.png`.
Worst row by TRE: seed 1, keep 0.4 — TRE mean 0.1360, max 0.2018,
theta 0.02197 rad, err_t 0.21403, i 23, stop tol.

## Limitations / failure conditions

- Synthetic uniform cubic clouds only; no real scans in these tests.
- Occlusion is modelled only by truncating the tail of the `dst` array.
- `noise_make` uses the same numeric seed for the point generator and the
  noise generator (two separate `default_rng(seed)` objects).
- ICP may hit `max_iter` because of the `prev_error = inf` comparison
  (RuntimeWarning at `icp.py` line 50).
- Not guaranteed to converge when overlap is low or the initial rotation
  is >= 60 deg.
- The numbers depend on the seed (spread is visible across the 3 seeds).
