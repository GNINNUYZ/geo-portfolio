#check_icp_noise
import icp
import numpy as np

def noise_make(sigma = 0.0, hold_percen = 0.1, seed=0):
    rng = np.random.default_rng(seed)
    rng_n = np.random.default_rng(seed)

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
    dst_cut = dst_noi[:len(dst_noi) - int(hold_percen * len(dst))]
    return src, dst_cut, dst_noi, true_r, true_t, hold

def valid_check(hold, R, t, true_r, true_t):
    
    TRE_i = np.linalg.norm(((hold @ R.T + t) - (hold @ true_r.T + true_t)), axis=1)
    theta = np.arccos(np.clip(((np.trace(R.T @ true_r) - 1) / 2 ), -1, 1))

    err_t = np.linalg.norm(t - true_t)
    return TRE_i, theta, err_t

def glue(noise=0.05):
    src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(noise)
    R, t, i, t_use, error = icp.icp(src, dst_cut, R0=R0)
    TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
    stop_reason = 'tol' if i < 49 else 'max_iter'
    print(TRE_i, theta, error, i, t_use, err_t, len(dst_cut)/len(src), stop_reason)

if __name__ == '__main__':
    for sigma in (0, 0.05, 0.5):
        src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(sigma)
        R, t, i, t_use, error = icp.icp(src, dst_noi)
        TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
        stop_reason = 'tol' if i < 49 else 'max_iter'
        print(TRE_i, theta, error, i, t_use, err_t, stop_reason)
    for hold_percentage in (0, 0.3, 0.6):
        src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(0.05, hold_percentage)
        R, t, i, t_use, error = icp.icp(src, dst_cut)
        TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
        stop_reason = 'tol' if i < 49 else 'max_iter'
        print(TRE_i, theta, error, i, t_use, err_t, len(dst_cut)/len(src), stop_reason)

    delta = [0, 10, 20, 30, 45, 60, 90, 120, 180]

    for deg in delta:
        a = np.radians(deg)
        ca = np.cos(a)
        sa = np.sin(a)
        R0 = np.array([[ca, -sa, 0],
                      [sa, ca, 0],
                      [0, 0, 1]])

        src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(0.05, 0)
        R, t, i, t_use, error = icp.icp(src, dst_cut, R0=R0)
        TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
        stop_reason = 'tol' if i < 49 else 'max_iter'
        print(TRE_i, theta, error, i, t_use, err_t, len(dst_cut)/len(src), stop_reason)

    t = np.linspace(0,10,200)
    rng_n = np.random.default_rng(0)
    y = rng_n.normal(0, 0.05, 200)
    z = rng_n.normal(0, 0.05, 200)

    pts = np.column_stack([t, y, z])
    c, s = np.cos(0.3), np.sin(0.3)
    true_r = np.array([[c, -s, 0],
                [s,  c, 0],
                [0,  0, 1]])

    true_t = np.array([1, 2, 3])
    dst = pts @ true_r.T + true_t
    R, t, i, t_use, error = icp.icp(pts, dst)
    TRE_i, theta, err_t = valid_check(pts, R, t, true_r, true_t)
    stop_reason = 'tol' if i < 49 else 'max_iter'
    print(TRE_i, theta, error, i, t_use, err_t, len(dst)/len(pts), stop_reason)

    for seed in(0, 1, 2):
        
        for hold_percentage in (0, 0.3, 0.6):
            src, dst_cut, dst_noi, true_r, true_t, hold = noise_make(0.05, hold_percentage, seed=seed)
            R, t, i, t_use, error = icp.icp(src, dst_cut)
            TRE_i, theta, err_t = valid_check(hold, R, t, true_r, true_t)
            stop_reason = 'tol' if i < 49 else 'max_iter'
            print(TRE_i, theta, error, i, t_use, err_t, len(dst_cut)/len(src), stop_reason)

        