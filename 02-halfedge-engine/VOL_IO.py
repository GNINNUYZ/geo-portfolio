#VOL_IO
import os
import numpy as np
import nibabel as nib

def load_vol(path):
    img = nib.load(path)
    img = nib.as_closest_canonical(img)

    arr = np.asarray(img.dataobj, dtype=np.float32)
    spacing = img.header.get_zooms()[:3]

    return arr, img.affine, spacing

if __name__ == "__main__":
    #MRI data create
    arr = np.zeros((32, 40, 24), dtype=np.float32)
    arr[10:20, 12:28, 8:16] = 1000.0

    aff_aniso = np.array([[0.8, 0,   0,   -16.],
                        [0,   0.8, 0,   -20.],
                        [0,   0,   2.5, -30.],
                        [0,   0,   0,     1.]])

    nib.save(nib.Nifti1Image(arr, aff_aniso), 'test_vol.nii.gz')

    aff_iso = np.diag([1., 1, 1, 1])

    nib.save(nib.Nifti1Image(arr, aff_iso), 'test_vol_iso.nii.gz')

    #MRI data read
    arr1, img_affine, spacing = load_vol('test_vol.nii.gz')
    print(arr1.shape, img_affine, spacing)
