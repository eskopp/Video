"""Checks of the transformations, run before every render."""

import numpy as np

from transforms import (
    cartesian_to_cylindrical,
    cartesian_to_polar,
    cartesian_to_spherical,
    cylinder_reach,
    cylindrical_to_cartesian,
    polar_to_cartesian,
    spherical_to_cartesian,
)

rng = np.random.default_rng(1)


def check_polar_round_trip():
    x, y = rng.uniform(-10, 10, (2, 10_000))
    np.testing.assert_allclose(polar_to_cartesian(*cartesian_to_polar(x, y)), (x, y))


def check_all_quadrants_and_axes():
    cases = {
        (1, 1): 45,
        (-1, 1): 135,
        (-1, -1): -135,
        (1, -1): -45,
        (1, 0): 0,
        (0, 1): 90,
        (-1, 0): 180,
        (0, -1): -90,
        (0, 0): 0,
    }
    for (x, y), degrees in cases.items():
        assert np.isclose(np.degrees(cartesian_to_polar(x, y)[1]), degrees), (x, y)


def check_example_of_the_film():
    rho, phi = cartesian_to_polar(2.4, 1.8)
    assert np.isclose(rho, 3) and np.isclose(np.degrees(phi), 36.87, atol=0.01)


def check_cylindrical_round_trip():
    xyz = rng.uniform(-10, 10, (3, 10_000))
    back = cylindrical_to_cartesian(*cartesian_to_cylindrical(*xyz))
    np.testing.assert_allclose(back, xyz)


def check_spherical_round_trip_both_ways():
    xyz = rng.uniform(-10, 10, (3, 10_000))
    back = spherical_to_cartesian(*cartesian_to_spherical(*xyz))
    np.testing.assert_allclose(back, xyz)
    r = rng.uniform(0.1, 10, 10_000)
    theta = rng.uniform(0.01, np.pi - 0.01, 10_000)
    phi = rng.uniform(-np.pi + 0.01, np.pi, 10_000)
    again = cartesian_to_spherical(*spherical_to_cartesian(r, theta, phi))
    np.testing.assert_allclose(again, (r, theta, phi))


def check_spherical_special_cases():
    assert np.allclose(cartesian_to_spherical(0, 0, 0), (0, 0, 0))
    assert np.allclose(cartesian_to_spherical(0, 0, 2), (2, 0, 0))
    assert np.allclose(cartesian_to_spherical(0, 0, -2), (2, np.pi, 0))
    assert np.allclose(cartesian_to_spherical(0, -2, 0), (2, np.pi / 2, -np.pi / 2))


def check_reach_ends_on_the_cylinder():
    radius, height = 4, 14 / 3
    theta = np.linspace(0, np.pi, 1001)
    x, _, z = spherical_to_cartesian(cylinder_reach(theta, radius, height), theta, 0)
    on_cap = np.isclose(np.abs(z), height / 2)
    on_side = np.isclose(x, radius)
    assert np.all(on_cap | on_side)
    assert np.all(np.abs(z) <= height / 2 + 1e-9) and np.all(x <= radius + 1e-9)


def check_edge_angle():
    radius, height = 4, 14 / 3
    edge = np.arctan(2 * radius / height)
    assert np.isclose((height / 2) / np.cos(edge), radius / np.sin(edge))


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("check_"):
            check()
            print("ok", name)
