#!/usr/bin/env python3
"""Weitere Weihnachtsmotive als Presets 12-24 und 26-29 (Schnee, Rentier) für die 19x20-WLED-Matrix.

Ohne --install wird nur wled-motive-presets.json geschrieben.
--preview PFAD rendert zusätzlich eine Vorschau als PNG (braucht Pillow).
"""

import argparse
import json
import time
from pathlib import Path

from weihnachtsmann import request

COLORS = {
    ".": "000000", "K": "000000",
    "R": "FF0000", "W": "FFFFFF", "G": "00C030", "Y": "FFA000",
    "B": "3090FF", "O": "FF5000", "M": "602000", "P": "FF1040",
    "S": "FFB080", "N": "A05020", "T": "D0A060", "D": "300000",
}

W, H = 19, 20


def c(*rows):
    """Zeilen mittig auf 19 Pixel auffüllen, oben/unten mit Leerzeilen auf 20."""
    out = []
    for row in rows:
        if not row:
            row = "." * W
        if len(row) < W:
            assert (W - len(row)) % 2 == 0, row
            pad = "." * ((W - len(row)) // 2)
            row = pad + row + pad
        out.append(row)
    assert len(out) <= H
    return out + ["." * W] * (H - len(out))


TANNE = c(
    "Y",
    "YYY",
    "Y",
    "G",
    "GGG",
    "GGRGG",
    "GGGGGGG",
    "GGBGGGGGG",
    "GGGGYGG",
    "GGGGGGGGG",
    "GGYGGGGGRGG",
    "GGGGGGBGGGGGG",
    "GGGGGGGGG",
    "GGRGGGGGGBG",
    "GGGGGGGYGGGGG",
    "GGBGGGGGGGGGRGG",
    "GGGGGGGYGGGGGGGGG",
    "MMM",
    "MMM",
    "PPPPPPP",
)


def tausche(rows, paare):
    tabelle = str.maketrans(paare)
    return [row.translate(tabelle) for row in rows]


KERZE_KOERPER = c(
    "", "", "", "", "", "", "",
    "M",
    "RRRRR",
    "RWRRR",
    "RWRRR",
    "RRRRR",
    "RWRRR",
    "RRRRR",
    "RRRRR",
    "RRRRR",
    "RRRRR",
    "RRRRR",
    "GGGGRRRGGGG",
    "GGGGGGGGGGGGG",
)


def kerze(*flamme):
    rows = list(KERZE_KOERPER)
    for i, row in enumerate(flamme):
        rows[i] = row
    return rows


MOTIVE = {
    "tannenbaum": TANNE,
    "tannenbaum_b": tausche(TANNE, {"R": "B", "B": "R", "Y": "W"}),
    "stern": c(
        "",
        "Y",
        "Y",
        "YYY",
        "YYY",
        "YYYYY",
        "YYYYYYYYYYYYYYYYYYY",
        "YYYYYYYYYYYYYYYYY",
        "YYYYYYYYYYYYYYY",
        "YYYYYYWYYYYYY",
        "YYYYYWWWYYYYY",
        "YYYYYYWYYYYYY",
        "YYYYYYYYYYYYYYY",
        "YYYYYY...YYYYYY",
        "YYYYY.....YYYYY",
        "YYYYY.......YYYYY",
        "YYYY.........YYYY",
        "YYY...........YYY",
        "YY.............YY",
    ),
    "schneemann": c(
        "RRRRR",
        "RRRRR",
        "RRRRR",
        "RRRRRRRRR",
        "WWWWW",
        "WWWWWWW",
        "WKWWWKW",
        "WWWOWWW",
        "WKKKW",
        "GGGGGGGGG",
        "WWWWWWWWW",
        "WWWWWWWWWWW",
        "WWWWWWKWWWWWW",
        "WWWWWWWWWWWWWWW",
        "WWWWWWWKWWWWWWW",
        "WWWWWWWWWWWWWWW",
        "WWWWWWWKWWWWWWW",
        "WWWWWWWWWWWWW",
        "WWWWWWWWWWW",
    ),
    "geschenk": c(
        "YYY.....YYY",
        "Y..YY.YY..Y",
        ".YY..Y..YY.",
        "PPPPPPPPYYYPPPPPPPP",
        "PPPPPPPPYYYPPPPPPPP",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "YYYYYYYYYYYYYYYYY",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
        "RRRRRRRYYYRRRRRRR",
    ),
    "herz": c(
        "",
        "PPP.......PPP",
        "PPPPP.....PPPPP",
        "PPWWPPP...PPPPPPP",
        "PPWPPPPPP.PPPPPPPPP",
        "PPPPPPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPP",
        "PPPPPPPPPPP",
        "PPPPPPPPP",
        "PPPPPPP",
        "PPPPP",
        "PPP",
        "P",
    ),
    "kerze": kerze(
        ".........Y.........",
        "........YYY........",
        "........YWY........",
        ".......YYWYY.......",
        ".......YOOOY.......",
        "........OOO........",
    ),
    "kerze_b": kerze(
        "........Y..........",
        ".......YYY.........",
        ".......YWY.........",
        ".......YYWYY.......",
        ".......YOOOY.......",
        "........OOO........",
    ),
    "kerze_c": kerze(
        ".........Y.........",
        ".........Y.........",
        "........YYY........",
        "........YWY........",
        ".......YYWYY.......",
        "........OOO........",
    ),
}


def schneeflocke():
    g = [["."] * W for _ in range(H)]
    cx, cy, r = 9, 9, 9

    def setze(x, y, f="B"):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = f

    for d in range(-r, r + 1):
        setze(cx + d, cy)          # waagrecht
        setze(cx, cy + d)          # senkrecht
        if abs(d) <= 6:
            setze(cx + d, cy + d)  # Diagonalen
            setze(cx + d, cy - d)
    # Zweige an den vier Hauptarmen
    for s in (-1, 1):
        for a in (5, 7):
            b = 2 if a == 5 else 1
            for k in range(1, b + 1):
                setze(cx + s * (a + k), cy - k); setze(cx + s * (a + k), cy + k)
                setze(cx - k, cy + s * (a + k)); setze(cx + k, cy + s * (a + k))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            setze(cx + dx, cy + dy, "W")
    return ["".join(row) for row in g]


MOTIVE["schneeflocke"] = schneeflocke()

RENTIER = [
    "T...T..T...........",
    "T...T..T...........",
    ".TTTTTTT...........",
    "....TT.............",
    "....NNNN...........",
    "...NNNKN...........",
    ".NNNNNNNN..........",
    "RRNNNNNNN..........",
    ".NNNNNNN...........",
    ".....GYGG..........",
    ".....NNNN..........",
    ".....NNNNNNNNNNNN..",
    ".....NNNNNNNNNNNNNW",
    ".....NWWWWWWWWWNNN.",
    "......NNNNNNNNNNN..",
    "......N..N....N..N.",
    "......N..N....N..N.",
    "......N..N....N..N.",
    "......M..M....M..M.",
    "...................",
]
MOTIVE["rentier"] = RENTIER
MOTIVE["rentier_b"] = tausche(RENTIER, {"R": "D"})  # Nase aus


def pixels(rows):
    assert len(rows) == H and all(len(row) == W for row in rows), [len(r) for r in rows]
    return [COLORS[p] for row in rows for p in row]


def image_preset(name, rows):
    return {
        "n": name, "on": True, "bri": 255, "transition": 0, "mainseg": 0,
        "nl": {"on": False},
        "seg": [{
            "id": 0, "start": 0, "stop": W, "startY": 0, "stopY": H,
            "grp": 1, "spc": 0, "of": 0, "on": True, "bri": 255,
            "fx": 0, "pal": 0, "frz": False, "rev": False, "mi": False,
            "rY": False, "mY": False, "tp": False, "m12": 0,
            "i": pixels(rows),
        }],
    }


def playlist(name, ps, dur):
    return {
        "n": name, "on": True,
        "playlist": {"ps": ps, "dur": dur, "transition": [0] * len(ps),
                     "repeat": 0, "end": ps[0]},
    }


def presets():
    m = MOTIVE
    return {
        "12": image_preset("12 Tannenbaum", m["tannenbaum"]),
        "13": image_preset("13 Tannenbaum Kugeln", m["tannenbaum_b"]),
        "14": playlist("14 Tannenbaum animiert", [12, 13], [10, 10]),
        "15": image_preset("15 Stern", m["stern"]),
        "16": image_preset("16 Schneeflocke", m["schneeflocke"]),
        "17": image_preset("17 Schneemann", m["schneemann"]),
        "18": image_preset("18 Geschenk", m["geschenk"]),
        "19": image_preset("19 Herz", m["herz"]),
        "20": image_preset("20 Kerze", m["kerze"]),
        "21": image_preset("21 Kerze B", m["kerze_b"]),
        "22": image_preset("22 Kerze C", m["kerze_c"]),
        "23": playlist("23 Kerze flackert", [20, 21, 20, 22], [5, 3, 6, 2]),
        # dur in Zehntelsekunden: jedes Motiv 10 s
        "24": playlist("24 Diashow alle Motive",
                       [9, 12, 15, 16, 17, 18, 19, 20, 26, 27], [100] * 10),
        "26": schnee_preset("26 Schnee"),
        "27": image_preset("27 Rentier", m["rentier"]),
        "28": image_preset("28 Rentier Nase aus", m["rentier_b"]),
        "29": playlist("29 Rentier animiert", [27, 28], [15, 5]),
    }


def schnee_preset(name):
    """Fallende Flocken: 2D-Effekt Matrix (153), weiß mit kurzer, blasser Spur."""
    return {
        "n": name, "on": True, "bri": 200, "transition": 0, "mainseg": 0,
        "nl": {"on": False},
        "seg": [{
            "id": 0, "start": 0, "stop": W, "startY": 0, "stopY": H,
            "grp": 1, "spc": 0, "of": 0, "on": True, "bri": 255,
            "fx": 153, "sx": 40, "ix": 70, "c1": 40, "o1": True,
            "pal": 0, "frz": False, "rev": False, "mi": False,
            "rY": False, "mY": False, "tp": False, "m12": 0,
            "col": [[255, 255, 255], [40, 60, 110], [0, 0, 0]],
        }],
    }


def testpresets_anpassen(host):
    """Presets 1-8 (Farben, Effekte) auf das volle Raster ziehen."""
    vorhanden = request(host, "/presets.json")
    for key in ("1", "2", "3", "4", "5", "6", "8"):
        p = vorhanden.get(key)
        if not p or "seg" not in p:
            continue
        seg = [x for x in p["seg"] if x.get("stop", 0) > 0][:1]
        seg[0].update({"start": 0, "stop": W, "startY": 0, "stopY": H})
        neu = dict(p, seg=seg, psave=int(key), o=True)
        assert request(host, "/json/state", neu).get("success"), key
        time.sleep(.4)


def preview(path):
    from PIL import Image, ImageDraw
    names = ["tannenbaum", "tannenbaum_b", "stern", "schneeflocke",
             "schneemann", "geschenk", "herz", "kerze", "rentier"]
    cell, pad = 14, 20
    size = max(W, H) * cell
    img = Image.new("RGB", (4 * (size + pad) + pad, 3 * (size + pad) + pad),
                    (20, 24, 30))
    draw = ImageDraw.Draw(img)
    for n, name in enumerate(names):
        ox = pad + (n % 4) * (size + pad)
        oy = pad + (n // 4) * (size + pad)
        for i, color in enumerate(pixels(MOTIVE[name])):
            x, y = ox + (i % W) * cell, oy + (i // W) * cell
            rgb = tuple(int(color[k:k + 2], 16) for k in (0, 2, 4))
            if rgb == (0, 0, 0):
                rgb = (45, 52, 62)
                r = 3
            else:
                r = 8
            c = cell // 2
            draw.ellipse([x + c - r, y + c - r, x + c + r, y + c + r], fill=rgb)
    img.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="192.168.1.85")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--preview")
    args = parser.parse_args()
    items = presets()
    output = Path(__file__).with_name("wled-motive-presets.json")
    output.write_text(json.dumps(items, indent=2) + "\n")
    print(output)
    if args.preview:
        preview(args.preview)
        print(args.preview)
    if not args.install:
        return

    info = request(args.host, "/json/info")
    assert info["leds"].get("matrix") == {"w": W, "h": H}
    existing = request(args.host, "/presets.json")
    for key, value in items.items():
        if key in existing and existing[key].get("n") != value["n"]:
            raise RuntimeError(f"Preset {key} ist bereits belegt")
    folder = Path(__file__).parent / "backups" / "motive"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = folder / f"presets-before-{time.time_ns()}.json"
    backup.write_text(json.dumps(existing, indent=2) + "\n")
    backup.chmod(0o600)
    for key, value in items.items():
        result = request(args.host, "/json/state",
                         dict(value, psave=int(key), o=True))
        assert result.get("success"), result
        time.sleep(.4)
    saved = request(args.host, "/presets.json")
    for key, value in items.items():
        if "seg" in value and "i" in value["seg"][0]:
            assert saved[key]["seg"][0]["i"] == value["seg"][0]["i"], key
        elif "seg" in value:
            assert saved[key]["seg"][0]["fx"] == value["seg"][0]["fx"], key
        else:
            assert saved[key]["playlist"]["ps"] == value["playlist"]["ps"], key
    assert all(key in saved for key in existing)
    testpresets_anpassen(args.host)
    print("Presets 12-24 und 26-29 gespeichert, Presets 1-8 auf 19x20 gezogen.")


if __name__ == "__main__":
    main()
