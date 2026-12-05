#main_curvature
import numpy as np
import icosphere

vs, faces = icosphere.icosphere()

def v2f(faces):
    v_fs = {}
    for fi, f in enumerate(faces):
        for v in f:
            v_fs.setdefault(v, []).append(fi)
    return v_fs

def curvature(verts, faces):
    v_curvature = {}
    v_area = {}
    v_k = {}

    v2fs = v2f(faces)

    for v_key in v2fs:
        fs = v2fs[v_key]
        for fi in fs:
            f = faces[fi]
            i = f.index(v_key)
            i_prev = f[(i - 1) % 3]
            i_next = f[(i + 1) % 3]
            
            a = verts[i_prev] - verts[v_key]
            b = verts[i_next] - verts[v_key]

            f_area = 0.5 * np.linalg.norm(np.cross(a, b))
            cos_theta = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
            theta = np.arccos(cos_theta)

            if v_key not in v_curvature:
                v_curvature[v_key] = theta
            else:
                v_curvature[v_key] += theta

            if v_key not in v_area:
                v_area[v_key] = f_area / 3
            else:
                v_area[v_key] += f_area / 3
        
        k = (2 * np.pi - v_curvature[v_key]) / (v_area[v_key])
        v_k[v_key] = k
        
    return v_curvature, v_area, v_k

def e2f(faces):
    edge_2f = {}
    for fi, f in enumerate(faces):
        for k in range(3):
            a, b = f[k], f[(k+1) % 3]
            key = (min(a, b), max(a, b))
            edge_2f.setdefault(key, []).append(fi)
    return edge_2f

def contagent_weights(verts, faces):
    edge_2f = e2f(faces)
    _, A, v_k = curvature(verts, faces)

    contagent_wei = {}
    for e in edge_2f:
        p1, p2 = e
        contangent_w = 0
        for fi in edge_2f[e]:
            for p in faces[fi]:
                if p not in e:
                    u = verts[p1] - verts[p]
                    v = verts[p2] - verts[p]
                    contangent_w += (u @ v) / (np.linalg.norm(np.cross(u, v)))
        contagent_wei[e] = contangent_w / 2

    w_h = {}

    for (c, d), w in contagent_wei.items():
        w_h.setdefault(c, np.zeros(3))
        w_h.setdefault(d, np.zeros(3))
        w_h[c] += w * (verts[c] - verts[d])
        w_h[d] += w * (verts[d] - verts[c])
    for c in w_h:
        w_h[c] = np.linalg.norm(w_h[c]) / (2 * A[c])

    return contagent_wei, w_h

def principal_curvature(verts, faces):
    contagent_wei, w_h = contagent_weights(verts, faces)
    v_curvature, v_area, v_k = curvature(verts, faces)

    k_v = {}
    for v in w_h:
        disc = max(w_h[v]**2 - v_k[v], 0)
        K1 = w_h[v] + np.sqrt(disc)
        K2 = w_h[v] - np.sqrt(disc)
        k_v[v] = K1, K2

    return k_v

def laplacian(verts, faces):
    w, _ = contagent_weights(verts, faces)
    N = len(verts)
    W = np.zeros((N, N))
    for (i, j), wij in w.items():
        W[i][j] = wij
        W[j][i] = wij
    D = np.diag(W.sum(axis=1))

    L = D - W
    _, v_area, _ = curvature(verts, faces)
    M = np.zeros((N, N))
    for i in range(N):
        M[i][i] = v_area[i]

    return L, M
