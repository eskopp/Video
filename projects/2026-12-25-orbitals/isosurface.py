"""Surfaces of constant |psi|^2 that enclose a given probability."""

from functools import lru_cache

import numpy as np
from skimage.measure import find_contours, marching_cubes

from physics import psi, radial_density, split


@lru_cache(maxsize=None)
def grid_reach(name):
    r = np.linspace(0, 80, 16000)
    cumulative = np.cumsum(radial_density(split(name)[0], r))
    return float(np.interp(0.997, cumulative / cumulative[-1], r))


@lru_cache(maxsize=4)
def density_grid(name, points):
    axis = np.linspace(-grid_reach(name), grid_reach(name), points)
    x, y, z = np.meshgrid(axis, axis, axis, indexing="ij")
    return axis, psi(name, x, y, z) ** 2


@lru_cache(maxsize=None)
def isovalue(name, probability, points=96):
    density = np.sort(density_grid(name, points)[1].ravel())[::-1]
    cumulative = np.cumsum(density) / density.sum()
    return float(density[np.searchsorted(cumulative, probability)])


@lru_cache(maxsize=None)
def surface(name, probability=0.9, points=72):
    """Vertices, outward normals, faces and the sign of psi at every vertex."""
    axis, density = density_grid(name, points)
    spacing = axis[1] - axis[0]
    level = isovalue(name, probability)
    field = density / level - 1
    vertices, faces, _, _ = marching_cubes(
        field, 0, spacing=(spacing,) * 3, gradient_direction="descent"
    )
    vertices += axis[0]

    # Normals straight from the wave function, without the steps of the grid.
    step = 1e-3 * spacing
    gradient = np.column_stack(
        [
            psi(name, *(vertices + offset).T) ** 2
            - psi(name, *(vertices - offset).T) ** 2
            for offset in np.eye(3) * step
        ]
    )
    length = np.linalg.norm(gradient, axis=1, keepdims=True)
    normals = -gradient / np.where(length == 0, 1, length)
    inside = vertices - 0.6 * spacing * normals
    corners = vertices[faces]
    flat = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    if np.sum(flat * normals[faces].sum(axis=1)) < 0:
        faces = faces[:, ::-1]
    signs = np.sign(psi(name, *inside.T))
    return vertices, normals, faces, signs


@lru_cache(maxsize=None)
def cross_section(name, probability=0.9, points=700):
    """Outlines in the x-z plane of the regions with positive and negative psi."""
    reach = grid_reach(name)
    axis = np.linspace(-reach, reach, points)
    x, z = np.meshgrid(axis, axis, indexing="ij")
    values = psi(name, x, 0 * x, z)
    threshold = np.sqrt(isovalue(name, probability))
    outlines = {}
    for sign in (1, -1):
        contours = find_contours(sign * values, threshold)
        outlines[sign] = [axis[0] + c * (axis[1] - axis[0]) for c in contours]
    return outlines
