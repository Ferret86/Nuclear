# NUCLEAR – Spielplan (Entwurf v0.1)

> Ein Abriss-Action-Spiel im Geist der „Weg-frei-räumen“-Spiele aus der N64-Ära – aber mit eigener Geschichte,
> eigenen Fahrzeugen, eigenen Levels und eigenem Look. Engine: **Godot 4.4+ (Forward+)**.

---

## 1. Kernidee (Pitch)

Ein beschädigter Reaktorkern liegt auf einem autonomen Schwerlast-Raupenfahrzeug, dem **MEILER**.
Er rollt nachts, bei Regen, auf einer festen Route durch die Stadt zum **Kühlbecken** am Hafen.
Der Spieler leitet eine Abrisstruppe und muss dem MEILER den Weg freiräumen.

**Was uns vom Vorbild unterscheidet:**

| Thema | Unsere Variante |
|---|---|
| Scheitern | Keine Sofort-Explosion. Der MEILER hat eine **Hitzeanzeige**. Jede Kollision, jeder Stillstand und Steigungen heizen ihn auf. Regen kühlt ihn ein wenig. |
| Route | Mehrere Weichen/Abzweige. Der Spieler kann die Route mit Schaltern ändern (kürzer, aber mehr Gebäude im Weg – oder länger, aber frei). |
| Ziel | Das Kühlbecken ist sichtbar am Horizont (Wasser-Shader als Belohnung). |
| Stimmung | Nacht, Regen, Nebel, Straßenlaternen – die Grafik-Pipeline aus deinen Screenshots ist der Kern-Look. |
| Licht als Mechanik | Zerstört man ein Umspannwerk, gehen ganze Straßenzüge dunkel („die Lampe schaltet um“). Dunkle Zonen sind schwerer zu sehen, aber der MEILER fährt dort langsamer (Sensoren). |

---

## 2. Gameplay-Schleife

1. **Briefing** (10 s): Kamera fliegt die Route ab, zeigt Hindernisse.
2. **Countdown** – der MEILER startet.
3. **Räumen**: Fahrzeug wählen, Gebäude/Hindernisse auf der Route zerstören.
4. **Fahrzeugwechsel**: aussteigen, zu Fuß zu einem anderen Fahrzeug laufen.
5. **Ankunft**: MEILER erreicht das Kühlbecken → Level geschafft.
6. **Nachspiel (optional)**: Rest der Karte abreißen für Prozent-Wertung, Geheimnisse finden.

**Wertung (Medaillen):** Zeit, maximale Hitze des MEILERs, Zerstörungs-%, gefundene Extras.

---

## 3. Fahrzeuge (eigene Entwürfe)

| Name | Steuerung | Zerstört durch | Besonderheit |
|---|---|---|---|
| **Rammbock** | LKW mit Stahlschild | Geschwindigkeit × Masse beim Aufprall | Allrounder, rutscht bei Regen |
| **Pendel** | Mobilkran mit Abrissbirne | Physik-Schwung (echtes Pendel, Jolt-Physik) | Langsam, aber trifft hohe Gebäude |
| **Stampfer** | Zweibeiniger Bau-Mech | Springen + Landen (Flächenschaden) | Kann über Mauern steigen |
| **Bohrer** | Kettenfahrzeug mit Fräse | Dauerkontakt, frisst sich durch | Einziges Fahrzeug für Bunker/Beton |
| **Magnet-Drohne** | Fliegt | Hebt Autos/Container und wirft sie | Für Kleinkram & Rätsel |
| zu Fuß | Fahrer | Sprengsätze legen (begrenzt) | Notlösung, Fahrzeuge erreichen |

Pro Level 2–3 Fahrzeuge → jedes Level ist ein kleines Rätsel: *Welches Werkzeug für welches Hindernis?*

---

## 4. Level-Ideen

1. **Gleisvorstadt** – Tutorial, Rammbock, Schuppen und Zäune. Wiesen mit Gras-Shader.
2. **Ziegelviertel** – enge Gassen, Feuerleitern, Pendel. Erster Stromausfall-Effekt.
3. **Kanalbezirk** – Brücken müssen *stehen bleiben*, Wasser-Shader überall, Bohrer.
4. **Industriepark** – Schornsteine fallen gezielt (Fallrichtung beachten!).
5. **Hafen** – Finale, Container stapeln, Kühlbecken.
6. Bonuslevels: Zerstörungs-Zeitrennen, Fahrzeug-Prüfungen.

---

## 5. Grafik-Pipeline (die 8 Stufen aus dem Reel → Godot)

Ziel wie im Reel: **keine heruntergeladenen Modelle** – alles in Godot gebaut (CSG/Code/`SurfaceTool`)
oder per Blender-Python-Skript erzeugt. Jede Stufe ist im Spiel per Debug-Taste **1–8 ein/aus schaltbar**
(gleiche Show wie im Reel – super für Devlogs!).

| # | Stufe | Godot-Umsetzung |
|---|---|---|
| 1 | **Model** – echte Formen | Modulare Bausätze: Wand, Fenster, Feuerleiter, Rohre, Mülltonne, Palette. `CSGBox3D` zum Prototypen, später per Code (`SurfaceTool`/`ArrayMesh`) generiert. Gebäude **vorgebrochen** (Voronoi-Stücke) für die Zerstörung. |
| 2 | **Base colour** – eine flache Farbe | `StandardMaterial3D.albedo_color`, eine kleine Palette (Ziegelrot, Beton, Rost, Teer). |
| 3 | **Texture** – Dreck, Risse, Flecken | `NoiseTexture2D` + Triplanar-Mapping, **`Decal`-Nodes** für Risse, Ölflecken, Graffiti. Ziegel-Muster per Shader (prozedural, kein Download). |
| 4 | **Shading** – nass, glänzend, matt | Roughness/Metallic; ein globaler **„Nässe“-Wert** im Shader (dunkler + glatter + Pfützenmaske). Spiegelung über **SSR** + `ReflectionProbe`. |
| 5 | **Lighting** – Laterne + blaues Fenster | `OmniLight3D`/`SpotLight3D` warm (≈2700 K) gegen kühles Mondlicht/blaue Fenster. GI: **SDFGI** (High) bzw. **LightmapGI** für statische Teile. Lampen sind zerstörbar & schaltbar. |
| 6 | **Fog** – Licht wird sichtbar | `Environment` → **Volumetric Fog** + `FogVolume`-Nodes für Nebelbänke in Gassen. |
| 7 | **Rain** – Tropfen, Spritzer, Ringe | `GPUParticles3D` mit Kollision (`GPUParticlesCollisionHeightField3D`), **Sub-Emitter** für Spritzer, Ring-Animation im Pfützen-Shader. Partikel folgen der Kamera (kein Regen auf der ganzen Karte). |
| 8 | **Post-processing** – Glow, Kontrast, Film Grain | `Environment`: Glow, Tonemap **AgX**, Adjustments (Kontrast/Sättigung). Film Grain + leichte Vignette als eigener Fullscreen-Shader (`CompositorEffect` oder Canvas-Shader). |

### Gras & Wasser – wichtiger Hinweis

Godot 4 hat **keinen fertigen Gras- oder Wasser-Node** eingebaut. Wir nutzen aber nur Engine-Bordmittel
(keine Addons, keine Downloads):

- **Gras:** `MultiMeshInstance3D` (zehntausende Halme in einem Draw Call) + eigener `spatial`-Shader:
  Wind per Vertex-Verschiebung, Farbverlauf Wurzel → Spitze, Nässe-Glanz bei Regen.
  Fahrzeuge drücken das Gras nieder (Position über Shader-Uniform / Trail-Textur).
  Distanz-LOD über `visibility_range`.
- **Wasser:** eigener `spatial`-Shader mit `hint_screen_texture` + `hint_depth_texture`:
  Tiefenfärbung, Schaum an Kanten, Normal-Maps aus `NoiseTexture2D` (zwei gegenläufig scrollend),
  Regenringe, Spiegelung über SSR. Das Kühlbecken bekommt zusätzlich ein Cyan-Glühen.

Beide Shader können wir auch als **VisualShader** bauen, falls du lieber mit Nodes statt Code arbeitest.

### Qualitäts-Presets

| Preset | Stufen aktiv | Notizen |
|---|---|---|
| Niedrig | 1–5, einfacher Nebel | Kein SDFGI, kein SSR, Mobile-Renderer möglich |
| Mittel | 1–7 | Volumetrischer Nebel mit geringer Auflösung |
| Hoch | 1–8 | SDFGI, SSR, volle Regenpartikel |

---

## 6. Zerstörungs-System (das Herz des Spiels)

- Jedes zerstörbare Objekt: `Destructible`-Komponente mit **Lebenspunkten**, **Material** (Holz/Ziegel/Beton/Stahl)
  und **vorgebrochener Version**.
- Bei Tod: intakte Mesh ausblenden → Bruchstücke als `RigidBody3D` spawnen (Pool!), Staub-Partikel, Decal am Boden.
- Bruchstücke nach ein paar Sekunden „einfrieren“ und später entfernen (Performance).
- Schaden = Aufprallimpuls × Fahrzeug-Multiplikator × Material-Faktor.
- Physik: **Jolt** (in Godot 4.4 eingebaut) – stabiler bei vielen Körpern.
- Gebäude stürzen **stockwerkweise** ein (wenn unteres Stockwerk weg → oberes fällt).

---

## 7. Technische Struktur

```
nuclear/
├── project.godot
├── core/            # Spielzustand, Level-Laden, Einstellungen, Grafik-Presets
├── meiler/          # Pfad (Path3D/PathFollow3D), Hitze-System, Weichen
├── vehicles/        # Basisklasse Vehicle + Rammbock, Pendel, Stampfer, ...
├── destruction/     # Destructible, Bruch-Generator, Debris-Pool
├── world/
│   ├── kit/         # prozedurale Bausteine (Wand, Fenster, Feuerleiter, ...)
│   └── levels/
├── shaders/         # brick, wetness, grass, water, rain_ripple, film_grain
├── vfx/             # Regen, Staub, Funken, Nebelvolumen
├── ui/              # HUD (Hitze, Distanz, Minikarte), Menüs
└── tools/           # Blender-Python-Skripte (optional), Debug-Overlays
```

---

## 8. Meilensteine

| # | Meilenstein | Ergebnis |
|---|---|---|
| M0 | **Projekt-Setup** | Godot-Projekt, Ordner, Input-Map, Graubox-Testlevel |
| M1 | **Fahren & Kaputtmachen** | Rammbock fährt, ein Graubox-Haus zerbricht. *Macht das Spaß?* → das ist der wichtigste Test! |
| M2 | **MEILER** | Fährt eine Route, Hitze-System, Gewinn/Niederlage |
| M3 | **Grafik-Stufen 1–5** | Bausatz, Farben, Texturen, Nässe, Licht – Toggle-Tasten 1–8 |
| M4 | **Grafik-Stufen 6–8** | Nebel, Regen, Post-Processing, Gras- & Wasser-Shader |
| M5 | **Zweites & drittes Fahrzeug** | Pendel + Stampfer |
| M6 | **Vertical Slice** | Level 2 „Ziegelviertel“ komplett spielbar & hübsch |
| M7 | **Inhalt** | Restliche Fahrzeuge, Levels, Menüs, Sound |
| M8 | **Polish** | Presets, Performance, Controller-Support, Export |

---

## 9. Offene Fragen

1. **Kamera:** Schräg von oben (klassisch, gute Übersicht) oder Third-Person hinter dem Fahrzeug (näher am Grafik-Look)?
2. **Plattform:** Nur PC – oder auch Steam Deck / Mobile? (beeinflusst Grafik-Budget stark)
3. **Stil:** Eher realistisch wie im Reel, oder leicht stilisiert (dickere Formen, Comic-Farben)?
4. **Steuerung:** Arcade-Fahrphysik (einfacher, spaßiger) oder echte `VehicleBody3D`-Simulation?
5. **Name:** „NUCLEAR“ als Arbeitstitel behalten?
