#qform_sform_check
import os, sys
import nibabel as nib
import numpy as np

def meta_data(path):
    img = nib.load(path)
    img = nib.as_closest_canonical(img)

    dtype = img.get_data_dtype() 
    arr = np.asarray(img.dataobj, dtype=np.float32)
    affine = img.affine
    spacing = img.header.get_zooms()[:3]

    print((arr.shape, dtype, nib.aff2axcodes(affine), spacing))
    
def check_form(path):
    img = nib.load(path)
    img = nib.as_closest_canonical(img)

    arr = np.asarray(img.dataobj, dtype=np.float32)
    affine1 = np.diag([1., 1, 1, 1])
    affine2 = np.diag([2., 2, 2, 1])
    img1 = nib.Nifti1Image(arr, affine1)
    img1.set_qform(affine2, code=2)
    img1.set_sform(affine1, code=2)

    nib.save(img1, 'conflict.nii.gz')

    img2 = nib.load('conflict.nii.gz')

    passed, total = 0, 0
    
    total += 1
    if img2.header['qform_code'] == 2 and img2.header['sform_code'] == 2:
        passed += 1

    total += 1
    if not np.allclose(img2.get_qform(), img2.get_sform()):
        passed += 1

    total += 1
    if np.allclose(img2.affine, img2.get_sform()):
        passed += 1

    total += 1
    if np.allclose(nib.as_closest_canonical(img2).affine, img2.affine):
        passed += 1

    return total, passed

if __name__ == "__main__":
    total, passed = check_form('vol.nii.gz')
    print(f'{passed} passed, {total-passed} failed')
    meta_data('vol.nii.gz')
    sys.exit(0 if passed == total else 1)