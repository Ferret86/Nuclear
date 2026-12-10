# BW-9 „BOLLWERK“ – schwerer Kampf-Mech

Gigantischer zweibeiniger Kampfroboter, ca. **30 m hoch**. Eigener Entwurf im Stil schwerer
Mech-Spiele, kein Nachbau eines bestehenden Designs. Komplett prozedural erzeugt.

- **Torso:** facettierter Keil aus konvexen Panzerplatten, Cockpitscheibe mit Rahmen,
  roter Sensor am Bug, Kühlschlitze, Nebelwerfer, Radarkuppel, Antenne, Reaktor mit Kühlrippen
- **Linke Schulter:** Raketenwerfer (4×3 Rohre mit Gefechtsköpfen, hochgeklappte Schutzklappe)
- **Rechte Schulter:** Drehturm mit Zwillings-Maschinenkanone, Mündungsbremsen, Munitionszuführung
- **Linker Arm:** sechsläufige Gatling-Kanone mit Munitionstrommel
- **Rechter Arm:** Schienenkanone mit Kondensatorblock, Kupferspulen und leuchtenden Schienen
- **Beine:** kantige Kniepanzer, Hydraulik, dreizehige Klauenfüße mit Stahlkrallen und Fersensporn
- **Lack:** dreifarbiges Tarnmuster, panzergraue Platten, rot-weiße Markierungen, Kennung „BW-9“ / „07“

| Datei | Inhalt |
|---|---|
| `bollwerk9.blend` | Blender-Szene (Mech + Schlachtfeld mit Ruinen, Kratern, Panzersperren) |
| `bollwerk9.glb` | Nur der Mech, für Godot |
| `../../../tools/blender/build_bollwerk.py` | Generator-Skript |

## Neu erzeugen

```bash
blender -b -P tools/blender/build_bollwerk.py -- \
  --blend assets/models/bollwerk9/bollwerk9.blend \
  --glb   assets/models/bollwerk9/bollwerk9.glb \
  --render renders/bollwerk9_hero.png --samples 256 --res 1600 900 --shot hero
```

Kameras (`--shot`): `hero`, `front`, `side`, `back`.

## Hierarchie

```
BOLLWERK9 (Root)
└── Becken
    ├── Torso (Taille – dreht sich unabhängig von den Beinen)
    │   ├── Raketenwerfer_L
    │   ├── Kanonenturm_R
    │   ├── Oberarm_L ── Gatling_L
    │   └── Oberarm_R ── Schienenkanone_R
    └── Huefte_L/R (Empty) ── Oberschenkel ── Unterschenkel ── Fuss
```
