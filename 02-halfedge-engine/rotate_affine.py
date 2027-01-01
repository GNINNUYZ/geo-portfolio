#rotate_affine
import numpy as np
import nibabel as nib
import os, sys
import VOL_IO as vio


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

neg_aff = np.diag([-1, 1, 1, 1])
iso_aff = np.diag([1, 1, 1, 1])
p1  = np.array([[31,0,0,1], [21,20,12,1], [0,39,23,1]])
arr = np.zeros((32, 40, 24), dtype=np.float32)
arr[10:20, 12:28, 8:16] = 1000.0
arr1 = np.zeros((32, 40, 24), dtype=np.float32)
arr1[12:22, 12:28, 8:16] = 1000.0

nib.save(nib.Nifti1Image(arr, neg_aff), 'test_neg_vol.nii.gz')
p_arr, p_affine, p_spacing = vio.load_vol('test_neg_vol.nii.gz')
assert np.allclose((neg_aff @ p.T),  (p_affine @ p1.T))
assert (p_arr == arr[::-1]).all()

print(f'{passed} passed, {total-passed} failed') 
sys.exit(0 if passed == total else 1)