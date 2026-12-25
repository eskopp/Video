"""Match plant names against the German Red List and protection ordinance."""

import xml.etree.ElementTree as ET

import pandas as pd

from paths import DOWNLOADS

# all orchids are protected through EU regulation 338/97, not through the ordinance
ORCHIDS = set(
    "Anacamptis Cephalanthera Corallorhiza Cypripedium Dactylorhiza Epipactis "
    "Goodyera Gymnadenia Himantoglossum Neotinea Neottia Ophrys Orchis Platanthera".split()
)
# genus entries that only cover European species
EUROPEAN_ONLY = {"Aquilegia canadensis"}


def binomial(name):
    words = str(name).replace("×", "").replace("-", "").split()
    return " ".join(words[:2])


def red_list():
    table = next((DOWNLOADS / "rl").glob("02_*.xlsx"))
    data = pd.read_excel(table)
    entries = {}
    for _, row in data.iterrows():
        entries.setdefault(binomial(row["Name"]), row)
    for _, row in data.dropna(subset=["Synonyme"]).iterrows():
        for synonym in str(row["Synonyme"]).split(";"):
            entries.setdefault(binomial(synonym.strip()), row)
    return entries


def protected_names():
    tree = ET.parse(next((DOWNLOADS / "bartschv").glob("*.xml")))
    species, genera, plants = set(), set(), False
    for norm in tree.getroot().iter("norm"):
        if norm.findtext(".//enbez") != "Anlage 1":
            continue
        for row in norm.iter("row"):
            first = "".join(next(row.iter("entry")).itertext()).strip()
            plants = plants or first == "Flora"
            if not plants or not first:
                continue
            if " spp." in first:
                genera.add(first.split()[0])
            else:
                species.add(binomial(first))
    return species, genera


def classify(names):
    entries = red_list()
    species, genera = protected_names()
    rows = []
    for name in names:
        key = binomial(name)
        genus = name.split()[0]
        entry = entries.get(key)
        rows.append(
            {
                "species": name,
                "german": None if entry is None else entry["Deutscher Name"],
                "category": None if entry is None else str(entry["RL Kat."]),
                "status": None if entry is None else str(entry["RL Status"]),
                "protected": key in species
                or (genus in genera | ORCHIDS and name not in EUROPEAN_ONLY),
            }
        )
    return pd.DataFrame(rows)
