# KUMPEL-7 – der Schlafwandler

Gigantischer Bergbauroboter, ca. **33 m hoch**, 4 Spinnenbeine. Komplett prozedural erzeugt:
keine heruntergeladenen Modelle oder Texturen.

| Datei | Inhalt |
|---|---|
| `kumpel7.blend` | Blender-Szene (Roboter + Testumgebung, Licht, Kameras), prozedurale Cycles-Materialien |
| `kumpel7.glb` | Nur der Roboter, für Godot (Hierarchie + Geometrie + Grundfarben) |
| `../../../tools/blender/build_kumpel.py` | Generator-Skript, erzeugt alles neu |

## Neu erzeugen

```bash
blender -b -P tools/blender/build_kumpel.py -- \
  --blend assets/models/kumpel7/kumpel7.blend \
  --glb   assets/models/kumpel7/kumpel7.glb \
  --render renders/kumpel7_hero.png --samples 256 --res 1600 900 --shot hero
```

Kameras (`--shot`): `hero`, `night`, `front`, `side`, `top`.

## Hierarchie (für Animation in Godot)

Alle Pivots liegen in den Gelenken und sind **unrotiert**, daher lassen sich Teile direkt per
`rotation` animieren.

```
KUMPEL7 (Root, Boden-Mittelpunkt)
└── Rumpf (+ Details, Erz_Ladung, Schriftzüge)
    ├── Kopf (Nackengelenk; + Details, Nackenkabel)
    ├── Oberarm_L/R (Schulter) ── Unterarm_L/R (Ellbogen)
    │       ├── Bohrer_L           (dreht um lokale Z-Achse = Bohrrichtung)
    │       ├── Radgabel_R
    │       └── Schaufelrad_R      (dreht um lokale X-Achse)
    └── Huefte_VL/VR/HL/HR (Empty)
            └── Oberschenkel_* (Hüfte) ── Unterschenkel_* (Knie) ── Fuss_* (Knöchel)
```

Pose: Schlafwandler-Schritt. VL und HR sind angehoben, VR und HL stehen. Die Arme sind nach vorn
gestreckt, der Kopf ist müde um 14° gesenkt, die Augenlider hängen halb herab.

## Bekannte Einschränkungen

- Die Materialien (Kantenabrieb, Rost, Schmutz, Regenschlieren, Warnstreifen) sind **prozedurale
  Cycles-Shader**. Sie überleben den glTF-Export nicht: Godot bekommt nur Grundfarben.
  Für Godot entweder **Texturen backen** (nächster Schritt) oder die Looks als Godot-Shader
  nachbauen (passt zur Pipeline „base colour → texture → shading“).
- Die Hydraulikzylinder hängen am jeweils unteren Glied. Für Animation in Godot sollten sie per
  `look_at` zwischen ihren Ankerpunkten ausgerichtet werden.
- Etwa 130.000 Dreiecke ohne LOD. Für das Spiel brauchen wir noch eine LOD-Stufe für große Entfernung.
