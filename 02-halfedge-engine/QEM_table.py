#QEM_table.py
import numpy as np, open3d as o3d
import icosphere, QEM, hausdorff as ha, mesh_stats as ms


def coords(vs, faces):
    V = np.array(vs, float)
    return [[V[i].copy() for i in f] for f in faces]


def chi_of(vs, faces):
    V = np.array(vs, float)
    s = ms.mesh_stats_arrays(V, faces)
    return s['V'] - s['E'] + s['F']


def o3d_simplify(vs, faces, target):
    m = o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(np.array(vs, float)),
        o3d.utility.Vector3iVector(np.array(faces, dtype=np.int32)))
    m2 = m.simplify_quadric_decimation(target)
    m2.remove_unreferenced_vertices()
    return np.asarray(m2.vertices), [tuple(int(x) for x in t) for t in np.asarray(m2.triangles)]


def run():
    vs, fs = icosphere.icosphere(sub=2)
    V0 = np.array(vs, float)
    F0 = [tuple(int(x) for x in f) for f in fs]
    m0 = coords(V0, F0)
    n0 = len(F0)
    print(f'  start:  F = {n0}   chi = {chi_of(V0, F0)}')
    print()
    hdr = f'  {"rate":>6s} {"target":>6s} | {"mine_F":>6s} {"mine_chi":>8s} {"mine_Hup":>10s} | {"o3d_F":>6s} {"o3d_chi":>7s} {"o3d_Hup":>9s}'
    print(hdr)
    print('  ' + '-' * (len(hdr) - 2))
    for frac in (0.25, 0.50, 0.75, 0.875, 0.95):
        tgt = max(4, int(round(n0 * (1 - frac))))

        vs1, fs1 = QEM.f_collapse(V0.copy(), list(F0), tgt)
        V1 = np.array(vs1, float)
        F1 = [tuple(int(x) for x in f) for f in fs1]
        _, _, _, _, hu1 = ha.hausdorff(V0, m0, V1, coords(V1, F1))
        c1 = chi_of(V1, F1)

        V2, F2 = o3d_simplify(V0, F0, tgt)
        _, _, _, _, hu2 = ha.hausdorff(V0, m0, V2, coords(V2, F2))
        c2 = chi_of(V2, F2)

        print(f'  {frac*100:5.1f}% {tgt:6d} | {len(F1):6d} {c1:8d} {hu1:10.5f} | {len(F2):6d} {c2:7d} {hu2:9.5f}')


if __name__ == '__main__':
    run()
