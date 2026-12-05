#test_main_curvature
import main_curvature
import numpy as np
import os
import icosphere

vs, faces = icosphere.icosphere()
_, v_area, v_k = main_curvature.curvature(vs, faces)

total = 0
passed = 0

total_farea = 0
total += 1
for k, v in v_area.items():
    total_farea += v
if abs(total_farea - 11.665931392) < 1e-12:
    passed += 1

total += 1
total_KA = 0
for k, v in v_k.items():
    total_KA += v
if abs(total_KA - 4*np.pi) < 1e-10:
    passed += 1

total += 1
pass_w = 0
contagent_w = main_curvature.contagent_weights(vs, faces)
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
        a = y * 5 + x
        b = a + 1
        c = a + 6
        d = a + 5
        grid_f.append((a, b, c))
        grid_f.append((a, b, d))

inner_p = ((6,7,8), (11,12,13), (16,17,18))

total += 1
passed_kh = 0
k_v = main_curvature.principal_curvature(pts, grid_f)
_, w_h = main_curvature.contagent_weights(pts, grid_f)
for i, j in k_v.items():
    if abs(j - 0) < 1e-10:
        passed_kh += 1
for m, n in w_h.items():
    if abs(n - 0) < 1e-10:
        passed_kh += 1
if len(k_v) + len(w_h) == passed_kh:
    passed += 1

L , M = main_curvature.laplacian(vs, faces)

for i in range(N):
    for j in range(N):
        if i > j:
            np.allclose(L[i][j], L[j][i])

