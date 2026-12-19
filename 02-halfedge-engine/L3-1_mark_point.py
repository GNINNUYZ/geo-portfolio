#mark_point

import numpy as np
import os
import nibabel as nib
import VOL_IO as vio
#make_cubes_unmirror
I, J, K = np.meshgrid(np.arange(32), np.arange(40), np.arange(24), indexing='ij')
cx, cy, cz = 8, 30, 16
a, b, c = 4, 6, 3
mask = ((I-cx)/a)**2 + ((J-cy)/b)**2 + ((K-cz)/c)**2 <= 1
arr = np.zeros((32, 40, 24), dtype=np.float32)
arr[mask] = 1000.0

affine =np.diag([1., 1, 1, 1])

nib.save(nib.Nifti1Image(arr, affine), 'vol.nii.gz')

if __name__ == "__main__":
    arr1, affine1, spacing = vio.load_vol('vol.nii.gz')

    total = 0
    passed = 0

    total += 1
    if np.allclose(arr, arr1) == True:
        passed += 1

    total += 1
    if np.allclose(affine, affine1) == True:
        passed += 1

    total += 1
    if np.allclose(spacing, ((1, 1, 1))) == True:
        passed += 1