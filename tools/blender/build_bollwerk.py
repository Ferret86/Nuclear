"""
BW-9 „BOLLWERK“ – gigantischer zweibeiniger Kampfroboter (schwerer Mech-Stil, eigener Entwurf).

Facettierter Keil-Torso mit Cockpitscheibe, Raketenwerfer auf der linken Schulter,
Zwillings-Maschinenkanonenturm auf der rechten Schulter, Gatling-Kanone am linken Arm,
Schienenkanone mit Kupferspulen am rechten Arm. Stämmige Beine mit Kniepanzern und
dreizehigen Klauenfüßen. Dreifarbige Tarnlackierung.

Komplett prozedural (keine heruntergeladenen Modelle/Texturen).

Aufruf:
    blender -b -P tools/blender/build_bollwerk.py -- \
        --blend assets/models/bollwerk9/bollwerk9.blend \
        --glb   assets/models/bollwerk9/bollwerk9.glb \
        --render renders/bollwerk9_hero.png --samples 256 --res 1600 900 --shot hero

Koordinaten: X = rechts, Y = vorne, Z = oben, 1 Einheit = 1 m. Höhe ca. 30 m.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robolib import *  # noqa: F401,F403

ROBOT.name = "BOLLWERK9"
random.seed(99)

M.update({
    "paint": painted("Tarnlack", (0.19, 0.21, 0.165), rust=0.2, rough=0.55,
                     camo=((0.1, 0.11, 0.095), (0.33, 0.315, 0.26))),
    "paint2": painted("Panzergrau", (0.13, 0.14, 0.14), rust=0.25, rough=0.5),
    "dark": painted("Stahl_Dunkel", (0.04, 0.042, 0.045), rust=0.3, rough=0.5, metal_base=0.6),
    "hazard": painted("Warnmarkierung", (0.6, 0.05, 0.03), rust=0.1, hazard=True,
                      hazard_cols=((0.55, 0.04, 0.03), (0.75, 0.75, 0.72))),
    "red": painted("Signalrot", (0.5, 0.04, 0.03), rust=0.1, rough=0.5),
    "chrome": simple("Hydraulik_Chrom", (0.85, 0.85, 0.87), 1.0, 0.12),
    "steel": simple("Stahl_Blank", (0.5, 0.5, 0.52), 1.0, 0.35),
    "gun": simple("Waffenstahl", (0.06, 0.06, 0.065), 1.0, 0.4),
    "copper": simple("Kupferspule", (0.75, 0.36, 0.18), 1.0, 0.3),
    "black": simple("Schwarz", (0.01, 0.01, 0.01), 0.0, 0.6),
    "rubber": simple("Gummi", (0.025, 0.025, 0.025), 0.0, 0.85),
    "cable": simple("Kabel", (0.03, 0.03, 0.032), 0.0, 0.45),
    "soot": simple("Russ", (0.015, 0.013, 0.012), 0.0, 1.0),
    "canopy": simple("Cockpitglas", (0.02, 0.025, 0.03), 0.0, 0.04, (1.0, 0.55, 0.2), 0.6),
    "lamp": simple("Suchscheinwerfer", (1, 1, 1), 0.0, 0.1, (1.0, 0.9, 0.75), 30.0),
    "sensor": simple("Sensor_Rot", (1.0, 0.05, 0.02), 0.0, 0.2, (1.0, 0.05, 0.02), 25.0),
    "rail": simple("Schiene_Leuchten", (0.3, 0.7, 1.0), 0.0, 0.2, (0.3, 0.7, 1.0), 15.0),
    # Umgebung
    "ground": painted("Staubboden", (0.065, 0.055, 0.045), rust=0.2, wear=0.0, rough=0.9, dirt=0.0),
    "concrete": painted("Beton", (0.28, 0.27, 0.25), rust=0.15, wear=0.0, rough=0.85, dirt=0.8),
    "burnt": simple("Verbrannt", (0.02, 0.018, 0.016), 0.0, 0.9),
    "uniform": simple("Uniform", (0.12, 0.13, 0.09), 0.0, 0.8),
    "skin": simple("Haut", (0.5, 0.33, 0.25), 0.0, 0.6),
})
P, P2, Pd, G = M["paint"], M["paint2"], M["dark"], M["gun"]
SIDES = (-1, 1)


def mirror(pts, sx):
    return [(sx * abs(x) if x != 0 else 0, y, z) for x, y, z in pts]


def both(pts):
    """Punkte für beide Seiten (x und -x) erzeugen."""
    out = []
    for x, y, z in pts:
        out.append((x, y, z))
        if x != 0:
            out.append((-x, y, z))
    return out


# ================================================================ PELVIS
root = empty("BOLLWERK9", (0, 0, 0))
PELV = V((0, 0, 14.0))
pb = B("Becken", bevel=0.1)
pd = B("Becken_Details")
pb.hull(both([(3.2, -2.6, 12.4), (3.2, 2.4, 12.4), (3.4, -2.8, 15.6), (3.4, 2.6, 15.6),
              (2.0, 3.6, 13.6)]), Pd)
pb.hull(both([(1.8, 2.6, 11.4), (1.8, 3.9, 12.4), (2.2, 3.3, 15.0), (2.2, 2.4, 15.0)]), P)  # Schurz
for sx in SIDES:
    pb.cyl(1.9, 2.0, (sx * 3.7, 0, 13.6), Pd, rot=(0, rad(90), 0), seg=32)
pd.greebles((0, 0, 12.38), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, -1)), 5.8, 4.6, 12, [Pd, P2])
pd.cyl(2.3, 1.4, (0, 0, 16.0), Pd, seg=40)
pd.cyl(2.45, 0.3, (0, 0, 16.4), M["steel"], seg=40)
pelvis = pb.finish(PELV, root)
pd.finish(PELV, pelvis)

# ================================================================ TORSO
WAIST = V((0, 0, 16.6))
tb = B("Torso", bevel=0.1)
td = B("Torso_Details")
# Zentraler Keil-Torso
tb.hull(both([(3.8, -3.2, 16.8), (3.8, 2.6, 16.8), (2.2, 4.2, 16.8),
              (2.4, 6.2, 19.8),
              (4.6, -3.6, 23.2), (4.6, 2.2, 23.2), (2.8, 4.4, 23.2),
              (3.4, -2.6, 24.3), (3.4, 1.6, 24.3)]), P)
# Cockpitscheibe auf der oberen Frontschräge
edge_top, edge_nose = V((0, 4.4, 23.2)), V((0, 6.2, 19.8))
nrm = V((0, 3.4, 1.8)).normalized()
cp = []
for t in (0.18, 0.5):
    for x in (-1.7, 1.7):
        p = edge_top.lerp(edge_nose, t) + V((x * (1.0 - 0.15 * t), 0, 0))
        cp += [p + nrm * 0.02, p + nrm * 0.28]
tb.hull(cp, M["canopy"])
# Scheibenrahmen + Stirnplatte
fr_a, fr_b = edge_top.lerp(edge_nose, 0.12), edge_top.lerp(edge_nose, 0.56)
for x in (-1.95, 1.95):
    td.beam(fr_a + V((x, 0, 0)) + nrm * 0.15, fr_b + V((x, 0, 0)) + nrm * 0.15, 0.3, 0.4, Pd,
            hint=(1, 0, 0))
td.beam(fr_b + V((-2, 0, 0)) + nrm * 0.2, fr_b + V((2, 0, 0)) + nrm * 0.2, 0.35, 0.35, Pd,
        hint=(0, 0, 1))
tb.hull(both([(2.6, 3.2, 24.0), (2.6, 4.9, 23.4), (1.6, 5.3, 23.2), (2.2, 2.6, 24.6),
              (1.2, 4.6, 24.1)]), P2)
# Unterer Bug: Sensorkugel + Lampen
td.sphere(0.7, (0, 6.0, 18.6), Pd, 24)
td.cyl(0.32, 0.2, (0, 6.62, 18.6), M["sensor"], rot=(rad(90), 0, 0), seg=16)
for sx in SIDES:
    td.box((0.9, 0.7, 0.6), (sx * 1.9, 5.0, 17.6), Pd, rot=(rad(-30), 0, 0))
    td.cyl(0.24, 0.1, (sx * 1.9, 5.36, 17.5), M["lamp"], rot=(rad(60), 0, 0), seg=16)
# Seitentorsos
for sx in SIDES:
    tb.hull(mirror([(3.6, -3.4, 17.0), (6.2, -3.0, 17.4), (3.6, 3.6, 17.0), (6.0, 3.0, 17.4),
                    (3.6, -3.6, 23.0), (6.4, -3.2, 22.4), (3.6, 3.4, 23.0), (6.2, 2.8, 22.4),
                    (6.7, 0, 20.0)], sx), P)
    # Kühlschlitze vorn
    for k in range(6):
        td.box((1.8, 0.25, 0.16), (sx * 4.9, 3.35, 18.2 + k * 0.6), M["black"],
               rot=(rad(-10), 0, sx * rad(-12)))
    td.box((2.1, 0.12, 3.8), (sx * 4.9, 3.25, 19.7), Pd, rot=(0, 0, sx * rad(-12)))
    # Nebelwerfer
    for k in range(4):
        td.cyl(0.22, 0.9, None, M["gun"], seg=12,
               m=frame(V((sx * 1, 0.6, 0.7)), (0, 0, 1), V((sx * 6.4, -1.6 + k * 0.55, 22.1))))
    td.rivets_line((sx * 6.55, -2.6, 18.0), (sx * 6.55, 2.4, 18.0), (sx, 0, 0), 11, 0.08)
    td.greebles((sx * 6.45, 0, 20.2), V((0, -sx, 0)), V((0, 0, 1)), V((sx, 0, 0)), 4.0, 2.6, 10,
                [Pd, P2], depth=(0.05, 0.3))
    # Schultergelenk
    tb.sphere(1.7, (sx * 7.0, 0, 21.0), Pd, 32)
    tb.cyl(1.9, 1.0, (sx * 6.6, 0, 21.0), P2, rot=(0, rad(90), 0), seg=32)
# Rücken: Reaktor, Kühlrippen, Abgasrohre, Antenne
tb.hull(both([(3.0, -3.4, 17.6), (3.0, -6.0, 18.4), (3.0, -6.0, 23.0), (3.0, -3.4, 23.6),
              (2.2, -6.6, 20.6)]), P2)
for k in range(15):
    td.box((0.1, 0.9, 3.8), (-2.6 + k * 0.37, -6.4, 20.6), M["steel"])
for sx in SIDES:
    td.cyl(0.55, 2.4, None, Pd, seg=24,
           m=frame(V((sx * 0.2, -0.6, 1)), (0, 0, 1), V((sx * 1.8, -5.2, 24.3))))
    td.cyl(0.5, 0.6, None, M["soot"], seg=24,
           m=frame(V((sx * 0.2, -0.6, 1)), (0, 0, 1), V((sx * 1.97, -5.7, 25.6))))
am = V((2.6, -2.8, 24.3))
td.between(am, am + V((0, -0.4, 5.5)), 0.08, M["steel"], seg=8)
td.between(am + V((-0.6, -0.2, 3.5)), am + V((0.6, -0.2, 3.5)), 0.04, M["steel"], seg=6)
td.sphere(0.13, am + V((0, -0.4, 5.6)), M["sensor"], 10)
td.sphere(1.0, (-1.8, -1.2, 24.3), Pd, 24)                                 # Radarkuppel
td.cyl(1.1, 0.2, (-1.8, -1.2, 24.0), M["steel"], seg=24)
td.box((2.2, 0.15, 0.8), (-1.8, -1.2, 25.4), M["steel"])
# Rückenkabel zu den Schultern
for sx in SIDES:
    for k in range(3):
        td.cable((sx * 3.4, -2.0 - k * 0.4, 23.6), (sx * 6.2, -1.2 - k * 0.4, 24.6), 0.12,
                 M["cable"], sag=-0.3)
torso = tb.finish(WAIST, pelvis)
td.finish(WAIST, torso)
for sx in SIDES:
    text(f"Kennung_{'L' if sx < 0 else 'R'}", "BW-9", (sx * 6.62, 0.6, 18.6),
         (rad(90), 0, rad(90) * sx), 1.0, M["black"], torso, 0.03)

# ================================================================ SHOULDER WEAPONS
# --- links: Raketenwerfer (4x3 Rohre, Klappe hochgestellt)
ml = B("Raketenwerfer_L", bevel=0.08)
mld = B("Raketenwerfer_L_Details")
MLP = V((-6.4, 0.2, 25.8))
ml.box((1.9, 3.2, 2.8), V((-5.3, -0.2, 23.4)), Pd)                     # Lafette
ml.box((2.2, 3.6, 0.4), V((-5.3, -0.2, 24.1)), M["hazard"])
ml.box((4.4, 5.6, 3.4), MLP, P)
ml.hull([MLP + V(p) for p in [(-2.4, -2.9, -1.6), (-2.4, 2.9, -1.6), (-2.4, -2.9, 1.6),
                              (-2.4, 2.9, 1.6), (-2.8, -2.4, 0), (-2.8, 2.4, 0)]], P2)
ml.box((4.6, 0.5, 3.6), MLP + V((0, 2.9, 0)), Pd)
for i in range(4):
    for j in range(3):
        p = MLP + V((-1.5 + i * 1.0, 3.12, -1.0 + j * 1.0))
        mld.cyl(0.4, 0.2, p, M["steel"], rot=(rad(90), 0, 0), seg=16)
        mld.cyl(0.3, 0.22, p + V((0, 0.02, 0)), M["black"], rot=(rad(90), 0, 0), seg=16)
        mld.cyl(0.18, 0.2, p + V((0, -0.05, 0)), M["red"], rot=(rad(90), 0, 0), seg=8, r2=0.02)
ml.box((4.5, 0.25, 2.2), MLP + V((0, 3.35, 2.6)), P, rot=(rad(-60), 0, 0))  # Klappe
mld.box((4.4, 0.6, 0.35), MLP + V((0, -2.0, 1.78)), M["hazard"])
mld.greebles(MLP + V((0, 0, 1.72)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 3.8, 3.0, 8,
             [Pd, P2], depth=(0.05, 0.25))
mld.rivets_line(MLP + V((-2.86, -2.4, 1.2)), MLP + V((-2.86, 2.4, 1.2)), (-1, 0, 0), 10)
launcher = ml.finish(MLP, torso)
mld.finish(MLP, launcher)
text("Kennung_Werfer", "07", MLP + V((-2.75, 0.2, -0.3)), (rad(90), 0, rad(-90)), 1.2,
     M["black"], launcher, 0.03)

# --- rechts: Zwillings-Maschinenkanone im Drehturm
ac = B("Kanonenturm_R", bevel=0.06)
acd = B("Kanonenturm_R_Details")
ACP = V((6.3, 0.2, 25.0))
ac.cyl(1.7, 0.8, ACP, Pd, seg=40)
ac.cyl(1.2, 2.6, ACP + V((0, 0, -1.6)), Pd, seg=32)                  # Drehsockel
ac.cyl(1.35, 0.3, ACP + V((0, 0, -0.9)), M["steel"], seg=32)
ac.hull([ACP + V(p) for p in [(-1.7, -2.4, 0.4), (1.7, -2.4, 0.4), (-1.7, 2.0, 0.4),
                              (1.7, 2.0, 0.4), (-1.4, -2.2, 2.6), (1.4, -2.2, 2.6),
                              (-1.2, 2.6, 2.2), (1.2, 2.6, 2.2), (0, 3.0, 1.2)]], P)
for ox in (-0.6, 0.6):
    b0 = ACP + V((ox, 2.5, 1.4))
    ac.cyl(0.42, 3.0, b0 + V((0, 1.5, 0)), Pd, rot=(rad(-90), 0, 0), seg=16)   # Mantel
    for k in range(5):
        acd.cyl(0.1, 0.12, b0 + V((0.38 if ox > 0 else -0.38, 0.5 + k * 0.5, 0)), M["black"],
                rot=(0, rad(90), 0), seg=8)
    ac.cyl(0.24, 8.0, b0 + V((0, 4.0, 0)), G, rot=(rad(-90), 0, 0), seg=16)
    ac.box((0.62, 1.1, 0.62), b0 + V((0, 8.3, 0)), G)                         # Mündungsbremse
    for k in range(3):
        acd.box((0.66, 0.12, 0.3), b0 + V((0, 7.95 + k * 0.33, 0)), M["black"])
acd.tube([ACP + V((0, -2.2, 1.6)), ACP + V((0, -2.9, 1.2)), ACP + V((-0.6, -3.2, 0.1)),
          ACP + V((-1.8, -2.8, -0.6))], 0.28, M["cable"], 10)          # Munitionszuführung
acd.box((0.8, 0.8, 0.6), ACP + V((1.3, 1.0, 2.5)), Pd)
acd.cyl(0.3, 0.1, ACP + V((1.3, 1.42, 2.5)), M["lamp"], rot=(rad(90), 0, 0), seg=16)
acd.greebles(ACP + V((0, -0.3, 2.62)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2.4, 3.4, 6,
             [Pd, P2], depth=(0.05, 0.2))
turret = ac.finish(ACP, torso)
acd.finish(ACP, turret)


# ================================================================ ARMS
def upper_arm(sx):
    side = "L" if sx < 0 else "R"
    S = V((sx * 7.4, 0, 20.8))
    E = V((sx * 8.1, 1.0, 16.4))
    ub = B(f"Oberarm_{side}", bevel=0.08)
    ud = B(f"Oberarm_{side}_Details")
    ub.beam(S, E, 2.0, 2.2, P, hint=(1, 0, 0))
    ub.hull([S + V(p) for p in [(sx * 1.0, -1.6, 1.2), (sx * 1.0, 1.6, 1.2), (sx * 1.6, -1.6, 0.6),
                                (sx * 1.6, 1.6, 0.6), (sx * 1.6, -1.4, -3.2), (sx * 1.6, 1.4, -3.2),
                                (sx * 1.1, -1.4, -3.6), (sx * 1.1, 1.4, -3.6)]], P2)
    ub.cyl(1.4, 2.6, E, Pd, rot=(0, rad(90), 0), seg=32)
    ub.cyl(0.9, 2.9, E, M["steel"], rot=(0, rad(90), 0), seg=24)
    ud.piston(S + V((-sx * 0.8, 1.2, -0.4)), E + V((-sx * 0.6, 1.4, 1.0)), 0.3)
    for k in range(2):
        ud.cable(S + V((-sx * 0.9, -0.8 - k * 0.3, 0)), E + V((-sx * 0.9, -1.0 - k * 0.3, 0.8)),
                 0.09, M["cable"], sag=0.4)
    upper = ub.finish(S, torso)
    ud.finish(S, upper)
    return E, upper


# --- links: sechsläufige Gatling-Kanone
E_L, up_L = upper_arm(-1)
gt = B("Gatling_L", bevel=0.06)
gtd = B("Gatling_L_Details")
ax0 = E_L + V((0, 0.4, -0.2))
gt.cyl(1.7, 5.4, ax0 + V((0, 2.7, 0)), P, rot=(rad(-90), 0, 0), seg=8, smooth=False)
gt.cyl(1.85, 0.5, ax0 + V((0, 4.2, 0)), M["hazard"], rot=(rad(-90), 0, 0), seg=8, smooth=False)
gt.cyl(1.2, 0.8, ax0 + V((0, 5.8, 0)), Pd, rot=(rad(-90), 0, 0), seg=32)
for b in range(6):
    a = b * math.pi / 3
    off = V((math.cos(a) * 0.68, 0, math.sin(a) * 0.68))
    gt.cyl(0.21, 7.0, ax0 + off + V((0, 9.6, 0)), G, rot=(rad(-90), 0, 0), seg=12)
    gtd.cyl(0.11, 0.1, ax0 + off + V((0, 13.12, 0)), M["black"], rot=(rad(-90), 0, 0), seg=8)
for y in (7.4, 10.0, 12.6):
    gt.cyl(1.05, 0.35, ax0 + V((0, y, 0)), Pd, rot=(rad(-90), 0, 0), seg=32)
gt.cyl(0.35, 7.2, ax0 + V((0, 9.6, 0)), M["steel"], rot=(rad(-90), 0, 0), seg=12)
gt.cyl(1.5, 2.2, ax0 + V((0, 2.4, -2.1)), P2, rot=(0, rad(90), 0), seg=32)     # Munitionstrommel
gtd.tube([ax0 + V((0, 3.6, -1.6)), ax0 + V((0, 4.6, -1.4)), ax0 + V((0, 5.2, -0.9))], 0.32,
         M["cable"], 10)
gtd.greebles(ax0 + V((-1.62, 2.4, 0)), V((0, 1, 0)), V((0, 0, 1)), V((-1, 0, 0)), 3.6, 1.0, 6,
             [Pd], depth=(0.05, 0.2))
gat = gt.finish(E_L, up_L)
gtd.finish(E_L, gat)

# --- rechts: Schienenkanone mit Kupferspulen
E_R, up_R = upper_arm(1)
rg = B("Schienenkanone_R", bevel=0.06)
rgd = B("Schienenkanone_R_Details")
ax1 = E_R + V((0, 0.3, -0.3))
rg.box((2.6, 4.6, 2.8), ax1 + V((0, 1.9, 0)), P)                          # Kondensatorblock
for k in range(1, 9, 2):                                                  # Kühlrippen
    rgd.box((2.7, 0.12, 2.9), ax1 + V((0, 0.2 + k * 0.42, 0)), Pd)
rg.box((1.3, 13.5, 1.0), ax1 + V((0, 10.9, 0)), G)
for oz in (-0.75, 0.75):
    rg.box((0.9, 13.0, 0.35), ax1 + V((0, 11.1, oz)), M["steel"])          # Schienen
    rgd.box((0.3, 12.4, 0.06), ax1 + V((0, 11.3, oz * 0.82)), M["rail"])
for k in range(9):
    rg.box((1.9, 0.45, 2.3), ax1 + V((0, 5.0 + k * 1.3, 0)), M["copper"])
    rg.box((2.05, 0.12, 2.45), ax1 + V((0, 5.0 + k * 1.3, 0)), Pd)
rg.box((1.8, 0.8, 2.0), ax1 + V((0, 17.7, 0)), Pd)
rgd.box((0.6, 0.1, 1.0), ax1 + V((0, 18.12, 0)), M["rail"])
rgd.cable(ax1 + V((1.3, 1.0, 0.9)), ax1 + V((0.7, 5.0, 0.9)), 0.12, M["cable"], 0.3)
rgd.cable(ax1 + V((-1.3, 1.0, 0.9)), ax1 + V((-0.7, 5.0, 0.9)), 0.12, M["cable"], 0.3)
rgd.greebles(ax1 + V((1.32, 1.9, 0)), V((0, 1, 0)), V((0, 0, 1)), V((1, 0, 0)), 4.0, 2.4, 7,
             [Pd, P2], depth=(0.05, 0.25))
rgd.box((2.7, 1.2, 0.4), ax1 + V((0, 3.6, 1.55)), M["hazard"])
rail = rg.finish(E_R, up_R)
rgd.finish(E_R, rail)

# ================================================================ LEGS
STEP = {-1: 2.8, 1: -2.4}
FEET = {}
for sx in SIDES:
    side = "L" if sx < 0 else "R"
    H = V((sx * 4.0, 0.0, 13.6))
    F = V((sx * 5.2, STEP[sx], 0.0))
    A = F + V((0, -0.9, 2.7))
    K = V((sx * 4.9, (H.y + A.y) / 2 + 2.5, 8.2))
    FEET[side] = F
    hip = empty(f"Huefte_{side}", H, pelvis)

    th = B(f"Oberschenkel_{side}", bevel=0.1)
    tdd = B(f"Oberschenkel_{side}_Details")
    th.beam(H, K, 3.1, 3.4, P, hint=(1, 0, 0))
    th.hull([H + V(p) for p in [(sx * 1.4, -1.6, 0.8), (sx * 1.4, 1.8, 0.6), (sx * 2.0, -1.4, -0.4),
                                (sx * 2.0, 1.6, -0.6), (sx * 1.5, -1.2, -3.8), (sx * 1.5, 1.4, -3.6),
                                (sx * 2.1, 0.2, -2.0)]], P2)
    th.cyl(1.8, 3.2, K, Pd, rot=(0, rad(90), 0), seg=32)
    th.cyl(1.15, 3.5, K, M["steel"], rot=(0, rad(90), 0), seg=24)
    for ox in (-1.5, 1.5):
        tdd.piston(H + V((ox, -1.3, -0.4)), K + V((ox, -1.6, 1.2)), 0.36)
    tdd.rivets_line(H + V((0, 1.47, -0.6)), K + V((0, 1.47, 0.9)), (0, 1, 0), 9)
    thigh = th.finish(H, hip)
    tdd.finish(H, thigh)

    sh = B(f"Unterschenkel_{side}", bevel=0.1)
    sdd = B(f"Unterschenkel_{side}_Details")
    # Kniepanzer – große, kantige Schildplatte
    sh.hull([K + V(p) for p in [(-1.7, 1.4, 1.8), (1.7, 1.4, 1.8), (-1.9, 2.4, 0.0), (1.9, 2.4, 0.0),
                                (-1.6, 2.2, -2.6), (1.6, 2.2, -2.6), (0, 2.9, -0.6),
                                (-1.6, 1.2, -2.4), (1.6, 1.2, -2.4)]], P)
    sh.between(K, A, 2.05, P, seg=6, r2=1.5, hint=(1, 0, 0), smooth=False)
    sh.hull([K.lerp(A, t) + V(p) for t, p in
             [(0.25, (-1.5, 1.6, 0)), (0.25, (1.5, 1.6, 0)), (0.9, (-1.1, 1.3, 0)),
              (0.9, (1.1, 1.3, 0)), (0.25, (-1.3, 2.2, 0)), (0.25, (1.3, 2.2, 0)),
              (0.85, (-0.9, 1.7, 0)), (0.85, (0.9, 1.7, 0))]], P2)
    sh.between(K.lerp(A, 0.15), K.lerp(A, 0.22), 2.1, M["hazard"], seg=6, r2=2.05,
               hint=(1, 0, 0), smooth=False)
    sdd.piston(K + V((0, -1.6, -0.4)), A + V((0, -1.5, 0.8)), 0.38)
    sdd.greebles(K.lerp(A, 0.5) + V((sx * 1.55, 0, 0)), V((0, 1, 0)), (K - A).normalized(),
                 V((sx, 0, 0)), 1.2, 2.4, 6, [Pd, P2], depth=(0.05, 0.2))
    for k in range(2):
        sdd.cable(K + V((-sx * 1.0, -1.0 - 0.3 * k, -0.5)), A + V((-sx * 0.8, -1.0, 0.8)), 0.09,
                  M["cable"], sag=-0.5)
    sh.sphere(1.3, A, Pd, 32)
    shin = sh.finish(K, thigh)
    sdd.finish(K, shin)

    ft = B(f"Fuss_{side}", bevel=0.1)
    fdd = B(f"Fuss_{side}_Details")
    ft.hull([F + V(p) for p in [(-1.8, -1.6, 0.0), (1.8, -1.6, 0.0), (-1.9, 1.8, 0.0),
                                (1.9, 1.8, 0.0), (-1.3, -1.2, 2.0), (1.3, -1.2, 2.0),
                                (-1.3, 1.2, 2.0), (1.3, 1.2, 2.0)]], Pd)
    toes = [(0.0, 1.0), (-0.75, 0.62), (0.75, 0.62)]   # Richtung (x, y), Mittelzehe vorn
    for tx, ty in toes:
        d = V((tx, ty, 0)).normalized()
        ln = 5.0 if tx == 0 else 3.8
        b0 = F + d * 1.2
        tip = F + d * ln
        side_v = V((-d.y, d.x, 0))
        ft.hull([b0 + side_v * 1.0, b0 - side_v * 1.0, b0 + side_v * 0.9 + V((0, 0, 1.4)),
                 b0 - side_v * 0.9 + V((0, 0, 1.4)), tip + side_v * 0.6, tip - side_v * 0.6,
                 tip + side_v * 0.5 + V((0, 0, 0.7)), tip - side_v * 0.5 + V((0, 0, 0.7)),
                 tip + d * 0.9 + V((0, 0, 0.1))], P)
        ft.hull([tip + d * 0.6 + side_v * 0.35, tip + d * 0.6 - side_v * 0.35,
                 tip + d * 0.6 + V((0, 0, 0.6)), tip + d * 1.8 + V((0, 0, 0.05))], M["steel"])
        fdd.box((1.1, 0.4, 0.3), b0 + d * 1.6 + V((0, 0, 1.25)), M["hazard"],
                rot=(0, 0, math.atan2(-d.x, d.y)))
    ft.hull([F + V(p) for p in [(-0.9, -1.4, 0), (0.9, -1.4, 0), (-0.7, -1.4, 1.6),
                                (0.7, -1.4, 1.6), (0, -4.2, 0.1), (-0.4, -3.6, 0.8),
                                (0.4, -3.6, 0.8)]], P)                         # Fersensporn
    ft.box((3.6, 3.6, 0.3), F + V((0, 0.1, 0.15)), M["rubber"])
    for ox in (-1.2, 1.2):
        fdd.piston(A + V((ox, 0.3, 0.2)), F + V((ox * 0.9, 1.6, 1.4)), 0.25)
    foot = ft.finish(A, shin)
    fdd.finish(A, foot)

# ================================================================ ENVIRONMENT
ev = B("Schlachtfeld")
ev.box((12000, 12000, 1), (0, 0, -0.5), M["ground"])
# Krater
for _ in range(9):
    c = V((random.uniform(-60, 60), random.uniform(-40, 70), 0))
    if abs(c.x) < 14 and c.y < 30:
        continue
    r = random.uniform(2.5, 6)
    ev.cyl(r, 0.04, c + V((0, 0, 0.02)), M["burnt"], seg=40)
    for k in range(int(r * 4)):
        a = 2 * math.pi * k / int(r * 4) + random.uniform(-0.1, 0.1)
        ev.rock(random.uniform(0.3, 0.8), c + V((math.cos(a) * r, math.sin(a) * r, 0.1)),
                M["ground"])
# Ruinen (zerbrochene Betonwände)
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
    for k in range(n):  # Segmente einzeln -> zackige Oberkante
        seg = pts[k * 4:(k + 2) * 4]
        ev.hull(seg, M["concrete"])
    for _ in range(6):
        ev.rock(random.uniform(0.3, 1.0), base + Rz @ V((random.uniform(-w, w) * 0.6,
                random.uniform(0.6, 2.5) * random.choice((-1, 1)), 0.2)), M["concrete"])
    for k in range(3):  # Bewehrungseisen
        p = base + Rz @ V((random.uniform(-w / 2, w / 2), 0, h * 0.5))
        ev.between(p, p + V((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 1.6)), 0.04,
                   M["steel"], seg=6)


for base, w, h, rz in [((-44, 30, 0), 12, 7, 0.4), ((-34, 6, 0), 9, 10, 1.3),
                       ((26, 22, 0), 14, 6, -0.3), ((34, -10, 0), 8, 12, 1.1),
                       ((-18, -22, 0), 10, 8, 0.2), ((12, 46, 0), 7, 4, 0.9)]:
    ruin(V(base), w, h, rz)
# Panzersperren (Tschechenigel)
for k in range(10):
    c = V((-16 + k * 3.6 + random.uniform(-0.5, 0.5), 22 + random.uniform(-1, 1), 0))
    if abs(c.x) < 6:
        continue
    for a in (0, 2.09, 4.19):
        d = V((math.cos(a), math.sin(a) * 0.6, 0.8)).normalized()
        ev.beam(c - d * 1.2 + V((0, 0, 0.8)), c + d * 1.2 + V((0, 0, 0.8)), 0.25, 0.25,
                M["steel"], hint=(0, 0, 1))
# Verstreuter Schutt
for _ in range(220):
    x, y = random.uniform(-70, 70), random.uniform(-50, 80)
    if abs(x) < 9 and -6 < y < 10:
        continue
    ev.rock(random.uniform(0.1, 0.6), (x, y, 0.05), random.choice((M["concrete"], M["ground"])))
# Soldat (Maßstab 1,8 m)
hp = V((-7.0, 15.0, 0))
for ox in (-0.11, 0.11):
    ev.cyl(0.08, 0.85, hp + V((ox, 0, 0.43)), M["uniform"], seg=8)
ev.cyl(0.22, 0.65, hp + V((0, 0, 1.18)), M["uniform"], seg=12, r2=0.19)
ev.sphere(0.11, hp + V((0, 0, 1.62)), M["skin"], 12)
ev.sphere(0.14, hp + V((0, 0, 1.68)), M["uniform"], 12)
ev.between(hp + V((0.2, 0, 1.4)), hp + V((0.3, 0.4, 1.3)), 0.05, M["uniform"], seg=6)
ev.finish((0, 0, 0), coll=ENV)

# ================================================================ LIGHT / WORLD / CAMERA
world = bpy.data.worlds.new("Himmel")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = rad(12)
sky.sun_rotation = rad(140)
sky.air_density = 1.2
sky.dust_density = 2.0
world.node_tree.links.new(sky.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.35

shot = ARGS["shot"]
light("Sonne", "SUN", (0, 0, 50), (rad(70), 0, rad(-130)), 3.2, (1.0, 0.78, 0.55), 2.0)
light("Aufhellung", "AREA", (-40, 40, 30), (rad(60), 0, rad(-135)), 35000, (0.6, 0.7, 0.9), 30)
light("Randlicht", "AREA", (30, -35, 35), (rad(55), 0, rad(40)), 45000, (0.9, 0.85, 0.8), 20)

SHOTS = {
    "hero": ((-30, 44, 2.6), (0, 4, 16.0), 24),
    "front": ((0, 58, 12), (0, 4, 16.0), 30),
    "side": ((-62, 4, 14), (0, 5, 15.5), 34),
    "back": ((32, -36, 12), (0, 0, 16.5), 28),
}
camera(SHOTS, shot)
finalize(root, exposure=-0.7)
