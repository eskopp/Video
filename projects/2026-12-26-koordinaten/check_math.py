"""Checks of the transformations, run before every render."""

import numpy as np

from transforms import cartesian_to_polar, polar_to_cartesian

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


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("check_"):
            check()
            print("ok", name)
