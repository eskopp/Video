"""Recompute the full moon distances used in the videos from JPL Horizons."""

import urllib.parse
import urllib.request
from datetime import datetime

API = "https://ssd.jpl.nasa.gov/api/horizons.api"
MOON, SUN = "301", "10"


def ephemeris(body, quantities):
    parameters = {
        "format": "text",
        "COMMAND": f"'{body}'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": "'500@399'",
        "QUANTITIES": f"'{quantities}'",
        "START_TIME": "'2015-01-01'",
        "STOP_TIME": "'2036-01-01'",
        "STEP_SIZE": "'3 h'",
        "RANGE_UNITS": "'KM'",
        "CSV_FORMAT": "'YES'",
    }
    with urllib.request.urlopen(f"{API}?{urllib.parse.urlencode(parameters)}") as reply:
        body_text = reply.read().decode()
    for line in body_text.split("$$SOE\n")[1].split("$$EOE")[0].splitlines():
        cells = [cell.strip() for cell in line.split(",")]
        yield datetime.strptime(cells[0], "%Y-%b-%d %H:%M"), cells


def full_moons():
    sun = {time: float(cells[3]) for time, cells in ephemeris(SUN, "31")}
    moon = [
        (time, float(cells[3]), float(cells[5]))
        for time, cells in ephemeris(MOON, "20,31")
    ]
    for (time, distance, longitude), (later, next_distance, next_longitude) in zip(
        moon, moon[1:]
    ):
        before = (longitude - sun[time]) % 360 - 180
        after = (next_longitude - sun[later]) % 360 - 180
        if before < 0 <= after and after - before < 10:
            share = -before / (after - before)
            yield time + (later - time) * share, distance + (
                next_distance - distance
            ) * share


def main():
    moons = list(full_moons())
    print(f"Mittel 2015-2035: {sum(d for _, d in moons) / len(moons):.0f} km")
    for time, distance in moons:
        if time.year in (2026, 2027) or distance < 357_100:
            print(f"{time:%Y-%m-%d %H:%M} UT  {distance:.0f} km")


if __name__ == "__main__":
    main()
