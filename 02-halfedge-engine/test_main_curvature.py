#test_main_curvature
import main_curvature
import numpy as np
import sys
import icosphere
from test_hausdorff import make_cube

vs, faces = icosphere.icosphere()
_, v_area, v_k = main_curvature.curvature(vs, faces)

total = 0
passed = 0

total_farea = 0
total_varea = 0
for k, v in v_area.items():
    total_varea += v

face_area = 0
for (a, b, c) in faces:
    face_area += 0.5 * np.linalg.norm(np.cross(vs[b] - vs[a], vs[c] - vs[a]))

total += 1
if abs(total_varea - face_area) < 1e-12:
    passed += 1

total += 1
total_KA = 0
for k, v in v_k.items():
    total_KA += v * v_area[k]
if abs(total_KA - 4*np.pi) < 1e-10:
    passed += 1

total += 1
pass_w = 0
contagent_w, _ = main_curvature.contagent_weights(vs, faces)
for i, j in contagent_w.items():
    if abs(j - 1/(np.sqrt(3))) < 1e-4:
        pass_w += 1
if pass_w == len(contagent_w):
    passed += 1

total += 1
edge2f = main_curvature.e2f(faces)
if len(edge2f) == 30:
    passed += 1

pts = []
grid_f = []
for y in range(5):
    for x in range(5):
        pts.append([x, y, 0])
for y in range(4):
    for x in range(4):
        a = y * 5 + x
        b = a + 1
        c = a + 6
        d = a + 5
        grid_f.append((a, b, c))
        grid_f.append((a, c, d))
pts = np.array(pts, dtype=float)

inner_p = ((6,7,8), (11,12,13), (16,17,18))
inner = [v for row in inner_p for v in row]

total += 1
passed_kh = 0
k_v = main_curvature.principal_curvature(pts, grid_f)
_, w_h = main_curvature.contagent_weights(pts, grid_f)
for i in inner:

    if abs(k_v[i][0]) < 1e-10 and abs(k_v[i][1]) < 1e-10:
        passed_kh += 1

    if abs(w_h[i]) < 1e-10:
            passed_kh += 1

if  2 * len(inner) == passed_kh:
    passed += 1

total += 1
L , M = main_curvature.laplacian(vs, faces)
N = L.shape[0]
if np.allclose(L, L.T) == True:
    passed += 1

total += 1
l_linesum = L.sum(axis=1)
if np.allclose(l_linesum, 0) == True:
    passed += 1

total += 1
M_EIGH = 0
N = M.shape[0]
for i in range(N):
    if M[i][i] == 0:
        M_EIGH += 1
if M_EIGH ==0:
    passed += 1

cv, cf = make_cube(1.0)
idx = []
for f in cf:
    tri = []
    for p in f:
        d = np.linalg.norm(cv - p, axis=1)
        tri.append(int(np.argmin(d)))
    idx.append(tuple(tri))
total += 1
sth_c, _, _ = main_curvature.curvature(cv, idx)
if all(abs((2*np.pi - sth_c[v]) - np.pi/2) < 1e-12 for v in sth_c):
    passed += 1

v1, f1 = icosphere.icosphere(sub=1)
v2, f2 = icosphere.icosphere(sub=3)

_, v_area1, v_k1 = main_curvature.curvature(v1, f1)
c_w1, h1 =  main_curvature.contagent_weights(v1, f1)

_, v_area2, v_k2 = main_curvature.curvature(v2, f2)
c_w2, h2 =  main_curvature.contagent_weights(v2, f2)

k1_k2_1 = main_curvature.principal_curvature(v1, f1)
k1_k2_2 = main_curvature.principal_curvature(v2, f2)

def mean_data(d1):
    d1_sum = 0
    for i, j in d1.items():
        d1_sum += j
    return d1_sum / len(d1)

K1_mean = mean_data(v_k1)
K2_mean = mean_data(v_k2)
H1_mean = mean_data(h1)
H2_mean = mean_data(h2)

def calc_meank(d2):
    mean_k = 0
    for i, (j, k) in d2.items():
        mean_k += (abs(j - k))
    return mean_k / len(d2)

mean_k1 = calc_meank(k1_k2_1)
mean_k2 = calc_meank(k1_k2_2)

total += 1
if abs(K2_mean - 1) < abs(K1_mean - 1) / 4:
    passed += 1

total += 1
if abs(H2_mean - 1) < abs((H1_mean - 1) / 4):
    passed += 1

total += 1
if mean_k2 < (mean_k1 / 4):
    passed += 1

from scipy.sparse.linalg import eigsh
from scipy import sparse

L, M = main_curvature.laplacian(v2, f2) 

from scipy.sparse.linalg import eigsh
vals = np.sort(eigsh(L, k=12, M=M, sigma=-1e-6, which='LM')[0])
total += 1

if abs(vals[0]) < 1e-8:
    passed += 1

total += 1
if abs(vals[1] - 2) < 0.02:
    passed += 1

total += 1
if len([x for x in vals[:6] if abs(x - 2) < 0.04]) == 3:
    passed += 1

total += 1
if len([x for x in vals if abs(x - 6) < 0.06]) == 5:
    passed += 1


print(f'{passed} passed, {total-passed} failed')
sys.exit(0 if passed == total else 1)