import urllib.request
import zipfile

from paths import ASSETS, DOWNLOADS, MAPS

LAYERS = [
    "50m/cultural/ne_50m_admin_0_countries",
    "10m/cultural/ne_10m_admin_0_countries",
    "10m/cultural/ne_10m_admin_1_states_provinces",
    "10m/cultural/ne_10m_populated_places",
]
PROTECTION = "https://www.gesetze-im-internet.de/bartschv_2005/xml.zip"
RED_LIST = (
    "https://www.rote-liste-zentrum.de/wp-content/uploads/"
    "Download_RoteListe_Farn-20und20Bluetenpflanzen_2018_20240820-1534.zip"
)


def fetch(url, target):
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "video-render"})
    with urllib.request.urlopen(request) as response:
        target.write_bytes(response.read())
    print("geladen:", target.name)


LOGO = (
    "https://floraincognita.de/wp-content/uploads/sites/4/2022/11/"
    "flora-incognita_logo_horizontal_RGB-e1669665654345.png"
)
fetch(LOGO, DOWNLOADS / "flora-incognita-logo.png")

for layer in LAYERS:
    name = f"{layer.split('/')[-1]}.zip"
    fetch(f"https://naciscdn.org/naturalearth/{layer}.zip", MAPS / name)

for url, archive, folder in [
    (PROTECTION, ASSETS / "law" / "bartschv.zip", "bartschv"),
    (RED_LIST, DOWNLOADS / "rl_pflanzen.zip", "rl"),
]:
    fetch(url, archive)
    with zipfile.ZipFile(archive) as content:
        content.extractall(DOWNLOADS / folder)
