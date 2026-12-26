"""Coordinate transformations, independent of any drawing."""

import numpy as np


def cartesian_to_polar(x, y):
    """rho >= 0 and phi in (-pi, pi]; phi is set to 0 at the origin."""
    return np.hypot(x, y), np.arctan2(y, x)


def polar_to_cartesian(rho, phi):
    return rho * np.cos(phi), rho * np.sin(phi)
