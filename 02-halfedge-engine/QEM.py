#QEM
import icosphere as ics
import numpy as np
import test_hausdorff as th
import main_curvature as mc
import heapq

vs, fs = th.make_cube()

def turn_index(vs, fs):
    faces = []
    for fi, f in enumerate(fs):
        tri = []
        for p in f:
            tri.append(int(np.argmin(np.linalg.norm(vs - p, axis=1))))
        faces.append(tuple(tri))

    return faces

def plane_k(n, p0):
    n = n / np.linalg.norm(n)
    d = -float(n @ p0)
    k = np.array([n[0], n[1], n[2], d])
    return np.outer(k, k)


def i2fs(vs, fs):
    v_dict = dict()
    for fi, f in enumerate(fs):
        for p in f:
            v_dict.setdefault(p, []).append(fi)
    return v_dict

def calc_q(vs, faces):
    i_fs = i2fs(vs, faces)
    Q_ALL = []
    for vi, v in enumerate(vs):
        Q = np.zeros((4, 4))
        for fi in i_fs[vi]:
            p1, p2, p3 = vs[list(faces[fi])]
            n = np.cross(p2-p1, p3-p1); n = n/np.linalg.norm(n)
            Q += plane_k(n, p1)
        Q_ALL.append((Q))
    return Q_ALL

def find_v(vs, fs):

    e2f = mc.e2f(fs)
    q_all = calc_q(vs, fs)
    v_w = dict()
    v_cost = []
    for a, b in e2f:

        v_q = q_all[a] + q_all[b]
        A = v_q[:3, :3]
        bb = v_q[:3, -1]
        
        try:
            v_w[(a, b)] = np.linalg.solve(A, -bb)
        except np.linalg.LinAlgError:
            v_w[(a, b)] = None

        v = v_w[(a, b)]
        x = np.append(v, 1.0)
        cost = x @ v_q @ x
        v_cost.append((cost))
    return v_w, v_cost

def vw_heap(v_weight, v_cost):
    heap = [(float(c), a, b) for (a, b), c in zip(list(v_weight), v_cost)]
    heapq.heapify(heap)
    return heap

def N(v, edges):
    s = set()
    for (a, b) in edges:
        if a == v:
            s.add(b)
        if b == v:
            s.add(a)
    return s

def f_collapse(vs, fs, target_faces):
    v_weight, v_cost = find_v(vs, fs)
    vws_heap = vw_heap(v_weight, v_cost)


    while vws_heap and len(fs) > target_faces:
        c, a, b = heapq.heappop(vws_heap)

        e2f = mc.e2f(fs)
        if (a, b) not in e2f:
            continue
        two = e2f[(a, b)]
        third = {x for fi in two for x in fs[fi] if x not in (a, b)}

        if N(a, e2f) & N(b, e2f) != third:
            continue
        else:
            vs[a] = v_weight[(a, b)]
    
        faces = []
        for fi, f in enumerate(fs):
            tri = []
            for v in f:
                if v == b:
                    tri.append(a)
                else:
                    tri.append(v)
            if len(set(tri)) == 3:
                faces.append(tuple(tri))
        fs = faces

    return vs, faces
