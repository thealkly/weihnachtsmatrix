# Weihnachtsmatrix im Garten

Die Projektdateien zu meiner Pixel-Matrix für den Garten: 19 × 20 Bildpunkte aus vier ganz normalen Lichterketten,
gesteuert mit WLED, eingebunden in Home Assistant und bedient über eine Akku-Fernbedienung mit ESPHome
(Waveshare ESP32-S3-Touch-LCD-4).

Die ausführliche Anleitung mit Rahmenbau, Strommessung, Einstellungen und allen Fehlern, die ich dabei gemacht habe,
steht im kostenlosen Bauplan als PDF: **[alkly.de/weihnachtsmatrix-bauplan](https://alkly.de/weihnachtsmatrix-bauplan/)**.
Dieses Repo enthält nur die Dateien. Ohne den Bauplan fehlt dir der Zusammenhang.

Alex Kly · [alkly.de](https://alkly.de) · [YouTube](https://www.youtube.com/@alkly)

## Die Dateien

| Datei | Inhalt |
|---|---|
| `weihnachtsmann.py` | Weihnachtsmann, Presets 9 bis 11 (`--install` spielt sie auf) |
| `motive.py` | alle anderen Motive und Schnee (`--install`, `--preview bild.png`) |
| `wled-ledmap-19x20.json` | die LED-Map für mein Raster |
| `wled-testbild-19x20.json` | das Testbild |
| `fernbedienung-waveshare4.yaml` | ESPHome-Konfiguration der Fernbedienung |
| `secrets.example.yaml` | Vorlage für deine eigene `secrets.yaml` |
| `output/motive-19x20.png` | Vorschau aller Motive |

Getestet mit WLED 0.15.1 auf einem Gledopto-Controller (ESP32), Stand 25. November 2026.

## Reihenfolge

1. **WLED einstellen.** LED-Typ WS281x, Datenpin 16, Länge 398, die ersten 2 LEDs überspringen. 2D-Matrix mit
   1 Panel, Breite 19, Höhe 20, Start unten rechts, waagrecht, Schlangenlinie an. Bei einem anderen Raster passt du
   die Werte an, siehe Bauplan Kapitel 5.
2. **LED-Map hochladen.** Die Datei muss auf dem WLED `ledmap.json` heißen:

   ```bash
   curl -F "data=@wled-ledmap-19x20.json;filename=/ledmap.json" http://<WLED-IP>/upload
   ```

   Danach WLED neu starten.
3. **Testbild prüfen.** Rand grün, oben links rot, oben rechts blau, unten links gelb, unten rechts magenta, Rest grau.
   Stimmen die Ecken und ist der grüne Rand gerade, passt die Zuordnung. Erst dann Motive aufspielen.
4. **Motive aufspielen.** Oben in `motive.py` und `weihnachtsmann.py` die IP-Adresse deines WLED eintragen, dann:

   ```bash
   python3 weihnachtsmann.py --install
   python3 motive.py --install
   python3 motive.py --preview vorschau.png   # nur Vorschau, schickt nichts an WLED
   ```

   Danach die `presets.json` vom WLED herunterladen und prüfen (siehe Fallen).
5. **Home Assistant.** WLED-Integration einbinden. Die Motive startest du über die Selects für Voreinstellung
   (Standbilder) und Wiedergabeliste (Animationen).
6. **Fernbedienung flashen.** `secrets.example.yaml` nach `secrets.yaml` kopieren und ausfüllen. Oben in
   `fernbedienung-waveshare4.yaml` die Entity-Namen und Motive an deine Presets anpassen. Erstes Flashen per USB-C,
   danach per OTA.

## 3D Druck Dateien sind Teil meiner Macherwerkstatt.
Hier findest du mehr Infos, falls du Hilfe benötigst oder die 3D Druck Dateien:
https://alkly.de/macherwerkstatt/

## Die Fallen, in die ich getappt bin

- **LED-Map immer vollständig.** Liegt eine `ledmap.json` auf dem WLED, baut WLED 0.15 die Matrix beim Start nicht
  mehr selbst auf. Fehlen `width` und `height`, steht die Matrix nach dem Neustart auf 398 × 1.
- **`presets.json` prüfen.** Beim Speichern vieler Presets ging bei mir zweimal ein einzelnes Byte kaputt. Datei nach
  jedem Speichern herunterladen und prüfen. Ist sie kaputt, repariert als Ganzes über `/upload` hochladen.
- **Home-Assistant-Aktionen erlauben.** In Home Assistant beim ESPHome-Gerät „Diesem Gerät erlauben,
  Home-Assistant-Aktionen auszuführen“ einschalten. Sonst passiert beim Tippen auf der Fernbedienung nichts.
- **Vor dem OTA „Automatisch ausschalten“ aus.** Im Akkubetrieb schaltet sich die Fernbedienung sonst mitten im Update ab.
- **Nach dem OTA `compiled on` im Log prüfen.** So siehst du, ob wirklich die neue Firmware läuft.

Die übrigen Eigenheiten des Waveshare 4" (Summer, Touch nach Reset, Backlight) stehen im Bauplan in Kapitel 9.

## Sicherheit

Arbeite nur an der 5-V-Seite und verwende ein fertiges, geprüftes Netzteil. Arbeiten an 230 V gehören in die Hände
einer Elektrofachkraft. Draußen gehören Netzteil und Controller in eine wettergeschützte Box und an eine Steckdose mit
FI-Schutzschalter. Miss den Strom deiner Ketten selbst, bevor du in WLED die Strombegrenzung abschaltest.
Der Nachbau erfolgt auf eigene Verantwortung.

## Lizenz und Hinweise

Der Code in diesem Repo steht unter der MIT-Lizenz (siehe `LICENSE`). Du darfst ihn für deine eigenen Projekte frei
verwenden und anpassen. Der Bauplan selbst (Texte, Grafiken, PDF) ist nicht Teil dieses Repos und bleibt © 2026 Alex Kly.

Home Assistant, ESPHome, WLED, Waveshare, Gledopto und alle weiteren genannten Namen sind Marken ihrer jeweiligen
Inhaber. Beim Programmieren der Skripte und der Fernbedienung hat mir Claude geholfen, eine KI von Anthropic.

Impressum: [alkly.de/impressum](https://alkly.de/impressum/)
