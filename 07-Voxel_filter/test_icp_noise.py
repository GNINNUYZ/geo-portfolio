#check_icp_noise
import icp
import numpy as np






def noise_make(sigma = 0.0):
    rng = np.random.default_rng(0)
    rng_n = np.random.default_rng(1)

    pts = rng.random((1000,3)) *10
    hold = pts[-10:]
    src = pts[:-10]


    c, s = np.cos(0.3), np.sin(0.3)
    true_r = np.array([[c, -s, 0],
                    [s,  c, 0],
                    [0,  0, 1]])

    true_t = np.array([1, 2, 3])
    dst = src @ true_r.T + true_t

    noise = rng_n.normal(0, sigma, dst.shape)
    dst_noi = dst + noise

    R, t, i, t_use, error = icp.icp(src, dst_noi)

    TRE_i = np.linalg.norm(((hold @ R.T + t) - (hold @ true_r.T + true_t)), axis=1)
    theta = np.arccos(np.clip(((np.trace(R.T @ true_r) - 1) / 2 ), -1, 1))

    err_t = np.linalg.norm(t - true_t)

    return TRE_i, theta, error, i, t_use, err_t

if __name__ == '__main__':
    for sigma in (0, 0.05, 0.5):
        TRE_i, theta, error, i, t_use, err_t = noise_make(sigma)
        print(TRE_i, theta, error, i, t_use, err_t)