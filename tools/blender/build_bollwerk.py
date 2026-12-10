"""
BW-9 „BOLLWERK“ (Version 2) – gigantischer, massiger Kampf-Mech mit offen liegendem Nuklearkern.

Eigener Entwurf im Stil schwerer Mech-Spiele (kein Nachbau).
- breiter, facettierter Keil-Torso mit verschraubten Zusatzpanzerplatten, Cockpit, Sensoren
- RÜCKEN: großer, frei liegender Reaktorkern – leuchtender Kern, Brennstäbe, Käfig aus Streben,
  Kühlmittelleitungen, Klammern, Strahlungswarnzeichen
- linke Schulter: Raketenwerfer 5x4, rechte Schulter: Zwillings-Maschinenkanone im Drehturm
- linker Arm: Gatling-Kanone, rechter Arm: Schienenkanone
- Schulterpanzer, Hüft-Schurzplatten, sehr stämmige Beine, dreizehige Klauenfüße
- Wartungsleitern, Geländer, Kabelbündel, Lüftungsgitter, Positionslichter, Beschriftungen

Komplett prozedural (keine heruntergeladenen Modelle/Texturen).

Aufruf:
    blender -b -P tools/blender/build_bollwerk.py -- \
        --blend assets/models/bollwerk9/bollwerk9.blend \
        --glb   assets/models/bollwerk9/bollwerk9.glb \
        --render renders/bollwerk9_hero.png --samples 256 --res 1600 900 --shot hero

Kameras: hero, reaktor, front, side, nacht.
Koordinaten: X = rechts, Y = vorne, Z = oben, 1 Einheit = 1 m. Höhe ca. 34 m.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robolib import *  # noqa: F401,F403
from mathutils import noise as mnoise

ROBOT.name = "BOLLWERK9"
random.seed(99)
shot = ARGS["shot"]

M.update({
    "paint": painted("Tarnlack", (0.19, 0.21, 0.165), rust=0.25, rough=0.55,
                     camo=((0.1, 0.11, 0.095), (0.33, 0.315, 0.26))),
    "paint2": painted("Panzergrau", (0.13, 0.14, 0.14), rust=0.3, rough=0.5),
    "dark": painted("Stahl_Dunkel", (0.04, 0.042, 0.045), rust=0.35, rough=0.5, metal_base=0.6),
    "hazard": painted("Warnmarkierung", (0.6, 0.05, 0.03), rust=0.1, hazard=True,
                      hazard_cols=((0.55, 0.04, 0.03), (0.75, 0.75, 0.72))),
    "yellow": painted("Warngelb", (0.85, 0.6, 0.04), rust=0.2, rough=0.45),
    "red": painted("Signalrot", (0.5, 0.04, 0.03), rust=0.1, rough=0.5),
    "chrome": simple("Hydraulik_Chrom", (0.85, 0.85, 0.87), 1.0, 0.12),
    "steel": simple("Stahl_Blank", (0.5, 0.5, 0.52), 1.0, 0.35),
    "gun": simple("Waffenstahl", (0.06, 0.06, 0.065), 1.0, 0.4),
    "copper": simple("Kupferspule", (0.75, 0.36, 0.18), 1.0, 0.3),
    "black": simple("Schwarz", (0.01, 0.01, 0.01), 0.0, 0.6),
    "rubber": simple("Gummi", (0.025, 0.025, 0.025), 0.0, 0.85),
    "cable": simple("Kabel", (0.03, 0.03, 0.032), 0.0, 0.45),
    "cable_y": simple("Kabel_Gelb", (0.6, 0.42, 0.03), 0.0, 0.5),
    "soot": simple("Russ", (0.015, 0.013, 0.012), 0.0, 1.0),
    "canopy": simple("Cockpitglas", (0.02, 0.025, 0.03), 0.0, 0.04, (1.0, 0.55, 0.2), 0.6),
    "lamp": simple("Suchscheinwerfer", (1, 1, 1), 0.0, 0.1, (1.0, 0.9, 0.75), 30.0),
    "sensor": simple("Sensor_Rot", (1.0, 0.05, 0.02), 0.0, 0.2, (1.0, 0.05, 0.02), 25.0),
    "nav_g": simple("Positionslicht_Gruen", (0.1, 1.0, 0.2), 0.0, 0.2, (0.1, 1.0, 0.2), 25.0),
    "rail": simple("Schiene_Leuchten", (0.3, 0.7, 1.0), 0.0, 0.2, (0.3, 0.7, 1.0), 15.0),
    # Reaktor
    "core": simple("Reaktorkern", (0.4, 0.8, 1.0), 0.0, 0.1, (0.35, 0.75, 1.0), 45.0),
    "core_hot": simple("Reaktorkern_Weiss", (1, 1, 1), 0.0, 0.1, (0.8, 0.95, 1.0), 80.0),
    "rod": simple("Brennstab", (0.3, 1.0, 0.6), 0.0, 0.2, (0.3, 1.0, 0.65), 30.0),
    "core_glass": simple("Reaktor_Glas", (0.5, 0.8, 1.0), 0.0, 0.03, (0.3, 0.7, 1.0), 2.0),
    # Umgebung
    "ground": painted("Staubboden", (0.032, 0.028, 0.024), rust=0.2, wear=0.0, rough=0.9, dirt=0.0),
    "concrete": painted("Beton", (0.28, 0.27, 0.25), rust=0.15, wear=0.0, rough=0.85, dirt=0.8),
    "burnt": simple("Verbrannt", (0.02, 0.018, 0.016), 0.0, 0.9),
    "uniform": simple("Uniform", (0.12, 0.13, 0.09), 0.0, 0.8),
    "skin": simple("Haut", (0.5, 0.33, 0.25), 0.0, 0.6),
})
P, P2, Pd, G = M["paint"], M["paint2"], M["dark"], M["gun"]
SIDES = (-1, 1)


def both(pts):
    out = []
    for x, y, z in pts:
        out.append((x, y, z))
        if x != 0:
            out.append((-x, y, z))
    return out


def side(pts, sx):
    return [(sx * x, y, z) for x, y, z in pts]


# ---------------------------------------------------------------- Detail-Helfer
def plate(b, corners, t, mat, out_hint, inset=0.12, rivets=True):
    """Verschraubte Zusatzpanzerplatte auf eine (ungefähr ebene) Fläche."""
    cs = [V(c) for c in corners]
    c = sum(cs, V()) / len(cs)
    n = (cs[1] - cs[0]).cross(cs[-1] - cs[0]).normalized()
    if n.dot(V(out_hint)) < 0:
        n = -n
    ins = [p + (c - p).normalized() * inset for p in cs]
    b.hull([p + n * 0.02 for p in ins] + [p + n * t + (c - p) * 0.04 for p in ins], mat)
    if rivets:
        for p0, p1 in zip(ins, ins[1:] + ins[:1]):
            k = max(2, int((p1 - p0).length / 0.7))
            for j in range(k):
                q = p0.lerp(p1, (j + 0.5) / k)
                q = q + (c - q).normalized() * 0.18 + n * (t + 0.01)
                b.cyl(0.07, 0.08, None, M["steel"], seg=6, m=frame(n, (0, 0, 1), q))
    PLATES.append((c, n, t))
    return c, n, t


PLATES = []  # (Mitte, Normale, Dicke) aller Zusatzplatten – für Einschusskrater


def trefoil(b, center, normal, r, up=(0, 0, 1)):
    """Strahlungswarnzeichen (gelbe Scheibe, drei schwarze Segmente, Mittelpunkt)."""
    center, n = V(center), V(normal).normalized()
    b.push(frame(n, up, center))
    b.cyl(r, 0.05, (0, 0, 0.025), M["yellow"], seg=40)
    for k in range(3):
        a0 = rad(90 + k * 120 - 30)
        pts = []
        for j in range(7):
            a = a0 + rad(60) * j / 6
            for z in (0.05, 0.08):
                pts.append((math.cos(a) * r * 0.86, math.sin(a) * r * 0.86, z))
        for a in (a0 + rad(4), a0 + rad(56)):
            for z in (0.05, 0.08):
                pts.append((math.cos(a) * r * 0.3, math.sin(a) * r * 0.3, z))
        b.hull(pts, M["black"])
    b.cyl(r * 0.2, 0.06, (0, 0, 0.07), M["black"], seg=24)
    b.cyl(r * 0.27, 0.04, (0, 0, 0.055), M["yellow"], seg=24)
    b.pop()


def ladder(b, bottom, top, out, width=0.8):
    bottom, top, out = V(bottom), V(top), V(out).normalized()
    across = out.cross(V((0, 0, 1))).normalized() * width / 2
    for s in (-1, 1):
        b.between(bottom + across * s, top + across * s, 0.05, M["steel"], seg=6)
    n = int((top - bottom).length / 0.35)
    for k in range(1, n):
        p = bottom.lerp(top, k / n)
        b.between(p - across, p + across, 0.03, M["steel"], seg=6, hint=(0, 0, 1))
    for t in (0.1, 0.5, 0.9):
        p = bottom.lerp(top, t)
        b.between(p, p - out * 0.3, 0.04, M["steel"], seg=6)


def rail(b, pts, h=1.0):
    pts = [V(p) for p in pts]
    for a, c in zip(pts, pts[1:]):
        n = max(1, int((c - a).length / 1.4))
        for k in range(n + 1):
            p = a.lerp(c, k / n)
            b.between(p, p + V((0, 0, h)), 0.04, M["steel"], seg=6)
        for hh in (h * 0.5, h):
            b.between(a + V((0, 0, hh)), c + V((0, 0, hh)), 0.035, M["steel"], seg=6)


def vent(b, center, u, v, n, w, h, mat=None):
    """Lüftungsgitter mit Rahmen und schrägen Lamellen."""
    center, u, v, n = V(center), V(u), V(v), V(n)
    R = Matrix((u, v, n)).transposed().to_4x4()
    m = b.M @ Matrix.Translation(center + n * 0.04) @ R @ Matrix.Diagonal((w, h, 0.08, 1))
    r = bmesh.ops.create_cube(b.bm, size=1.0, matrix=m)
    b._assign(r["verts"], M["black"], False)
    k = int(h / 0.22)
    for j in range(k):
        p = center + v * (-h / 2 + (j + 0.5) * h / k) + n * 0.1
        m = b.M @ Matrix.Translation(p) @ R @ Matrix.Rotation(rad(35), 4, "X") @ \
            Matrix.Diagonal((w * 0.94, 0.04, 0.2, 1))
        r = bmesh.ops.create_cube(b.bm, size=1.0, matrix=m)
        b._assign(r["verts"], mat or Pd, False)
    for s in (-1, 1):
        b.beam(center + u * s * w / 2 - v * h / 2 + n * 0.1, center + u * s * w / 2 + v * h / 2 + n * 0.1,
               0.12, 0.2, Pd, hint=tuple(n))
        b.beam(center + v * s * h / 2 - u * w / 2 + n * 0.1, center + v * s * h / 2 + u * w / 2 + n * 0.1,
               0.12, 0.2, Pd, hint=tuple(n))


def bundle(b, p1, p2, count, r=0.1, sag=0.6, spread=0.28, mats=None):
    p1, p2 = V(p1), V(p2)
    d = (p2 - p1).normalized()
    u = d.cross(V((0, 0, 1)))
    if u.length < 0.1:
        u = d.cross(V((1, 0, 0)))
    u.normalize()
    mats = mats or [M["cable"]]
    for k in range(count):
        o = u * (k - (count - 1) / 2) * spread
        b.cable(p1 + o, p2 + o, r, mats[k % len(mats)], sag=sag + 0.12 * k)


# ================================================================ PELVIS
root = empty("BOLLWERK9", (0, 0, 0))
PELV = V((0, 0, 15.6))
pb = B("Becken", bevel=0.12)
pd = B("Becken_Details")
pb.hull(both([(4.4, -3.4, 13.6), (4.4, 3.0, 13.6), (4.6, -3.6, 17.6), (4.6, 3.4, 17.6),
              (2.6, 4.6, 15.0)]), Pd)
for sx in SIDES:
    pb.cyl(2.5, 2.4, (sx * 5.0, 0, 15.2), Pd, rot=(0, rad(90), 0), seg=40)
    pb.cyl(1.7, 2.8, (sx * 5.0, 0, 15.2), M["steel"], rot=(0, rad(90), 0), seg=32)
    for k in range(12):
        a = 2 * math.pi * k / 12
        pd.cyl(0.11, 0.15, (sx * 6.25, math.cos(a) * 2.1, 15.2 + math.sin(a) * 2.1), M["steel"],
               rot=(0, rad(90), 0), seg=6)
# Schurzplatten (Tassets): je Seite drei überlappende Platten
for sx in SIDES:
    for k in range(3):
        y0 = 3.0 - k * 2.4
        top = 17.4 - k * 0.15
        pb.hull(side([(2.2 + k * 1.1, y0 + 0.9, top), (3.6 + k * 1.1, y0 - 1.3, top),
                      (2.5 + k * 1.2, y0 + 1.1, top - 4.2 + k * 0.5),
                      (4.0 + k * 1.2, y0 - 1.5, top - 4.0 + k * 0.5),
                      (3.2 + k * 1.15, y0 + 0.2, top - 4.6 + k * 0.5),
                      (2.6 + k * 1.1, y0 + 0.9, top - 0.4)], sx), P if k != 1 else P2)
pb.hull(both([(2.2, 3.6, 12.2), (2.2, 5.0, 13.6), (2.6, 4.2, 17.0), (2.6, 3.2, 17.0)]), P)
pd.box((4.8, 0.3, 0.5), (0, 4.75, 13.0), M["hazard"], rot=(rad(-20), 0, 0))
plate(pd, [(-2.0, 4.85, 13.8), (2.0, 4.85, 13.8), (2.4, 4.25, 16.6), (-2.4, 4.25, 16.6)],
      0.25, P2, (0, 1, 0))
pd.greebles((0, 0, 13.58), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, -1)), 7.8, 5.6, 22, [Pd, P2])
pd.cyl(3.2, 1.6, (0, 0, 18.2), Pd, seg=48)                      # Torso-Drehkranz
pd.cyl(3.4, 0.35, (0, 0, 18.7), M["steel"], seg=48)
for k in range(24):
    a = 2 * math.pi * k / 24
    pd.cyl(0.13, 0.3, (math.cos(a) * 3.25, math.sin(a) * 3.25, 18.0), M["steel"], seg=6)
pelvis = pb.finish(PELV, root)
pd.finish(PELV, pelvis)

# ================================================================ TORSO
WAIST = V((0, 0, 19.0))
tb = B("Torso", bevel=0.12)
td = B("Torso_Details")
C_PTS = [(5.0, -4.2, 19.0), (5.0, 3.4, 19.0), (3.0, 5.4, 19.0), (3.0, 7.8, 22.6),
         (6.0, -4.6, 27.6), (6.0, 3.0, 27.6), (3.6, 5.6, 27.6), (4.4, -3.4, 29.0), (4.4, 2.2, 29.0)]
ta = B("Torso_Panzer", bevel=0.12)        # zentraler Panzerkörper (bekommt den Durchbruch)
ta.hull(both(C_PTS), P)
sl = B("Seitentorso_L", bevel=0.12)       # linker Seitentorso (ebenfalls beschädigt)
# Cockpit auf der oberen Frontschräge
e_top, e_nose = V((0, 5.6, 27.6)), V((0, 7.8, 22.6))
nrm = V((0, 5.0, 2.2)).normalized()
cp = []
for t in (0.16, 0.46):
    for x in (-2.2, 2.2):
        p = e_top.lerp(e_nose, t) + V((x, 0, 0))
        cp += [p + nrm * 0.02, p + nrm * 0.32]
cg = B("Cockpitglas", bevel=0.03)
cg.hull(cp, M["canopy"])
fa, fb_ = e_top.lerp(e_nose, 0.1), e_top.lerp(e_nose, 0.52)
COCKPIT_HIT = e_top.lerp(e_nose, 0.3) + V((1.5, 0, 0)) + nrm * 0.25
for x in (-2.45, 0.0):
    td.beam(fa + V((x, 0, 0)) + nrm * 0.2, fb_ + V((x, 0, 0)) + nrm * 0.2, 0.28 if x else 0.16,
            0.45, Pd, hint=(1, 0, 0))
td.beam(fb_ + V((-2.6, 0, 0)) + nrm * 0.25, fb_ + V((0.3, 0, 0)) + nrm * 0.25, 0.4, 0.4, Pd)
td.beam(fa + V((-2.6, 0, 0)) + nrm * 0.25, fa + V((0.4, 0, 0)) + nrm * 0.25, 0.4, 0.4, Pd)
# rechter Scheibenrahmen: zerschossen, Reste nach außen verbogen
td.beam(fa + V((2.45, 0, 0)) + nrm * 0.2, fa.lerp(fb_, 0.22) + V((2.6, 0, 0)) + nrm * 0.5,
        0.28, 0.45, Pd, hint=(1, 0, 0))
td.beam(fb_ + V((2.45, 0, 0)) + nrm * 0.2, fb_.lerp(fa, 0.2) + V((2.9, 0, 0)) + nrm * 0.9,
        0.28, 0.45, Pd, hint=(1, 0, 0))
td.beam(fb_ + V((1.6, 0, 0)) + nrm * 0.25, fb_ + V((2.6, 0, 0)) + nrm * 0.6, 0.4, 0.4, Pd)
# Stirnpanzer über dem Cockpit
tb.hull(both([(3.4, 4.2, 28.8), (3.4, 6.2, 28.0), (2.2, 6.7, 27.7), (2.8, 3.4, 29.6),
              (1.6, 5.8, 28.8)]), P2)
for x in (-1.8, -0.6, 0.6, 1.8):
    td.box((0.7, 0.6, 0.5), (x, 6.6, 28.3), Pd, rot=(rad(-20), 0, 0))
    td.cyl(0.2, 0.1, (x, 6.92, 28.2), M["lamp"] if x < 1 else M["soot"], rot=(rad(70), 0, 0), seg=16)
# Bug: Sensorbatterie + Panzerplatten auf der unteren Frontschräge
td.sphere(0.9, (0, 7.6, 21.4), Pd, 32)
td.cyl(0.42, 0.2, (0, 8.42, 21.4), M["sensor"], rot=(rad(90), 0, 0), seg=24)
for sx in SIDES:
    td.cyl(0.28, 0.6, (sx * 1.3, 7.3, 21.0), Pd, rot=(rad(90), 0, 0), seg=16)
    td.cyl(0.16, 0.1, (sx * 1.3, 7.62, 21.0), M["sensor"], rot=(rad(90), 0, 0), seg=12)
    plate(td, side([(0.4, 5.55, 19.3), (2.8, 5.55, 19.3), (2.8, 7.6, 22.2), (0.4, 7.6, 22.2)], sx),
          0.3, P2, (0, 1, -0.5))
    td.box((1.2, 0.9, 0.8), (sx * 3.6, 6.3, 20.3), Pd, rot=(rad(-30), 0, 0))
    td.cyl(0.32, 0.12, (sx * 3.6, 6.75, 20.15), M["lamp"], rot=(rad(60), 0, 0), seg=16)
# Seitentorsos – breit und massig
S_PTS = [(5.0, -4.4, 19.2), (8.2, -3.8, 19.8), (5.0, 4.4, 19.2), (7.8, 3.8, 19.8),
         (5.0, -4.6, 27.2), (8.4, -4.0, 26.4), (5.0, 4.2, 27.2), (8.0, 3.6, 26.4),
         (9.0, 0, 23.0), (8.8, -2.6, 23.0), (8.6, 2.8, 23.0)]
for sx in SIDES:
    (sl if sx < 0 else tb).hull(side(S_PTS, sx), P)
    vent(td, (sx * 6.6, 4.35, 22.8), V((sx * 0.9, -0.35, 0)).normalized(), V((0, 0, 1)),
         V((sx * 0.35, 0.94, 0)).normalized(), 2.4, 4.6)
    plate(td, side([(8.15, -3.6, 20.2), (8.15, 3.4, 20.2), (8.7, 2.6, 22.8), (8.7, -2.4, 22.8)], sx),
          0.3, P2, (sx, 0, -0.3))
    if sx > 0:
        plate(td, side([(8.7, -2.4, 23.2), (8.7, 2.6, 23.2), (8.2, 3.3, 26.1), (8.2, -3.7, 26.1)], sx),
              0.3, P2, (sx, 0, 0.3))
        for k in range(5):  # Nebelwerfer-Batterie
            td.cyl(0.24, 1.0, None, M["gun"], seg=12,
                   m=frame(V((sx * 1, 0.4, 0.8)), (0, 0, 1), V((sx * 7.0, -2.8 + k * 0.55, 27.0))))
        td.box((1.4, 3.2, 0.5), (sx * 6.7, -1.7, 26.8), Pd)
        ladder(td, (sx * 8.5, -3.2, 15.5), (sx * 8.4, -3.4, 26.6), (sx, 0, 0))
    else:  # linke Seite: Platte nur noch vorn, Leiter oben abgerissen
        plate(td, side([(8.7, 0.6, 23.2), (8.7, 2.6, 23.2), (8.2, 3.3, 26.1), (8.2, 0.4, 26.1)], sx),
              0.3, P2, (sx, 0, 0.3))
        ladder(td, (sx * 8.5, -3.2, 15.5), (sx * 8.46, -3.3, 21.0), (sx, 0, 0))
        td.between((sx * 8.75, -2.85, 21.0), (sx * 9.1, -2.6, 22.1), 0.05, M["steel"], seg=6)
    td.sphere(0.2, (sx * 8.3, 3.7, 26.6), M["sensor"] if sx < 0 else M["nav_g"], 12)
    tb.sphere(2.3, (sx * 9.4, 0, 23.6), Pd, 40)                         # Schultergelenk
    tb.cyl(2.5, 1.2, (sx * 8.9, 0, 23.6), P2, rot=(0, rad(90), 0), seg=40)
    for k in range(10):
        a = 2 * math.pi * k / 10
        td.cyl(0.1, 0.15, (sx * 9.55, math.cos(a) * 2.2, 23.6 + math.sin(a) * 2.2), M["steel"],
               rot=(0, rad(90), 0), seg=6)
# Dach: Lüftungsgitter, Geländer, Radar, Antennen
vent(td, (2.4, -1.2, 29.02), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2.6, 3.2)
vent(td, (-2.0, 0.6, 29.02), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2.2, 2.2)
rail(td, [(-4.2, -0.6, 29.05), (-4.2, 2.0, 29.05)], 1.0)
td.between((-4.2, -1.2, 29.05), (-4.6, -2.2, 29.6), 0.035, M["steel"], seg=6)   # verbogener Rest
rail(td, [(4.2, -3.2, 29.05), (4.2, 2.0, 29.05)], 1.0)
td.sphere(1.2, (0, 1.4, 29.4), Pd, 32)
td.cyl(1.3, 0.25, (0, 1.4, 29.05), M["steel"], seg=32)
td.box((2.8, 0.18, 1.0), (0, 1.4, 30.7), M["steel"])
td.between((0, 1.4, 29.6), (0, 1.4, 30.3), 0.12, Pd, seg=8)
for x, y, h in ((3.4, -3.0, 6.5), (-3.0, 1.2, 4.5), (2.6, -3.0, 3.5)):
    am = V((x, y, 29.0))
    td.between(am, am + V((0, -0.3, h)), 0.07, M["steel"], seg=8)
    for j in range(int(h / 1.5)):
        td.between(am + V((-0.4, -0.1, 1.2 + j * 1.5)), am + V((0.4, -0.1, 1.2 + j * 1.5)), 0.03,
                   M["steel"], seg=6)
    td.sphere(0.12, am + V((0, -0.3, h + 0.1)), M["sensor"], 10)
# Rückseite (rechte, unversehrte Hälfte): Kühlrippen, Abgasrohre
for k in range(12):
    td.box((0.1, 0.8, 5.6), (0.6 + k * 0.34, -4.75, 23.0), M["steel"])
td.box((4.4, 0.3, 6.0), (2.5, -4.55, 23.0), Pd)
for x in (2.0, 3.8):
    td.cyl(0.55, 2.6, None, Pd, seg=24, m=frame(V((0.1, -0.6, 1)), (0, 0, 1), V((x, -4.8, 28.4))))
    td.cyl(0.5, 0.6, None, M["soot"], seg=24, m=frame(V((0.1, -0.6, 1)), (0, 0, 1), V((x + 0.1, -5.5, 29.6))))
torso = tb.finish(WAIST, pelvis)
td.finish(WAIST, torso)
for sx in SIDES:
    text(f"Kennung_{'L' if sx < 0 else 'R'}", "BW-9", (sx * 8.93, -0.1, 24.6),
         (rad(90), 0, rad(90) * sx), 1.4, M["black"], torso, 0.03)
    text(f"Name_{'L' if sx < 0 else 'R'}", "BOLLWERK", (sx * 8.9, -0.1, 21.4),
         (rad(90), 0, rad(90) * sx), 0.8, M["black"], torso, 0.03)

# ================================================================ KAMPFSCHADEN + NUKLEARKERN
# Ein Treffer hat die Panzerung hinten links oben aufgerissen. Der Reaktorkern liegt IM Torso
# und ist durch den Durchbruch teilweise freigelegt.
HOLE = V((-5.0, -4.4, 25.3))                        # Zentrum des Durchbruchs
HN = V((-0.68, -0.62, 0.38)).normalized()           # Richtung aus dem Loch heraus
CC = V((-2.0, -1.6, 23.6))                          # Reaktorachse (im Inneren)
CH = 7.4                                            # Kernhöhe

HELP = bpy.data.collections.new("Hilfsobjekte")
scene.collection.children.link(HELP)


def crater_mat():
    m, nt, bs = new_mat("Brandkrater")
    N, L = nt.nodes, nt.links.new
    tc = N.new("ShaderNodeTexCoord")
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.6
    n.inputs["Detail"].default_value = 6.0
    L(tc.outputs["Object"], n.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.62
    cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(n.outputs["Fac"], cr.inputs["Fac"])
    bs.inputs["Base Color"].default_value = (0.02, 0.016, 0.014, 1)
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Metallic"].default_value = 0.4
    bs.inputs["Emission Color"].default_value = (1.0, 0.32, 0.05, 1)  # glimmende Ränder
    L(cr.outputs["Color"], bs.inputs["Emission Strength"])
    mt = N.new("ShaderNodeMath")
    mt.operation = "MULTIPLY"
    mt.inputs[1].default_value = 6.0
    L(cr.outputs["Color"], mt.inputs[0])
    L(mt.outputs[0], bs.inputs["Emission Strength"])
    m.diffuse_color = (0.02, 0.016, 0.014, 1)
    return m


M["crater"] = crater_mat()
M["spark"] = simple("Funken", (1.0, 0.5, 0.1), 0.0, 0.3, (1.0, 0.45, 0.08), 40.0)
M["leak"] = simple("Kuehlmittel_Leck", (0.3, 0.8, 1.0), 0.0, 0.05, (0.35, 0.85, 1.0), 12.0)


def jagged_cutter(name, blobs, rough=0.28, spike=0.14, sub=3):
    """Zerklüftete Schneidekörper (verbeulte Kugeln) für Durchbrüche: [(Mitte, Radius, Skalierung)]."""
    bm = bmesh.new()
    for center, radius, scale in blobs:
        res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        off = V((random.random() * 40, random.random() * 40, random.random() * 40))
        for v in res["verts"]:
            d = v.co.normalized()
            k = 1 + rough * mnoise.noise(d * 2.3 + off) + random.uniform(-spike, spike)
            p = d * radius * k
            v.co = V((p.x * scale[0], p.y * scale[1], p.z * scale[2])) + V(center)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["crater"])
    ob = bpy.data.objects.new(name, me)
    HELP.objects.link(ob)
    ob.parent = torso
    ob.location = -WAIST
    ob.hide_render = True
    ob.display_type = "WIRE"
    return ob


cutter = jagged_cutter("Schadensloch", [(HOLE, 3.7, (1.05, 1.05, 0.92)),
                                         (COCKPIT_HIT, 1.35, (1.0, 0.8, 0.9))])
ta.finish(WAIST, torso, cut=cutter)
sl.finish(WAIST, torso, cut=cutter)
cg.finish(WAIST, torso, cut=cutter)

# Reaktorbehälter (dickwandig, ebenfalls aufgerissen)
rv = B("Reaktorbehaelter", bevel=0.06)
rv.cyl(2.6, CH + 1.2, CC, Pd, seg=48)
rv.finish(CC, torso, cut=cutter)

# Der Kern selbst
cr_ = B("Reaktorkern", bevel=0.04)
crd = B("Reaktorkern_Details")
cr_.cyl(0.65, CH - 0.4, CC, M["core_hot"], seg=32)
cr_.cyl(1.15, CH - 1.0, CC, M["core"], seg=32)
cr_.cyl(1.38, CH - 0.6, CC, M["core_glass"], seg=48)
for z in (-2.6, -0.9, 0.9, 2.6):
    cr_.cyl(1.5, 0.28, CC + V((0, 0, z)), Pd, seg=48)
    for k in range(12):
        a = 2 * math.pi * k / 12
        crd.cyl(0.07, 0.1, CC + V((math.cos(a) * 1.5, math.sin(a) * 1.5, z + 0.16)), M["steel"], seg=6)
for k in range(8):                                                  # Brennstäbe
    a = 2 * math.pi * k / 8 + 0.2
    p = CC + V((math.cos(a) * 1.85, math.sin(a) * 1.85, 0))
    cr_.cyl(0.2, CH - 0.8, p, M["rod"], seg=16)
    for z in (-CH / 2 + 0.6, CH / 2 - 0.6):
        cr_.cyl(0.3, 0.35, p + V((0, 0, z)), M["steel"], seg=16)
for k in range(12):                                                 # innere Käfigstreben
    a = 2 * math.pi * k / 12
    p0 = CC + V((math.cos(a) * 2.3, math.sin(a) * 2.3, -CH / 2))
    cr_.between(p0, p0 + V((0, 0, CH)), 0.1, M["steel"], seg=8)
for z in (-CH / 2, CH / 2):
    ring = [CC + V((math.cos(a) * 2.3, math.sin(a) * 2.3, z))
            for a in [2 * math.pi * j / 48 for j in range(49)]]
    crd.tube(ring, 0.12, Pd, seg=8, caps=False)
core = cr_.finish(CC, torso)
crd.finish(CC, core)

# Trümmer, Fetzen, Kabel im und am Loch
dm = B("Kampfschaden", bevel=0.03)
u = HN.cross(V((0, 0, 1))).normalized()
w = u.cross(HN).normalized()
# aufgebogene Panzerfetzen am Rand
for k in range(11):
    a = 2 * math.pi * k / 11 + random.uniform(-0.15, 0.15)
    radial = u * math.cos(a) + w * math.sin(a)
    rr = 3.6 + random.uniform(-0.3, 0.3)
    base = HOLE + radial * rr - HN * 0.9
    tilt = (radial * 0.55 + HN * random.uniform(0.5, 1.0)).normalized()
    ln = random.uniform(1.0, 2.0)
    wd = random.uniform(0.8, 1.5)
    m = frame(tilt, radial.cross(HN), base + tilt * ln / 2)
    pts = [m @ V((x, y, z)) for x, y, z in
           [(-wd / 2, -0.06, -ln / 2), (wd / 2, -0.06, -ln / 2), (-wd / 2, 0.06, -ln / 2),
            (wd / 2, 0.06, -ln / 2), (-wd * 0.3, -0.05, ln / 2), (wd * 0.4, -0.05, ln / 2 - 0.2),
            (-wd * 0.3, 0.05, ln / 2), (wd * 0.4, 0.05, ln / 2 - 0.2), (0.0, 0.0, ln / 2 + 0.25)]]
    dm.hull(pts, P if k % 3 else P2)
# gebrochene Innenstreben
for k in range(5):
    a = 2 * math.pi * k / 5 + 0.4
    radial = u * math.cos(a) + w * math.sin(a)
    p0 = HOLE - HN * 2.0 + radial * 3.0
    p1 = HOLE - HN * 1.6 + radial * random.uniform(0.6, 1.4)
    dm.beam(p0, p1, 0.35, 0.5, Pd, hint=tuple(HN))
    dm.hull([p1 + V((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3)))
             for _ in range(6)], M["steel"])                           # gesplittertes Ende
# heraushängende Kabel mit Funken
for k in range(7):
    a = random.uniform(0, 2 * math.pi)
    radial = u * math.cos(a) + w * math.sin(a)
    p0 = CC + V((0, 0, random.uniform(-2.5, 2.5))) + HN * 2.4
    p1 = HOLE + radial * random.uniform(0.8, 2.4) - HN * 0.6
    drop = random.uniform(2.5, 6.0)
    p2 = p1 + HN * 1.0 - V((0, 0, drop * 0.45))
    p3 = p2 + HN * 0.3 - V((0, 0, drop * 0.55)) + radial * 0.3
    pts = []
    for (a_, b_) in ((p0, p1), (p1, p2), (p2, p3)):
        for t in range(6):
            pts.append(a_.lerp(b_, t / 6))
    pts.append(p3)
    dm.tube(pts, random.uniform(0.07, 0.14), M["cable_y"] if k % 3 == 0 else M["cable"], 8)
    dm.sphere(0.12, p3, M["spark"], 8)
    for j in range(4):
        dm.sphere(0.04, p3 + V((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5),
                                random.uniform(-0.8, 0.1))), M["spark"], 6)
# geborstene Kühlleitung mit austretendem Kühlmittel
pa = CC + V((0, 0, CH / 2 - 0.4)) + HN * 1.6
pb_ = HOLE + w * 1.6 - HN * 0.2
dm.tube([pa, pa.lerp(pb_, 0.5) + V((0, 0, 0.4)), pb_], 0.32, M["yellow"], 12)
for j in range(6):
    dm.cyl(0.07, random.uniform(0.3, 0.7), pb_ + HN * 0.3 - V((0, 0, 0.6 + j * 0.9)) +
           V((random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), 0)), M["leak"], seg=6, r2=0.02)
# Strahlungswarnzeichen neben dem Loch
trefoil(dm, V((1.6, -4.72, 21.2)), (0, -1, 0), 0.9)
# Cockpittreffer: Glassplitter, Funken, verkohlter Rand
for k in range(9):
    a = 2 * math.pi * k / 9 + random.uniform(-0.2, 0.2)
    ax_u, ax_w = V((1, 0, 0)), nrm.cross(V((1, 0, 0))).normalized()
    rr = 1.25 + random.uniform(-0.1, 0.25)
    c0 = COCKPIT_HIT - nrm * 0.15 + (ax_u * math.cos(a) + ax_w * math.sin(a)) * rr
    tip = c0 - (ax_u * math.cos(a) + ax_w * math.sin(a)) * random.uniform(0.3, 0.6) + nrm * 0.05
    dm.hull([c0 + ax_w * 0.12 + nrm * 0.02, c0 - ax_w * 0.12 + nrm * 0.02, c0 + nrm * 0.2,
             tip, tip + nrm * 0.08], M["canopy"])                    # stehengebliebene Glaszacken
for k in range(3):
    p0 = COCKPIT_HIT - nrm * 0.8 + V((random.uniform(-0.6, 0.6), 0, random.uniform(-0.4, 0.4)))
    p1 = COCKPIT_HIT + nrm * 0.4 + V((random.uniform(-0.6, 0.6), random.uniform(0, 0.5), -1.0))
    p2 = p1 + V((0, 0.2, -random.uniform(1.2, 2.4)))
    dm.tube([p0, p0.lerp(p1, 0.5) + nrm * 0.2, p1, p1.lerp(p2, 0.5), p2], 0.06, M["cable"], 6)
    dm.sphere(0.08, p2, M["spark"], 8)
for k in range(5):                                                  # Glasscherben am Boden
    dm.hull([V((6 + random.uniform(-3, 3), 10 + random.uniform(-2, 3), 0.02)) + V(o)
             for o in [(0, 0, 0), (0.6, 0.1, 0), (0.2, 0.5, 0), (0.3, 0.2, 0.06)]], M["canopy"])
dmg = dm.finish(WAIST, torso)
text("Warnung_Reaktor", "GEFAHR  STRAHLUNG", (1.6, -4.78, 19.9), (rad(90), 0, 0), 0.4,
     M["black"], torso, 0.02)

# ================================================================ SHOULDER WEAPONS
# --- links: Raketenwerfer 5x4
ml = B("Raketenwerfer_L", bevel=0.1)
mld = B("Raketenwerfer_L_Details")
MLP = V((-8.4, 0.4, 31.2))
ml.box((2.4, 4.0, 3.6), V((-7.0, 0.0, 28.6)), Pd)                     # Lafette
ml.cyl(1.6, 0.6, V((-7.0, 0.0, 29.6)), M["steel"], seg=32)
ml.box((6.0, 7.4, 4.8), MLP, P)
ml.hull([MLP + V(p) for p in [(-3.1, -3.8, -2.3), (-3.1, 3.8, -2.3), (-3.1, -3.8, 2.3),
                              (-3.1, 3.8, 2.3), (-3.6, -3.2, 0), (-3.6, 3.2, 0)]], P2)
ml.box((6.2, 0.6, 5.0), MLP + V((0, 3.85, 0)), Pd)
for i in range(5):
    for j in range(4):
        p = MLP + V((-2.2 + i * 1.1, 4.12, -1.65 + j * 1.1))
        mld.cyl(0.46, 0.2, p, M["steel"], rot=(rad(90), 0, 0), seg=16)
        mld.cyl(0.36, 0.22, p + V((0, 0.02, 0)), M["black"], rot=(rad(90), 0, 0), seg=16)
        mld.cyl(0.22, 0.25, p + V((0, -0.05, 0)), M["red"], rot=(rad(90), 0, 0), seg=10, r2=0.02)
ml.box((6.1, 0.3, 2.8), MLP + V((0, 4.45, 3.4)), P, rot=(rad(-60), 0, 0))
mld.box((6.0, 0.7, 0.4), MLP + V((0, -2.6, 2.6)), M["hazard"])
plate(mld, [MLP + V(p) for p in [(-3.05, -3.4, -1.9), (-3.05, 3.4, -1.9), (-3.05, 3.4, 1.9),
                                 (-3.05, -3.4, 1.9)]], 0.25, P, (-1, 0, 0))
vent(mld, MLP + V((0, -3.72, 0)), V((1, 0, 0)), V((0, 0, 1)), V((0, -1, 0)), 4.0, 3.2)
mld.greebles(MLP + V((0, 0, 2.42)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 5.4, 4.0, 14,
             [Pd, P2], depth=(0.05, 0.3))
launcher = ml.finish(MLP, torso)
mld.finish(MLP, launcher)
text("Kennung_Werfer", "07", MLP + V((-3.42, 1.8, 1.2)), (rad(90), 0, rad(-90)), 1.5,
     M["black"], launcher, 0.03)

# --- rechts: Zwillings-Maschinenkanone im Drehturm
ac = B("Kanonenturm_R", bevel=0.08)
acd = B("Kanonenturm_R_Details")
ACP = V((8.2, 0.4, 30.0))
ac.cyl(1.7, 3.2, ACP + V((0, 0, -2.0)), Pd, seg=32)
ac.cyl(2.4, 1.0, ACP, Pd, seg=48)
ac.cyl(2.55, 0.3, ACP + V((0, 0, -0.5)), M["steel"], seg=48)
ac.hull([ACP + V(p) for p in [(-2.3, -3.2, 0.5), (2.3, -3.2, 0.5), (-2.3, 2.6, 0.5),
                              (2.3, 2.6, 0.5), (-1.9, -3.0, 3.4), (1.9, -3.0, 3.4),
                              (-1.6, 3.4, 2.9), (1.6, 3.4, 2.9), (0, 3.9, 1.6)]], P)
for ox in (-0.85, 0.85):
    b0 = ACP + V((ox, 3.2, 1.8))
    ac.cyl(0.58, 4.0, b0 + V((0, 2.0, 0)), Pd, rot=(rad(-90), 0, 0), seg=16)
    for k in range(7):
        acd.cyl(0.12, 0.14, b0 + V((0.55 if ox > 0 else -0.55, 0.4 + k * 0.5, 0)), M["black"],
                rot=(0, rad(90), 0), seg=8)
    ac.cyl(0.32, 10.5, b0 + V((0, 5.25, 0)), G, rot=(rad(-90), 0, 0), seg=16)
    ac.box((0.85, 1.4, 0.85), b0 + V((0, 10.9, 0)), G)
    for k in range(3):
        acd.box((0.9, 0.16, 0.4), b0 + V((0, 10.45 + k * 0.42, 0)), M["black"])
acd.tube([ACP + V((0, -3.0, 2.0)), ACP + V((0, -3.9, 1.6)), ACP + V((-0.9, -4.2, 0.2)),
          ACP + V((-2.2, -3.8, -1.2))], 0.38, M["cable"], 12)
for sx2 in (-1, 1):
    acd.box((1.0, 1.0, 0.8), ACP + V((sx2 * 1.7, 1.2, 3.3)), Pd)
    acd.cyl(0.36, 0.12, ACP + V((sx2 * 1.7, 1.72, 3.3)), M["lamp"], rot=(rad(90), 0, 0), seg=16)
plate(acd, [ACP + V(p) for p in [(2.32, -2.8, 0.8), (2.32, 2.3, 0.8), (1.95, 2.6, 2.8),
                                 (1.95, -2.7, 3.1)]], 0.25, P2, (1, 0, 0))
acd.greebles(ACP + V((0, -0.3, 3.3)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 3.0, 4.6, 10,
             [Pd, P2], depth=(0.05, 0.25))
turret = ac.finish(ACP, torso)
acd.finish(ACP, turret)


# ================================================================ ARMS
def upper_arm(sx):
    sd = "L" if sx < 0 else "R"
    S = V((sx * 9.8, 0, 23.4))
    E = V((sx * 10.9, 1.4, 17.8))
    ub = B(f"Oberarm_{sd}", bevel=0.1)
    ud = B(f"Oberarm_{sd}_Details")
    ub.beam(S, E, 2.8, 3.0, P, hint=(1, 0, 0))
    ub.hull([S + V(p) for p in [(sx * 0.6, -2.8, 2.8), (sx * 0.6, 2.8, 2.8), (sx * 2.4, -2.6, 2.2),
                                (sx * 2.4, 2.6, 2.2), (sx * 2.8, -2.4, -2.6), (sx * 2.8, 2.4, -2.6),
                                (sx * 1.8, -2.2, -3.4), (sx * 1.8, 2.2, -3.4), (sx * 0.2, 0, 3.3)]], P2)
    ud.box((0.5, 5.0, 0.55), S + V((sx * 2.75, 0, -1.8)), M["hazard"])
    plate(ud, [S + V(p) for p in [(sx * 2.45, -2.3, 1.6), (sx * 2.45, 2.3, 1.6), (sx * 2.8, 2.1, -1.2),
                                  (sx * 2.8, -2.1, -1.2)]], 0.22, P, (sx, 0, 0))
    ub.cyl(1.9, 3.4, E, Pd, rot=(0, rad(90), 0), seg=40)
    ub.cyl(1.2, 3.8, E, M["steel"], rot=(0, rad(90), 0), seg=32)
    ud.piston(S + V((-sx * 1.1, 1.6, -0.6)), E + V((-sx * 0.9, 1.8, 1.2)), 0.42)
    ud.piston(S + V((-sx * 1.1, -1.6, -0.6)), E + V((-sx * 0.9, -1.8, 1.2)), 0.36)
    bundle(ud, S + V((-sx * 1.3, -0.6, 0.4)), E + V((-sx * 1.5, -0.6, 1.6)), 3, 0.11, 0.5,
           mats=[M["cable"], M["cable_y"], M["cable"]])
    upper = ub.finish(S, torso)
    ud.finish(S, upper)
    return E, upper


# --- links: Gatling-Kanone
E_L, up_L = upper_arm(-1)
gt = B("Gatling_L", bevel=0.08)
gtd = B("Gatling_L_Details")
ax0 = E_L + V((0, 0.6, -0.3))
gt.cyl(2.3, 6.6, ax0 + V((0, 3.3, 0)), P, rot=(rad(-90), 0, 0), seg=8, smooth=False)
gt.cyl(2.45, 0.6, ax0 + V((0, 5.4, 0)), M["hazard"], rot=(rad(-90), 0, 0), seg=8, smooth=False)
gt.cyl(1.6, 1.0, ax0 + V((0, 7.1, 0)), Pd, rot=(rad(-90), 0, 0), seg=40)
for b in range(6):
    a = b * math.pi / 3
    off = V((math.cos(a) * 0.92, 0, math.sin(a) * 0.92))
    gt.cyl(0.29, 9.0, ax0 + off + V((0, 12.1, 0)), G, rot=(rad(-90), 0, 0), seg=12)
    gtd.cyl(0.15, 0.1, ax0 + off + V((0, 16.62, 0)), M["black"], rot=(rad(-90), 0, 0), seg=8)
for y in (9.0, 12.2, 15.4):
    gt.cyl(1.4, 0.45, ax0 + V((0, y, 0)), Pd, rot=(rad(-90), 0, 0), seg=40)
gt.cyl(0.45, 9.2, ax0 + V((0, 12.1, 0)), M["steel"], rot=(rad(-90), 0, 0), seg=12)
gt.cyl(2.0, 2.8, ax0 + V((0, 2.8, -2.9)), P2, rot=(0, rad(90), 0), seg=40)  # Munitionstrommel
for sx2 in (-1, 1):
    for k in range(8):
        a = 2 * math.pi * k / 8
        gtd.cyl(0.1, 0.15, ax0 + V((sx2 * 1.45, 2.8 + math.cos(a) * 1.6, -2.9 + math.sin(a) * 1.6)),
                M["steel"], rot=(0, rad(90), 0), seg=6)
gtd.tube([ax0 + V((0, 4.4, -2.2)), ax0 + V((0, 5.6, -1.9)), ax0 + V((0, 6.4, -1.2))], 0.42,
         M["cable"], 10)
vent(gtd, ax0 + V((-2.12, 3.3, 0.9)), V((0, 1, 0)), V((0, 0, 1)), V((-1, 0, 0)), 4.0, 0.9)
plate(gtd, [ax0 + V(p) for p in [(-0.9, 0.6, 2.25), (0.9, 0.6, 2.25), (0.9, 6.2, 2.25),
                                 (-0.9, 6.2, 2.25)]], 0.25, P2, (0, 0, 1))
gat = gt.finish(E_L, up_L)
gtd.finish(E_L, gat)

# --- rechts: Arm im Kampf abgerissen – nur der Schulterstumpf ist übrig
M["oil"] = simple("Hydraulikoel", (0.012, 0.01, 0.008), 0.0, 0.04)
SR = V((9.8, 0, 23.4))
st = B("Schulterstumpf_R", bevel=0.1)
std = B("Schulterstumpf_R_Details")
st.hull([SR + V(p) for p in [(0.6, -2.8, 2.8), (0.6, 2.8, 2.8), (2.4, -2.6, 2.2), (2.4, 2.6, 2.2),
                             (2.6, -2.4, -0.4), (2.6, 2.0, 0.2), (1.6, -2.0, -1.4), (0.2, 0, 3.3)]], P2)
st.cyl(1.9, 2.4, SR + V((0.9, 0, -0.6)), Pd, rot=(0, rad(90), 0), seg=40)        # Schultergelenk
st.cyl(1.2, 3.0, SR + V((1.4, 0, -0.6)), M["steel"], rot=(0, rad(90), 0), seg=32)
# abgerissener Oberarmrest: kurzer Träger mit zerfetztem, verkohltem Ende
d_arm = (V((10.9, 1.4, 17.8)) - SR).normalized()
stub_end = SR + d_arm * 2.6
st.beam(SR, stub_end, 2.6, 2.8, P, hint=(1, 0, 0))
st.hull([stub_end + V((random.uniform(-1.4, 1.4), random.uniform(-1.4, 1.4), random.uniform(-1.0, 0.3)))
         for _ in range(10)], M["crater"])
for k in range(6):                                                   # zerfetzte Blechzungen
    a = 2 * math.pi * k / 6 + random.uniform(-0.3, 0.3)
    q = stub_end + V((math.cos(a) * 1.3, math.sin(a) * 1.3, 0.2))
    tip = q + d_arm * random.uniform(0.6, 1.3) + V((math.cos(a), math.sin(a), 0)) * 0.6
    std.hull([q + V((0.3, 0, 0)), q - V((0.3, 0, 0)), q + V((0, 0.3, 0.1)), tip, tip + V((0, 0, 0.1))], P)
# abgerissene Hydraulikzylinder
for oy, r in ((1.6, 0.42), (-1.6, 0.36)):
    a0 = SR + V((-1.1, oy, -0.6))
    std.between(a0, a0 + d_arm * 2.2, r, Pd, seg=16)
    std.between(a0 + d_arm * 2.2, a0 + d_arm * 3.4 + V((0.3, 0.2, 0)), r * 0.45, M["steel"], seg=12)
    for j in range(5):                                               # Öl tropft
        std.cyl(0.05, random.uniform(0.3, 0.8), a0 + d_arm * 2.0 - V((0, 0, 0.5 + j * 0.8)),
                M["oil"], seg=6, r2=0.015)
# heraushängende Kabel mit Funken
for k in range(6):
    p0 = SR + V((random.uniform(0.5, 1.5), random.uniform(-1.2, 1.2), random.uniform(-0.8, 0.4)))
    p1 = stub_end + V((random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), -0.4))
    drop = random.uniform(2.0, 5.0)
    p2 = p1 + d_arm * 0.4 - V((0, 0, drop))
    std.tube([p0, p0.lerp(p1, 0.5) + V((0, 0, 0.2)), p1, p1.lerp(p2, 0.4) + d_arm * 0.3, p2],
             random.uniform(0.08, 0.15), M["cable_y"] if k % 2 else M["cable"], 8)
    std.sphere(0.12, p2, M["spark"], 8)
    for j in range(3):
        std.sphere(0.04, p2 + V((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4),
                                 random.uniform(-0.6, 0.0))), M["spark"], 6)
trefoil(std, SR + V((2.62, 0, 1.0)), (1, 0, 0), 0.5)
stump = st.finish(SR, torso)
std.finish(SR, stump)

# --- die abgerissene Schienenkanone liegt im Dreck
rg = B("Wrack_Schienenkanone", bevel=0.08)
rgd = B("Wrack_Schienenkanone_Details")
ax1 = V((0, 0, 0))
rg.box((3.4, 6.0, 3.6), ax1 + V((0, 2.4, 0)), P)
for k in range(1, 13, 2):
    rgd.box((3.5, 0.14, 3.7), ax1 + V((0, k * 0.42, 0)), Pd)
rg.box((1.7, 17.0, 1.3), ax1 + V((0, 13.6, 0)), G)
for oz in (-0.95, 0.95):
    rg.box((1.2, 16.4, 0.45), ax1 + V((0, 13.8, oz)), M["steel"])
    rgd.box((0.4, 15.6, 0.08), ax1 + V((0, 14.0, oz * 0.8)), M["steel"])   # Schienen erloschen
for k in range(11):
    if k in (6, 7):
        continue                                                     # zwei Spulen herausgebrochen
    rg.box((2.5, 0.55, 3.0), ax1 + V((0, 6.4 + k * 1.3, 0)), M["copper"])
    rg.box((2.65, 0.14, 3.15), ax1 + V((0, 6.4 + k * 1.3, 0)), Pd)
rg.box((2.4, 1.0, 2.6), ax1 + V((0, 22.2, 0)), Pd)
# abgerissenes Gelenk am hinteren Ende: Unterarmrest, verkohlt
rg.cyl(1.9, 3.4, ax1 + V((0, -1.0, 0.4)), Pd, rot=(0, rad(90), 0), seg=40)
rg.hull([ax1 + V((random.uniform(-1.6, 1.6), random.uniform(-3.4, -1.8), random.uniform(-0.6, 2.2)))
         for _ in range(10)], M["crater"])
for k in range(4):
    p0 = ax1 + V((random.uniform(-1, 1), -1.5, random.uniform(-0.5, 1.5)))
    rgd.tube([p0, p0 + V((random.uniform(-1, 1), -1.5, -0.6)), p0 + V((random.uniform(-2, 2), -3.0, -1.6))],
             0.12, M["cable_y"] if k % 2 else M["cable"], 8)
rgd.greebles(ax1 + V((1.72, 2.4, 0)), V((0, 1, 0)), V((0, 0, 1)), V((1, 0, 0)), 5.4, 3.0, 12,
             [Pd, P2], depth=(0.05, 0.3))
rgd.box((3.5, 1.4, 0.45), ax1 + V((0, 4.6, 1.95)), M["hazard"])
trefoil(rgd, ax1 + V((0, -0.62, 0.6)), (0, -1, 0), 0.6)
wreck = rg.finish((0, 0, 0), coll=ENV)
wreck_d = rgd.finish((0, 0, 0), wreck, coll=ENV)
wreck.location = (19.0, 4.0, 1.25)
wreck.rotation_euler = (rad(-3), rad(78), rad(28))
# Schleifspur + Erdwall
wb = B("Erdwall_Wrack")
for k in range(26):
    q = V((19.0, 4.0, 0)) + V((math.sin(rad(-28)), math.cos(rad(-28)), 0)) * (-3 - k * 0.45)
    wb.rock(random.uniform(0.3, 0.8), q + V((random.uniform(-2.2, 2.2), 0, 0.1)), M["ground"])
wb.finish((0, 0, 0), coll=ENV)

# ================================================================ LEGS
STEP = {-1: 3.2, 1: -2.8}
FEET = {}
for sx in SIDES:
    sd = "L" if sx < 0 else "R"
    H = V((sx * 5.2, 0.0, 15.2))
    F = V((sx * 6.8, STEP[sx], 0.0))
    A = F + V((0, -1.1, 3.4))
    K = V((sx * 6.5, (H.y + A.y) / 2 + 3.0, 9.4))
    FEET[sd] = F
    hip = empty(f"Huefte_{sd}", H, pelvis)

    th = B(f"Oberschenkel_{sd}", bevel=0.12)
    tdd = B(f"Oberschenkel_{sd}_Details")
    th.beam(H, K, 4.0, 4.4, P, hint=(1, 0, 0))
    th.hull([H + V(p) for p in [(sx * 1.8, -2.2, 1.2), (sx * 1.8, 2.4, 1.0), (sx * 2.6, -2.0, -0.4),
                                (sx * 2.6, 2.2, -0.6), (sx * 2.0, -1.6, -4.8), (sx * 2.0, 1.8, -4.6),
                                (sx * 2.8, 0.2, -2.6)]], P2)
    plate(tdd, [H + V(p) for p in [(-1.6, 2.22, -0.8), (1.6, 2.22, -0.8),
                                   (1.6, 3.2, -4.6), (-1.6, 3.2, -4.6)]], 0.3, P2, (0, 1, 0))
    th.cyl(2.4, 4.2, K, Pd, rot=(0, rad(90), 0), seg=40)
    th.cyl(1.6, 4.6, K, M["steel"], rot=(0, rad(90), 0), seg=32)
    for s2 in (-1, 1):
        for k in range(10):
            a = 2 * math.pi * k / 10
            tdd.cyl(0.1, 0.15, K + V((s2 * 2.15, math.cos(a) * 2.0, math.sin(a) * 2.0)), M["steel"],
                    rot=(0, rad(90), 0), seg=6)
    for ox in (-2.0, 2.0):
        tdd.piston(H + V((ox, -1.8, -0.6)), K + V((ox, -2.2, 1.6)), 0.5)
    bundle(tdd, H + V((-sx * 1.9, 0.6, -1.0)), K + V((-sx * 2.1, -0.4, 1.4)), 4, 0.11, 0.7,
           mats=[M["cable"], M["cable_y"]])
    tdd.greebles(H.lerp(K, 0.5) + V((-sx * 2.02, 0, 0)), V((0, 1, 0)), (K - H).normalized(),
                 V((-sx, 0, 0)), 2.6, 3.0, 10, [Pd, P2], depth=(0.05, 0.3))
    thigh = th.finish(H, hip)
    tdd.finish(H, thigh)

    sh = B(f"Unterschenkel_{sd}", bevel=0.12)
    sdd = B(f"Unterschenkel_{sd}_Details")
    sh.hull([K + V(p) for p in [(-2.3, 1.8, 2.4), (2.3, 1.8, 2.4), (-2.5, 3.2, 0.0), (2.5, 3.2, 0.0),
                                (-2.1, 2.9, -3.4), (2.1, 2.9, -3.4), (0, 3.9, -0.8),
                                (-2.1, 1.6, -3.2), (2.1, 1.6, -3.2)]], P)
    plate(sdd, [K + V(p) for p in [(-1.6, 3.3, 0.9), (1.6, 3.3, 0.9), (1.4, 3.15, -2.4),
                                   (-1.4, 3.15, -2.4)]], 0.25, P2, (0, 1, 0))
    sh.between(K, A, 2.7, P, seg=6, r2=2.0, hint=(1, 0, 0), smooth=False)
    sh.hull([K.lerp(A, t) + V(p) for t, p in
             [(0.25, (-2.0, 2.1, 0)), (0.25, (2.0, 2.1, 0)), (0.9, (-1.5, 1.7, 0)),
              (0.9, (1.5, 1.7, 0)), (0.25, (-1.7, 2.9, 0)), (0.25, (1.7, 2.9, 0)),
              (0.85, (-1.2, 2.3, 0)), (0.85, (1.2, 2.3, 0))]], P2)
    sh.between(K.lerp(A, 0.15), K.lerp(A, 0.22), 2.75, M["hazard"], seg=6, r2=2.7,
               hint=(1, 0, 0), smooth=False)
    for ox in (-1.2, 1.2):
        sdd.piston(K + V((ox, -2.1, -0.4)), A + V((ox * 0.8, -1.9, 1.0)), 0.45)
    sdd.greebles(K.lerp(A, 0.5) + V((sx * 2.12, 0, 0)), V((0, 1, 0)), (K - A).normalized(),
                 V((sx, 0, 0)), 1.8, 3.4, 10, [Pd, P2], depth=(0.05, 0.25))
    bundle(sdd, K + V((-sx * 1.6, -1.4, -0.4)), A + V((-sx * 1.2, -1.2, 1.0)), 3, 0.1, -0.5,
           mats=[M["cable"], M["cable_y"]])
    sh.sphere(1.8, A, Pd, 40)
    sh.cyl(2.0, 0.4, A + V((0, 0, 1.2)), M["steel"], seg=40)
    shin = sh.finish(K, thigh)
    sdd.finish(K, shin)

    ft = B(f"Fuss_{sd}", bevel=0.12)
    fdd = B(f"Fuss_{sd}_Details")
    ft.hull([F + V(p) for p in [(-2.6, -2.2, 0.0), (2.6, -2.2, 0.0), (-2.7, 2.4, 0.0),
                                (2.7, 2.4, 0.0), (-1.9, -1.6, 2.6), (1.9, -1.6, 2.6),
                                (-1.9, 1.6, 2.6), (1.9, 1.6, 2.6)]], Pd)
    plate(fdd, [F + V(p) for p in [(-1.7, -1.4, 2.62), (1.7, -1.4, 2.62), (1.7, 1.4, 2.62),
                                   (-1.7, 1.4, 2.62)]], 0.25, P2, (0, 0, 1))
    for tx, ty in [(0.0, 1.0), (-0.75, 0.62), (0.75, 0.62)]:
        d = V((tx, ty, 0)).normalized()
        ln = 6.6 if tx == 0 else 5.0
        b0 = F + d * 1.6
        tip = F + d * ln
        sv = V((-d.y, d.x, 0))
        ft.hull([b0 + sv * 1.35, b0 - sv * 1.35, b0 + sv * 1.2 + V((0, 0, 1.9)),
                 b0 - sv * 1.2 + V((0, 0, 1.9)), tip + sv * 0.8, tip - sv * 0.8,
                 tip + sv * 0.65 + V((0, 0, 0.95)), tip - sv * 0.65 + V((0, 0, 0.95)),
                 tip + d * 1.2 + V((0, 0, 0.12))], P)
        ft.hull([tip + d * 0.8 + sv * 0.45, tip + d * 0.8 - sv * 0.45,
                 tip + d * 0.8 + V((0, 0, 0.8)), tip + d * 2.4 + V((0, 0, 0.05))], M["steel"])
        fdd.box((1.5, 0.5, 0.35), b0 + d * 2.0 + V((0, 0, 1.68)), M["hazard"],
                rot=(0, 0, math.atan2(-d.x, d.y)))
        fdd.piston(F + V((0, 0, 2.4)) + d * 0.6, b0 + d * 1.6 + V((0, 0, 1.4)), 0.22)
    ft.hull([F + V(p) for p in [(-1.2, -1.9, 0), (1.2, -1.9, 0), (-0.9, -1.9, 2.1),
                                (0.9, -1.9, 2.1), (0, -5.6, 0.12), (-0.5, -4.8, 1.0),
                                (0.5, -4.8, 1.0)]], P)
    ft.box((4.8, 4.8, 0.35), F + V((0, 0.1, 0.18)), M["rubber"])
    for ox in (-1.6, 1.6):
        fdd.piston(A + V((ox, 0.4, 0.2)), F + V((ox * 0.9, 2.0, 1.8)), 0.32)
    foot = ft.finish(A, shin)
    fdd.finish(A, foot)

# ================================================================ ENVIRONMENT
ev = B("Schlachtfeld")
ev.box((12000, 12000, 1), (0, 0, -0.5), M["ground"])
for _ in range(10):
    c = V((random.uniform(-70, 70), random.uniform(-50, 70), 0))
    if abs(c.x) < 16 and -20 < c.y < 30:
        continue
    r = random.uniform(2.5, 6)
    ev.cyl(r, 0.04, c + V((0, 0, 0.02)), M["burnt"], seg=40)
    for k in range(int(r * 4)):
        a = 2 * math.pi * k / int(r * 4) + random.uniform(-0.1, 0.1)
        ev.rock(random.uniform(0.3, 0.8), c + V((math.cos(a) * r, math.sin(a) * r, 0.1)),
                M["ground"])


def ruin(base, w, h, rot_z):
    Rz = Matrix.Rotation(rot_z, 4, "Z")
    pts = []
    n = 6
    for k in range(n + 1):
        x = -w / 2 + w * k / n
        top = h * random.uniform(0.35, 1.0)
        for y in (-0.35, 0.35):
            pts.append(base + Rz @ V((x, y, 0)))
            pts.append(base + Rz @ V((x, y, top)))
    for k in range(n):
        ev.hull(pts[k * 4:(k + 2) * 4], M["concrete"])
    for _ in range(6):
        ev.rock(random.uniform(0.3, 1.0), base + Rz @ V((random.uniform(-w, w) * 0.6,
                random.uniform(0.6, 2.5) * random.choice((-1, 1)), 0.2)), M["concrete"])
    for k in range(3):
        p = base + Rz @ V((random.uniform(-w / 2, w / 2), 0, h * 0.5))
        ev.between(p, p + V((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 1.6)), 0.04,
                   M["steel"], seg=6)


for base, w, h, rz in [((-48, 32, 0), 12, 7, 0.4), ((-38, 4, 0), 9, 10, 1.3),
                       ((30, 24, 0), 14, 6, -0.3), ((38, -12, 0), 8, 12, 1.1),
                       ((-24, -36, 0), 10, 8, 0.2), ((14, 52, 0), 7, 4, 0.9),
                       ((-6, -46, 0), 12, 9, 0.05)]:
    ruin(V(base), w, h, rz)
for k in range(12):
    c = V((-22 + k * 3.8 + random.uniform(-0.5, 0.5), 26 + random.uniform(-1, 1), 0))
    if abs(c.x) < 7:
        continue
    for a in (0, 2.09, 4.19):
        d = V((math.cos(a), math.sin(a) * 0.6, 0.8)).normalized()
        ev.beam(c - d * 1.2 + V((0, 0, 0.8)), c + d * 1.2 + V((0, 0, 0.8)), 0.25, 0.25,
                M["steel"], hint=(0, 0, 1))
for _ in range(260):
    x, y = random.uniform(-80, 80), random.uniform(-60, 80)
    if abs(x) < 12 and -8 < y < 12:
        continue
    ev.rock(random.uniform(0.1, 0.6), (x, y, 0.05), random.choice((M["concrete"], M["ground"])))
for hp in (V((-9.0, 17.0, 0)), V((-10.2, 16.2, 0))):                  # zwei Soldaten
    for ox in (-0.11, 0.11):
        ev.cyl(0.08, 0.85, hp + V((ox, 0, 0.43)), M["uniform"], seg=8)
    ev.cyl(0.22, 0.65, hp + V((0, 0, 1.18)), M["uniform"], seg=12, r2=0.19)
    ev.sphere(0.11, hp + V((0, 0, 1.62)), M["skin"], 12)
    ev.sphere(0.14, hp + V((0, 0, 1.68)), M["uniform"], 12)
ev.finish((0, 0, 0), coll=ENV)

# ================================================================ LIGHT / WORLD / CAMERA
world = bpy.data.worlds.new("Himmel")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.air_density = 1.2
sky.dust_density = 2.0
world.node_tree.links.new(sky.outputs[0], bg.inputs[0])

# Licht des Reaktorkerns (wirft das Käfigmuster auf die Umgebung)
# Reaktorlicht: zwischen Kern und Durchbruch, damit es aus dem Loch dringt
for k, z in enumerate((-2.4, 0.0, 2.4)):
    light(f"Reaktorlicht_{k}", "POINT", CC + HN * 2.0 + V((0, 0, z)), (0, 0, 0), 9000,
          (0.38, 0.8, 1.0), 0.3)
light("Kraterglut", "POINT", HOLE - HN * 0.4, (0, 0, 0), 600, (1.0, 0.4, 0.1), 0.5)
light("Cockpit_Notlicht", "POINT", COCKPIT_HIT - nrm * 1.6, (0, 0, 0), 250, (1.0, 0.12, 0.05), 0.4)
light("Schulterglut", "POINT", SR + d_arm * 3.6 + V((0.8, 0, 0)), (0, 0, 0), 400, (1.0, 0.4, 0.1), 0.4)

if shot == "nacht":
    sky.sun_elevation = rad(-3)
    sky.sun_rotation = rad(140)
    bg.inputs[1].default_value = 0.8
    light("Mond", "SUN", (0, 0, 50), (rad(60), 0, rad(-40)), 0.2, (0.55, 0.65, 1.0), 1)
    for x in (-1.8, -0.6, 0.6):
        light(f"Stirnlicht_{x}", "SPOT", (x, 7.4, 28.0), (rad(65), 0, 0), 30000, (1.0, 0.9, 0.75),
              0.2, 40)
    expo = 0.4
else:
    sky.sun_elevation = rad(12)
    sky.sun_rotation = rad(140)
    bg.inputs[1].default_value = 0.35
    light("Sonne", "SUN", (0, 0, 50), (rad(70), 0, rad(-130)), 3.2, (1.0, 0.78, 0.55), 2.0)
    light("Aufhellung", "AREA", (-40, 40, 30), (rad(60), 0, rad(-135)), 35000, (0.6, 0.7, 0.9), 30)
    light("Randlicht", "AREA", (30, -35, 35), (rad(55), 0, rad(40)), 45000, (0.9, 0.85, 0.8), 20)
    expo = -0.7

SHOTS = {
    "hero": ((-34, 50, 3.0), (0, 2, 18.0), 24),
    "reaktor": ((-34, -32, 22), (-3.0, -3.0, 22.5), 30),
    "front": ((0, 70, 14), (0, 3, 19.0), 30),
    "side": ((-78, -2, 17), (0, -1, 18.5), 34),
    "nacht": ((-30, -36, 6), (-2.0, -3.0, 20.5), 24),
    "wrack": ((52, 30, 13), (10.0, 2.0, 15.5), 22),
}
camera(SHOTS, shot)
finalize(root, exposure=expo, clamp_direct=20.0 if shot == "nacht" else 0.0)
