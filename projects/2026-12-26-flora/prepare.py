import os
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

from paths import DATA, MAPS
from species_lists import classify

TIME_FORMAT = "%Y-%m-%dT%H_%M_%SZ"


def species_name(value):
    if pd.isna(value) or value.startswith("Unbekannt"):
        return None
    name = value.replace(" agg.", "").replace(" (cultigen)", "").strip()
    return name if len(name.split()) >= 2 else None


def locate(points, layer, columns):
    areas = gpd.read_file(MAPS / layer)[columns + ["geometry"]]
    metric = "EPSG:3857"
    found = gpd.sjoin_nearest(
        points.to_crs(metric), areas.to_crs(metric), how="left", max_distance=20_000
    )
    return found[~found.index.duplicated()][columns]


def prepare(export):
    table = next(export.glob("flora_incognita_*.csv"))
    raw = pd.read_csv(table, sep=None, engine="python", encoding="utf-8-sig")
    time = pd.to_datetime(raw.date, format=TIME_FORMAT, errors="coerce")

    if time.isna().any():
        sys.exit("Zeilen ohne lesbaren Zeitstempel")
    if raw.duplicated().any() or time.duplicated().any():
        sys.exit("Doppelte Beobachtungen: gleiche Zeile oder gleicher Zeitstempel")

    obs = pd.DataFrame(
        {
            "time": time,
            "species": raw["scientific name"].map(species_name),
            "scientific": raw["scientific name"],
            "name": raw["name"],
            "score": raw.score,
            # about 1 km, so no exact place reaches the video
            "lat": raw.latitude.round(2),
            "lon": raw.longitude.round(2),
            "altitude": raw.altitude.round(-1),
            "folder": [str(export / d) for d in raw.date],
        }
    )
    obs["photos"] = [len(list(Path(f).glob("*.jpg"))) for f in obs.folder]

    geo = obs.dropna(subset=["lat", "lon"])
    points = gpd.GeoDataFrame(
        index=geo.index,
        geometry=gpd.points_from_xy(geo.lon, geo.lat),
        crs="EPSG:4326",
    )
    countries = locate(points, "ne_10m_admin_0_countries.zip", ["NAME_DE"])
    states = locate(points, "ne_10m_admin_1_states_provinces.zip", ["name_de"])
    obs["country"] = countries.NAME_DE
    obs["state"] = states.name_de

    shared_ids = raw.id[raw.id.duplicated(keep=False)]
    report = [
        "# Prüfbericht",
        f"Zeilen und Beobachtungen: {len(obs)}",
        f"Doppelte Zeilen oder Zeitstempel: 0",
        f"Verschiedene IDs: {raw.id.nunique()}; Zeilen mit geteilter ID: {len(shared_ids)}",
        "Die ID ist nicht eindeutig; gezählt wird jede Zeile mit eigenem Zeitstempel.",
        f"Ohne Koordinaten (nicht auf der Karte): {obs.lat.isna().sum()}",
        f"Ohne Art: {obs.species.isna().sum()}",
        f"Verschiedene Arten (beste Bestimmung der App): {obs.species.nunique()}",
        f"davon mit Treffsicherheit ab 80: {obs[obs.score >= 80].species.nunique()}",
        f"Alternative Bestimmungen (Spalte predictions, nicht gezählt): {raw.predictions.notna().sum()}",
        f"Beobachtungen ohne Foto: {(obs.photos == 0).sum()}",
    ]

    DATA.mkdir(parents=True, exist_ok=True)
    obs.sort_values("time").to_csv(DATA / "observations.csv", index=False)
    year = obs[obs.time.dt.year == obs.time.dt.year.max()].dropna(subset=["species"])
    lists = classify(sorted(year.species.unique()))
    lists.to_csv(DATA / "species.csv", index=False)
    german = lists[lists.species.isin(year[year.country == "Deutschland"].species)]
    report += [
        f"Arten in Deutschland im letzten Jahr: {len(german)}",
        f"davon in der Roten Liste gefunden: {german.category.notna().sum()}",
        f"davon besonders geschützt: {german.protected.sum()}",
    ]
    (DATA / "report.md").write_text("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    prepare(Path(os.environ["FLORA_DIR"]).expanduser().resolve())
