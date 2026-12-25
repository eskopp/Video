import urllib.request

from paths import MAPS

LAYERS = [
    "50m/cultural/ne_50m_admin_0_countries",
    "10m/cultural/ne_10m_admin_0_countries",
    "10m/cultural/ne_10m_admin_1_states_provinces",
    "10m/cultural/ne_10m_populated_places",
]

MAPS.mkdir(parents=True, exist_ok=True)
for layer in LAYERS:
    target = MAPS / f"{layer.split('/')[-1]}.zip"
    if not target.exists():
        request = urllib.request.Request(
            f"https://naciscdn.org/naturalearth/{layer}.zip",
            headers={"User-Agent": "video-render"},
        )
        with urllib.request.urlopen(request) as response:
            target.write_bytes(response.read())
        print("geladen:", target.name)
