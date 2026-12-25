import numpy as np

from isosurface import surface
from physics import RADIAL, radial_density

r = np.linspace(1e-4, 80, 400000)
dr = r[1] - r[0]

for shell in RADIAL:
    norm = np.sum(radial_density(shell, r)) * dr
    assert abs(norm - 1) < 1e-3, (shell, norm)

for shell, expected in [("2s", [2]), ("3s", [1.902, 7.098]), ("3p", [6])]:
    values = RADIAL[shell](r[r < 30])
    nodes = r[:-1][: len(values) - 1][np.diff(np.sign(values)) != 0]
    assert np.allclose(nodes, expected, atol=1e-2), (shell, nodes)

density = radial_density("1s", r)
assert abs(r[np.argmax(density)] - 1) < 1e-3
assert abs(np.sum(density[r < 2.661]) * dr - 0.9) < 1e-3
assert abs(np.sum(r * density) * dr - 1.5) < 1e-3

# Hydrogen ground state: the local energy of exp(-r) is -1/2 hartree everywhere.
wave = np.exp(-r)
u = r * wave
x = slice(1000, 40000)
local = (-0.5 * np.gradient(np.gradient(u, dr), dr) / u - 1 / r)[x]
assert np.allclose(local, -0.5, atol=1e-3)

vertices = surface("1s", 0.9, 64)[0]
assert np.allclose(np.linalg.norm(vertices, axis=1), 2.661, atol=0.05)

print("Physik geprüft")
