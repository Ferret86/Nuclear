# BW-9 „BOLLWERK“ (Version 2) – schwerer Kampf-Mech mit offenem Nuklearkern

Gigantischer, massiger, zweibeiniger Kampfroboter, ca. **34 m hoch**. Eigener Entwurf im Stil
schwerer Mech-Spiele, kein Nachbau eines bestehenden Designs. Komplett prozedural erzeugt.

## Nuklearkern (Rücken)

- Frei liegender, 10 m hoher Reaktor: weiß glühendes Zentrum, cyanfarbener Kernzylinder, Glasmantel
- 8 grün leuchtende Brennstäbe, 14 Käfigstreben, Ringe, diagonale Schutzbügel
- Endkappen mit Schraubenkränzen und Warnstreifen, Ventilblöcke
- Kühlmittelleitungen (gelb/dunkel) über die Schultern und ins Becken, Kabelbündel zum Torso
- Strahlungswarnzeichen und die Aufschrift „GEFAHR STRAHLUNG“
- Der Kern beleuchtet die Umgebung (12 Lichtquellen zwischen Glas und Käfig). Nachts wirft er das
  Käfigmuster auf den Mech.

## Körper

- **Torso:** breiter, facettierter Keil, verschraubte Zusatzpanzerplatten mit Nieten, dreigeteilte
  Cockpitscheibe, Stirnpanzer mit 4 Scheinwerfern, Sensorbatterie am Bug, Seitentorsos mit
  Lüftungsgittern, Nebelwerfer-Batterien, Wartungsleitern, Positionslichtern, Dachgeländer,
  Radarkuppel, 3 Antennen, Torso-Drehkranz
- **Becken:** Hüftaktuatoren mit Schraubenkränzen, je drei überlappende Schurzplatten, Frontschurz
- **Linke Schulter:** Raketenwerfer 5×4 mit Gefechtsköpfen, Schutzklappe, Lüftung
- **Rechte Schulter:** Drehturm mit Zwillings-Maschinenkanone, gelochten Laufmänteln,
  Mündungsbremsen, Munitionszuführung, Scheinwerfern
- **Arme:** Schulterpanzer, Doppelhydraulik, Kabelbündel. Links eine sechsläufige Gatling-Kanone mit
  Trommel, rechts eine Schienenkanone mit 11 Kupferspulen und leuchtenden Schienen
- **Beine:** Oberschenkel 4 × 4,4 m, große Kniepanzer, Schienbeinplatten, Doppelhydraulik,
  dreizehige Klauenfüße mit Zehenhydraulik, Stahlkrallen und Fersensporn
- **Lack:** dreifarbiges Tarnmuster, Panzergrau, rot-weiße Markierungen, „BW-9“, „BOLLWERK“, „07“

| Datei | Inhalt |
|---|---|
| `bollwerk9.blend` | Blender-Szene (Mech + Schlachtfeld) |
| `bollwerk9.glb` | Nur der Mech, für Godot |
| `../../../tools/blender/build_bollwerk.py` | Generator-Skript |

## Neu erzeugen

```bash
blender -b -P tools/blender/build_bollwerk.py -- \
  --blend assets/models/bollwerk9/bollwerk9.blend \
  --glb   assets/models/bollwerk9/bollwerk9.glb \
  --render renders/bollwerk9_hero.png --samples 256 --res 1600 900 --shot hero
```

Kameras (`--shot`): `hero`, `reaktor` (schräg von hinten), `front`, `side`, `nacht`.

## Hierarchie

```
BOLLWERK9 (Root)
└── Becken
    ├── Torso (Drehkranz)
    │   ├── Reaktor              ← offener Nuklearkern
    │   ├── Raketenwerfer_L
    │   ├── Kanonenturm_R
    │   ├── Oberarm_L ── Gatling_L
    │   └── Oberarm_R ── Schienenkanone_R
    └── Huefte_L/R (Empty) ── Oberschenkel ── Unterschenkel ── Fuss
```

## Hinweise für Godot

- Den Kern in Godot mit einem emissiven Shader (pulsierend) plus `OmniLight3D` umsetzen.
  Zusammen mit Glow aus der Post-Processing-Stufe ergibt das den Look der Renders.
- Prozedurale Materialien (Tarnmuster, Abrieb, Rost) müssen gebacken oder als Shader nachgebaut werden.
