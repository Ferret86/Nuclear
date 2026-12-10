# FROSTHAUER-2 – der Eis-Hauer

Eisiger, wuchtiger, **zweibeiniger** Bergbauroboter, ca. **29 m hoch**. Gebaut wie ein Gorilla:
kurze, massive Beine, riesiger Brustkorb, schwere Unterarme, die fast den Boden berühren.
Komplett prozedural erzeugt (keine heruntergeladenen Modelle oder Texturen).

- **Links:** Hydraulik-Brechhammer mit Meißel
- **Rechts:** Dreifinger-Greifklaue mit Stahlkrallen
- **Brust:** glimmender Kryo-Kern hinter einem Stahlgitter, Schriftzug „FROSTHAUER“
- **Kopf:** sitzt tief zwischen hohen Halskragen, mit cyanfarbenem Visier-Schlitz
- **Rücken:** zwei Kryo-Tanks und ein Kühler, aus dem Eiskristalle wachsen
- **Eis:** Raureif auf dem Lack (prozedural: oben und an Kanten), Eiszapfen an allen Überhängen,
  leuchtende Eiskristalle auf der linken Schulter, Schneeauflagen auf Schultern, Armen, Knien und Füßen

| Datei | Inhalt |
|---|---|
| `frosthauer2.blend` | Blender-Szene (Roboter + verschneite Testumgebung, Licht, Kameras) |
| `frosthauer2.glb` | Nur der Roboter, für Godot |
| `../../../tools/blender/build_frosthauer.py` | Generator-Skript |
| `../../../tools/blender/robolib.py` | Gemeinsame Bausteine (Materialien, Geometrie, Entrauschen, Export) |

## Neu erzeugen

```bash
blender -b -P tools/blender/build_frosthauer.py -- \
  --blend assets/models/frosthauer2/frosthauer2.blend \
  --glb   assets/models/frosthauer2/frosthauer2.glb \
  --render renders/frosthauer2_hero.png --samples 256 --res 1600 900 --shot hero
```

Kameras (`--shot`): `hero`, `front`, `side`, `top`.

## Hierarchie

```
FROSTHAUER2 (Root)
└── Becken
    ├── Torso (Hüftgelenk/Taille)
    │   ├── Kopf (Hals)
    │   ├── Oberarm_L ── Unterarm_L ── Brechhammer_L
    │   └── Oberarm_R ── Unterarm_R ── Greifklaue_R
    └── Huefte_L/R (Empty) ── Oberschenkel ── Unterschenkel ── Fuss
```

Pose: schwerer Schritt, linker Fuß vorn.

## Hinweise für Godot

- Die prozeduralen Cycles-Materialien (Raureif, Abrieb, Rost) überleben den glTF-Export nicht.
  Godot bekommt nur Grundfarben. Für das Spiel: Texturen backen oder als Godot-Shader nachbauen.
- Eis nutzt in Blender Transmission. In Godot besser einen eigenen Eis-Shader mit Fresnel und
  `hint_screen_texture`-Refraktion verwenden, passend zum Wasser-Shader-Plan.
