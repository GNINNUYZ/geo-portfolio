#linear_insert_value
import nibabel as nib
import numpy as np

I, J, K = np.meshgrid(np.arange(32), np.arange(32), np.arange(32),indexing='ij')
ramp = I + 10*J + 100*K
ramp = np.array(ramp)

def libra_sample(x, y, z):
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    z0 = np.floor(z).astype(int)

    fx = x - x0
    fy = y - y0
    fz = z - z0

    A = (x0, y0, z0)
    B = (x0 + 1, y0, z0)
    C = (x0 + 1, y0 + 1, z0)
    D = (x0, y0 + 1, z0)
    E = (x0, y0, z0 + 1)
    F = (x0 + 1, y0, z0 + 1)
    G = (x0 + 1, y0 + 1, z0 + 1)
    H = (x0, y0 + 1, z0 + 1)

    wab = ramp[A]*(1-fx) + ramp[B]*(fx)
    wef = ramp[E]*(1-fx) + ramp[F]*(fx)
    whg = ramp[H]*(1-fx) + ramp[G]*(fx)
    wdc = ramp[D]*(1-fx) + ramp[C]*(fx)

    wabcd = wab * (1-fy) + wdc * fy
    wefgh = wef * (1-fy) + whg * fy

    wall =wabcd * (1-fz) + wefgh * fz
    return wall

a = libra_sample(12, 10, 10)
b = ramp[12, 10, 10]
assert np.allclose(a, b)

c = libra_sample(13, 10, 10)
d = ramp[13, 10, 10]
assert np.allclose(c, d)

e = libra_sample(13.5, 12.5, 11.5)
assert np.allclose(e, 1288.5)

I, J, K = np.meshgrid(np.arange(32), np.arange(32), np.arange(32), indexing='ij')
cx, cy, cz = 8, 30, 16
ra, rb, rc = 4, 6, 3
mask = ((I-cx)/ra)**2 + ((J-cy)/rb)**2 + ((K-cz)/rc)**2 <= 1
lab = mask.astype(int)

def near_insert(x, y, z):
    vx = round(x)
    vy = round(y)
    vz = round(z)
    return lab[vx, vy, vz]
f = near_insert(8, 30, 16)
print(a, b, c, d, e, f, np.unique(lab))