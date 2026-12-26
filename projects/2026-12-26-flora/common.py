from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from manim import ImageMobject, Scene
from PIL import Image, ImageOps

from geo import Map, View, distance_km
from paths import DATA, LOCAL, MAPS

MONTHS = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()


def german_date(day):
    return f"{day.day}. {MONTHS[day.month - 1]} {day.year}"


def month(day):
    return f"{MONTHS[day.month - 1]} {day.year}"


@dataclass
class Station:
    name: str
    rows: pd.DataFrame
    cards: list
    mosaic: list
    end: str

    @property
    def count(self):
        return len(self.rows)

    @property
    def lon(self):
        return self.rows.lon.median()

    @property
    def lat(self):
        return self.rows.lat.median()

    def view(self, shift_x, shift_y):
        geo = self.rows.dropna(subset=["lat", "lon"])
        low, high = geo[["lon", "lat"]].quantile(0.02), geo[["lon", "lat"]].quantile(
            0.98
        )
        across = distance_km(low.lon, self.lat, high.lon, self.lat)
        along = distance_km(self.lon, low.lat, self.lon, high.lat)
        return View(
            self.lon, self.lat, max(800, across * 2.6, along * 2.4), shift_x, shift_y
        )


def photo(row, height):
    path = sorted(Path(row.folder).glob("*.jpg"))[0]
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    return ImageMobject(np.array(image)).scale_to_fit_height(height)


class DataScene(Scene):
    def get_moving_and_static_mobjects(self, animations):
        # counters swap their glyphs mid-animation, so nothing is static
        return list(self.mobjects), []

    def load(self):
        self.obs = pd.read_csv(DATA / "observations.csv", parse_dates=["time"])
        self.obs["stamp"] = self.obs.time.astype(str)
        self.stations = self.read_stations()
        areas = gpd.read_file(MAPS / "ne_10m_admin_0_countries.zip")
        visited = areas[areas.NAME_DE.isin(self.obs.country.dropna())].ADMIN
        self.geo = self.obs.dropna(subset=["lat", "lon"]).reset_index(drop=True)
        self.map = Map(self.geo, self.stations, set(visited))
        west_east = [s.lon for s in self.stations]
        south_north = [s.lat for s in self.stations]
        self.wide = View(
            (min(west_east) + max(west_east)) / 2,
            (min(south_north) + max(south_north)) / 2,
            distance_km(min(west_east), 45, max(west_east), 45) * 1.35,
            shift_y=0.6,
        )

    def read_stations(self):
        table = LOCAL / "stations.txt"
        if not table.exists():
            raise SystemExit(f"{table} fehlt, Format siehe storyboard.md")
        stations = []
        for line in table.read_text().splitlines():
            name, places, start, end, cards, mosaic = line.split("|")
            where = places.split(",")
            inside = self.obs.state.isin(where) | self.obs.country.isin(where)
            rows = self.obs[inside & self.obs.stamp.between(start, end + "z")]
            pick = lambda stamps: [
                next(self.obs[self.obs.stamp == s].itertuples())
                for s in stamps.split(";")
                if s
            ]
            stations.append(Station(name, rows, pick(cards), pick(mosaic), end + "z"))
        return stations
