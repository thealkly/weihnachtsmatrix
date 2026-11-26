#!/usr/bin/env python3
"""Installiert einen zwinkernden Weihnachtsmann auf der 19x20-WLED-Matrix."""

import argparse
import json
import time
import urllib.request
from pathlib import Path


W, H = 19, 20
ROWS = [
    "........RRRR.......",
    "......RRRRRRRR.....",
    ".....RRRRRRRRRRR...",
    "....RRRRRRRRRRRRRWW",
    "....RRRRRRRRRRRRRWW",
    "...WWWWWWWWWWWWW...",
    "...WWWWWWWWWWWWW...",
    "....SSSSSSSSSSS....",
    "....SSKKSSSKKSS....",
    "....SPSSSSSSSPS....",
    "...WSSSSNNNSSSSW...",
    "...WWWWWWWWWWWWW...",
    "...WWWWWMMMWWWWW...",
    "...WWWWWWWWWWWWW...",
    "....WWWWWWWWWWW....",
    ".....WWWWWWWWW.....",
    "......WWWWWWW......",
    ".......WWWWW.......",
    "........WWW........",
    ".........W.........",
]
COLORS = {
    ".": "000000", "K": "000000", "R": "FF0000",
    "W": "FFFFFF", "S": "FFB080", "N": "FF3030", "M": "600008",
    "P": "FF7070",
}


def frame(wink=False):
    rows = ROWS.copy()
    if wink:
        # rechtes Auge zu: eine Zeile tiefer, als Strich
        rows[8] = "....SSKKSSSSSSS...."
        rows[9] = "....SPSSSSSKKPS...."
    assert len(rows) == H and all(len(row) == W for row in rows), [len(r) for r in rows]
    return [COLORS[pixel] for row in rows for pixel in row]


def image_preset(name, wink=False):
    return {
        "n": name, "on": True, "bri": 255, "transition": 0, "mainseg": 0,
        "nl": {"on": False},
        "seg": [{
            "id": 0, "start": 0, "stop": W, "startY": 0, "stopY": H,
            "grp": 1, "spc": 0, "of": 0, "on": True, "bri": 255,
            "fx": 0, "pal": 0, "frz": False, "rev": False, "mi": False,
            "rY": False, "mY": False, "tp": False, "m12": 0,
            "i": frame(wink),
        }],
    }


def presets():
    return {
        "9": image_preset("09 Weihnachtsmann"),
        "10": image_preset("10 Weihnachtsmann zwinkert", True),
        "11": {
            "n": "11 Weihnachtsmann animiert", "on": True,
            "playlist": {
                "ps": [9, 10], "dur": [40, 3],
                "transition": [0, 0], "repeat": 0, "end": 9,
            },
        },
    }


def request(host, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        f"http://{host}{path}", data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="192.168.1.85")
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    items = presets()
    output = Path(__file__).with_name("wled-weihnachtsmann-presets.json")
    output.write_text(json.dumps(items, indent=2) + "\n")
    if not args.install:
        print(output)
        return

    info = request(args.host, "/json/info")
    assert info["leds"].get("matrix") == {"w": W, "h": H}
    existing = request(args.host, "/presets.json")
    for key, value in items.items():
        if key in existing and existing[key].get("n") != value["n"]:  # nur eigene überschreiben
            raise RuntimeError(f"Preset {key} ist bereits belegt")
    folder = Path(__file__).parent / "backups" / "santa"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = folder / f"presets-before-{time.time_ns()}.json"
    backup.write_text(json.dumps(existing, indent=2) + "\n")
    backup.chmod(0o600)
    for key, value in items.items():
        payload = dict(value, psave=int(key), o=True)
        if key == "11":
            payload["bootps"] = 11
        result = request(args.host, "/json/state", payload)
        assert result.get("success"), result
        time.sleep(.4)
    saved = request(args.host, "/presets.json")
    for key in ("9", "10"):
        assert saved[key]["seg"][0]["i"] == items[key]["seg"][0]["i"]
    assert saved["11"]["playlist"]["ps"] == [9, 10]
    assert all(key in saved for key in existing)
    assert request(args.host, "/json/state", {"ps": 11}).get("success")
    print("Presets 9/10/11 gespeichert; Animation und Startpreset 11 aktiviert.")


if __name__ == "__main__":
    main()
