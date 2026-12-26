"""Coordinate transformations, independent of any drawing."""

import numpy as np


def cartesian_to_polar(x, y):
    """rho >= 0 and phi in (-pi, pi]; phi is set to 0 at the origin."""
    return np.hypot(x, y), np.arctan2(y, x)


def polar_to_cartesian(rho, phi):
    return rho * np.cos(phi), rho * np.sin(phi)


def cartesian_to_cylindrical(x, y, z):
    return (*cartesian_to_polar(x, y), z)


def cylindrical_to_cartesian(rho, phi, z):
    return (*polar_to_cartesian(rho, phi), z)


def cartesian_to_spherical(x, y, z):
    """r, polar angle theta from +z, azimuth phi; both angles are 0 at the origin."""
    r = np.sqrt(x**2 + y**2 + z**2)
    theta = np.arccos(np.clip(np.divide(z, np.where(r == 0, 1, r)), -1, 1))
    theta = np.where(r == 0, 0, theta)
    return r, theta, np.arctan2(y, x)


def spherical_to_cartesian(r, theta, phi):
    return (
        r * np.sin(theta) * np.cos(phi),
        r * np.sin(theta) * np.sin(phi),
        r * np.cos(theta),
    )


def cylinder_reach(theta, radius, height):
    """Largest r inside a centred cylinder in the direction theta."""
    with np.errstate(divide="ignore"):
        cap = (height / 2) / np.abs(np.cos(theta))
        side = radius / np.abs(np.sin(theta))
    return np.minimum(cap, side)
