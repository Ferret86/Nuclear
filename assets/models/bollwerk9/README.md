# BW-9 „BOLLWERK“ (Version 3) – schwerer Kampf-Mech mit beschädigtem Nuklearkern

Gigantischer, massiger, zweibeiniger Kampfroboter, ca. **34 m hoch**. Eigener Entwurf im Stil
schwerer Mech-Spiele, kein Nachbau eines bestehenden Designs. Komplett prozedural erzeugt.

## Nuklearkern (im Torso, durch Kampfschaden freigelegt)

Der Reaktor sitzt **im** Torso. Ein Treffer hat die Panzerung hinten links oben aufgerissen,
deshalb liegt der Kern teilweise frei.

- **Durchbruch:** echtes Loch per Boolean-Modifier (zerklüfteter Schneidekörper) durch zentralen
  Panzer, linken Seitentorso und den dickwandigen Reaktorbehälter. Die Schnittkanten sind
  verkohlt und glimmen orange.
- **Kern:** 7,4 m hoch, weiß glühendes Zentrum, cyanfarbener Kernzylinder, Glasmantel,
  Schraubringe, 8 grün leuchtende Brennstäbe, innerer Käfig
- **Trümmer:** 11 nach außen aufgebogene Panzerfetzen, 5 abgebrochene Innenstreben mit
  gesplitterten Enden, 7 herausgerissene Kabel mit Funken, eine geborstene gelbe Kühlleitung,
  aus der leuchtendes Kühlmittel tropft
- **Folgeschäden:** linke Nebelwerfer-Batterie und Seitenplatte weggerissen, Leiter oben
  abgerissen, Dachgeländer verbogen
- Strahlungswarnzeichen und „GEFAHR STRAHLUNG“ auf der intakten rechten Rückenhälfte
  (Kühlrippen, 2 Abgasrohre)
- **Cockpit:** Einschuss in der rechten Scheibenhälfte, ebenfalls ein echtes Boolean-Loch.
  Stehengebliebene Glaszacken, verbogener Rahmen, Kabel mit Funken, rotes Notlicht im Inneren,
  ein Stirnscheinwerfer erloschen, Glasscherben am Boden
- **Rechter Arm abgerissen:** Übrig sind Schultergelenk, Oberarmstumpf mit verkohltem, zerfetztem
  Ende, abgerissene Hydraulikzylinder mit tropfendem Öl und herabhängende Kabel mit Funken.
  Die Schienenkanone liegt als Wrack mit Schleifspur und Erdwall vor dem Mech; zwei Spulen sind
  herausgebrochen, die Schienen erloschen.
- Licht: 3 cyanfarbene Lichtquellen zwischen Kern und Loch sowie Kraterglut. Nachts strahlt
  das Loch wie ein Scheinwerfer.

## Körper

- **Torso:** breiter, facettierter Keil, verschraubte Zusatzpanzerplatten mit Nieten, dreigeteilte
  Cockpitscheibe, Stirnpanzer mit 4 Scheinwerfern, Sensorbatterie am Bug, Seitentorsos mit
  Lüftungsgittern, Nebelwerfer-Batterien, Wartungsleitern, Positionslichtern, Dachgeländer,
  Radarkuppel, 3 Antennen, Torso-Drehkranz
- **Becken:** Hüftaktuatoren mit Schraubenkränzen, je drei überlappende Schurzplatten, Frontschurz
- **Linke Schulter:** Raketenwerfer 5×4 mit Gefechtsköpfen, Schutzklappe, Lüftung
- **Rechte Schulter:** Drehturm mit Zwillings-Maschinenkanone, gelochten Laufmänteln,
  Mündungsbremsen, Munitionszuführung, Scheinwerfern
- **Arme:** links Schulterpanzer, Doppelhydraulik, Kabelbündel und eine sechsläufige Gatling-Kanone
  mit Trommel. Rechts nur noch der Stumpf (siehe oben).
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

Kameras (`--shot`): `hero`, `reaktor` (Schadensstelle, hinten links), `wrack` (rechts vorn, mit Kanonenwrack),
`front`, `side`, `nacht`.

## Hierarchie

```
BOLLWERK9 (Root)
└── Becken
    ├── Torso (Drehkranz)
    │   ├── Torso_Panzer / Seitentorso_L   ← Boolean „Schaden“ (Schneidekörper in „Hilfsobjekte“)
    │   ├── Reaktorbehaelter ── Reaktorkern ← im Torso, teilweise freigelegt
    │   ├── Kampfschaden                  ← Fetzen, Streben, Kabel, Leck
    │   ├── Raketenwerfer_L
    │   ├── Kanonenturm_R
    │   ├── Oberarm_L ── Gatling_L
    │   └── Schulterstumpf_R          ← Arm abgerissen
    └── Huefte_L/R (Empty) ── Oberschenkel ── Unterschenkel ── Fuss
```

## Hinweise für Godot

- Das Kanonenwrack gehört zur Umgebung, nicht zum Mech-Export.
- Der Boolean wird beim glTF-Export angewendet. Das Loch ist also echte Geometrie.
  Der Schneidekörper selbst wird nicht exportiert.
- Den Kern in Godot mit einem emissiven Shader (pulsierend) plus `OmniLight3D` umsetzen.
  Zusammen mit Glow aus der Post-Processing-Stufe ergibt das den Look der Renders.
- Prozedurale Materialien (Tarnmuster, Abrieb, Rost) müssen gebacken oder als Shader nachgebaut werden.
