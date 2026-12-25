"""Real hydrogen orbitals, lengths in units of the Bohr radius."""

import numpy as np

SQRT = np.sqrt

RADIAL = {
    "1s": lambda r: 2 * np.exp(-r),
    "2s": lambda r: (2 - r) * np.exp(-r / 2) / (2 * SQRT(2)),
    "2p": lambda r: r * np.exp(-r / 2) / (2 * SQRT(6)),
    "3s": lambda r: 2 / (81 * SQRT(3)) * (27 - 18 * r + 2 * r**2) * np.exp(-r / 3),
    "3p": lambda r: 4 / (81 * SQRT(6)) * (6 * r - r**2) * np.exp(-r / 3),
    "3d": lambda r: 4 / (81 * SQRT(30)) * r**2 * np.exp(-r / 3),
    "4f": lambda r: r**3 * np.exp(-r / 4) / (768 * SQRT(35)),
}

# Unnormalised angular parts on the unit sphere.
ANGULAR = {
    "": lambda x, y, z: np.ones_like(x),
    "x": lambda x, y, z: x,
    "y": lambda x, y, z: y,
    "z": lambda x, y, z: z,
    "xy": lambda x, y, z: x * y,
    "xz": lambda x, y, z: x * z,
    "yz": lambda x, y, z: y * z,
    "x2y2": lambda x, y, z: x**2 - y**2,
    "z2": lambda x, y, z: 3 * z**2 - 1,
    "z3": lambda x, y, z: z * (5 * z**2 - 3),
    "xz2": lambda x, y, z: x * (5 * z**2 - 1),
    "yz2": lambda x, y, z: y * (5 * z**2 - 1),
    "zx2y2": lambda x, y, z: z * (x**2 - y**2),
    "xyz": lambda x, y, z: x * y * z,
    "x3": lambda x, y, z: x * (x**2 - 3 * y**2),
    "y3": lambda x, y, z: y * (3 * x**2 - y**2),
}


def split(name):
    shell = name[:2]
    return shell, name[2:]


def radial_density(shell, r):
    return r**2 * RADIAL[shell](r) ** 2


def psi(name, x, y, z):
    shell, angular = split(name)
    r = np.sqrt(x**2 + y**2 + z**2)
    safe = np.where(r == 0, 1, r)
    return RADIAL[shell](r) * ANGULAR[angular](x / safe, y / safe, z / safe)


def sample(name, count, seed=1):
    """Positions distributed like |psi|^2 and the sign of psi at each of them."""
    rng = np.random.default_rng(seed)
    shell, angular = split(name)

    r_grid = np.linspace(0, 60, 12000)
    cumulative = np.cumsum(radial_density(shell, r_grid))
    r = np.interp(rng.random(count), cumulative / cumulative[-1], r_grid)

    directions = np.empty((0, 3))
    probe = rng.normal(size=(20000, 3))
    probe /= np.linalg.norm(probe, axis=1, keepdims=True)
    peak = np.max(ANGULAR[angular](*probe.T) ** 2) * 1.01
    while len(directions) < count:
        trial = rng.normal(size=(count, 3))
        trial /= np.linalg.norm(trial, axis=1, keepdims=True)
        keep = rng.random(count) * peak < ANGULAR[angular](*trial.T) ** 2
        directions = np.vstack([directions, trial[keep]])

    xyz = directions[:count] * r[:, None]
    return xyz, np.sign(psi(name, *xyz.T))


def sample_slice(count, seed=2):
    """1s positions inside a thin slice through the nucleus (x-z plane)."""
    rng = np.random.default_rng(seed)
    r = rng.gamma(shape=2, scale=0.5, size=count)
    angle = rng.random(count) * 2 * np.pi
    return np.column_stack([r * np.cos(angle), np.zeros(count), r * np.sin(angle)])
