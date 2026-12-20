#rotate_affine
import numpy as np
import nibabel as nib
import os, sys

c = np.cos(np.pi / 6)
s = np.sin(np.pi / 6)
R = [[c, -s, 0],
     [s, c, 0],
     [0, 0, 1]]

aff = np.zeros((4, 4),dtype=np.float64)
aff[:3, :3] = R @ np.diag([0.8, 0.8, 2.5])
aff[:3, 3] = [-16, -20, -30]
aff[3, :] = [0, 0, 0, 1]

inv_aff = np.linalg.inv(aff)

p = np.array([[0, 0, 0, 1], [10, 20, 12, 1], [31, 39, 23, 1]])
world = aff @ p.T

back_p = inv_aff @ world

total, passed = 0, 0
total += 1
if np.allclose(p.T, back_p) == True:
    passed += 1

print(f'{passed} passed, {total-passed} failed') 
sys.exit(0 if passed == total else 1)