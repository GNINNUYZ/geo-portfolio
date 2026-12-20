#section
import numpy as np
import nibabel as nib
import VOL_IO as vio
import matplotlib.pyplot as plt


I, J, K = np.meshgrid(np.arange(16), np.arange(30), np.arange(32), indexing='ij')
cx, cy, cz = 10, 10, 15
a, b, c = 5, 8, 10
mask = ((I - cx) / a)**2 + ((J - cy) / b)**2 + ((K - cz) / c)**2 <= 1
arr = np.zeros((16, 30, 32), dtype=np.float64)
arr[mask] = 1000.0

aff_iso = np.diag([1., 1, 1, 1])

nib.save(nib.Nifti1Image(arr, aff_iso), 'test_slice_iso.nii.gz')

def section(arr, i=None, j=None, k=None):
    if k is not None: 
        return arr[:, :, k]     # axial
    if j is not None: 
        return arr[:, j, :]     # coronal
    if i is not None: 
        return arr[i, :, :]     # sagittal

arr1, affine1, spacing1 = vio.load_vol('test_slice_iso.nii.gz')
arr_sec1 = section(arr1,i=10)
arr_sec2 = section(arr1,j=10)
arr_sec3 = section(arr1,k=15)
nib.save(nib.Nifti1Image(arr_sec1, aff_iso), 'test_sec.nii.gz')

fig, ax = plt.subplots(1, 3, figsize=(12, 4))
ax[0].imshow(arr_sec1.T, origin='lower', cmap='gray')
ax[0].set_title('sagittal i=10')
ax[0].set_xlabel('P → A')  

ax[1].imshow(arr_sec2.T, origin='lower', cmap='gray')
ax[1].set_title('coronal j=10')
ax[1].set_xlabel('L → R')  

ax[2].imshow(arr_sec3.T, origin='lower', cmap='gray')
ax[2].set_title('axial k=15')
ax[2].set_xlabel('L → R') 
plt.savefig('slices.png', dpi=150)
plt.show()