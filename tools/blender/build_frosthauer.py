"""
FROSTHAUER-2 – eisiger, wuchtiger, zweibeiniger Bergbauroboter.

Gebaut wie ein Gorilla: kurze, massive Beine, riesiger Brustkorb, schwere Unterarme.
Links ein Hydraulik-Brechhammer, rechts eine Dreifinger-Greifklaue.
In der Brust glimmt ein Kryo-Kern. Überall Raureif, Eiszapfen, Eiskristalle und Schnee.

Komplett prozedural (keine heruntergeladenen Modelle/Texturen).

Aufruf:
    blender -b -P tools/blender/build_frosthauer.py -- \
        --blend assets/models/frosthauer2/frosthauer2.blend \
        --glb   assets/models/frosthauer2/frosthauer2.glb \
        --render renders/frosthauer2_hero.png --samples 256 --res 1600 900 --shot hero

Koordinaten: X = rechts, Y = vorne, Z = oben, 1 Einheit = 1 m. Höhe ca. 29 m.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robolib import *  # noqa: F401,F403
from mathutils import noise as mnoise

ROBOT.name = "FROSTHAUER2"
random.seed(23)


def ice_mat(name, col=(0.62, 0.82, 0.95), rough=0.06, trans=0.85, glow=0.0):
    m, nt, bs = new_mat(name)
    N, L = nt.nodes, nt.links.new
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["IOR"].default_value = 1.31
    bs.inputs["Transmission Weight"].default_value = trans
    if glow:
        bs.inputs["Emission Color"].default_value = (0.35, 0.8, 1.0, 1)
        bs.inputs["Emission Strength"].default_value = glow
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.5
    n.inputs["Detail"].default_value = 3.0
    b = N.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.15
    L(n.outputs["Fac"], b.inputs["Height"])
    L(b.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (*col, 1)
    return m


def snow_mat(name, col=(0.78, 0.83, 0.9)):
    m, nt, bs = new_mat(name)
    N, L = nt.nodes, nt.links.new
    tc = N.new("ShaderNodeTexCoord")
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 0.35
    n.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Object"], n.inputs["Vector"])
    mx = N.new("ShaderNodeMixRGB")
    mx.inputs["Color1"].default_value = (*col, 1)
    mx.inputs["Color2"].default_value = (0.7, 0.78, 0.88, 1)  # bläuliche Senken
    L(n.outputs["Fac"], mx.inputs["Fac"])
    L(mx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.7
    bs.inputs["Specular IOR Level"].default_value = 0.6
    n2 = N.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 4.0
    n2.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Object"], n2.inputs["Vector"])
    b = N.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.08
    L(n2.outputs["Fac"], b.inputs["Height"])
    L(b.outputs["Normal"], bs.inputs["Normal"])
    m.diffuse_color = (*col, 1)
    return m


M.update({
    "paint": painted("Lack_Eisblau", (0.10, 0.2, 0.27), rust=0.25, frost=0.35, rough=0.4),
    "paint2": painted("Lack_Panzerweiss", (0.42, 0.45, 0.48), rust=0.15, frost=0.3, rough=0.45),
    "dark": painted("Stahl_Dunkel", (0.045, 0.05, 0.055), rust=0.3, rough=0.5,
                    metal_base=0.6, frost=0.3),
    "hazard": painted("Warnstreifen_Orange", (0.9, 0.32, 0.03), rust=0.2, hazard=True,
                      hazard_cols=((0.9, 0.3, 0.02), (0.02, 0.02, 0.02)), frost=0.25),
    "chrome": simple("Hydraulik_Chrom", (0.85, 0.87, 0.9), 1.0, 0.12),
    "steel": simple("Stahl_Blank", (0.55, 0.57, 0.6), 1.0, 0.3),
    "black": simple("Schwarz", (0.01, 0.01, 0.012), 0.0, 0.6),
    "rubber": simple("Gummi", (0.02, 0.02, 0.022), 0.0, 0.85),
    "cable": simple("Kabel", (0.03, 0.03, 0.035), 0.0, 0.45),
    "glow": simple("Kryo_Leuchten", (0.3, 0.85, 1.0), 0.0, 0.2, (0.3, 0.85, 1.0), 22.0),
    "core": simple("Kryo_Kern", (0.3, 0.85, 1.0), 0.0, 0.1, (0.45, 0.9, 1.0), 9.0),
    "lamp": simple("Scheinwerfer_Kalt", (1, 1, 1), 0.0, 0.1, (0.85, 0.93, 1.0), 25.0),
    "beacon": simple("Warnleuchte", (1.0, 0.3, 0.0), 0.0, 0.2, (1.0, 0.3, 0.02), 18.0),
    "ice": ice_mat("Eis"),
    "ice_glow": ice_mat("Eiskristall_Leuchtend", (0.45, 0.8, 1.0), 0.05, 0.7, glow=1.2),
    "snow": snow_mat("Schnee"),
    "rock": painted("Fels_Gefroren", (0.07, 0.07, 0.075), rust=0.0, wear=0.0, rough=0.8,
                    dirt=0.0, frost=1.0),
    "bark": painted("Rinde", (0.07, 0.05, 0.035), rust=0.0, wear=0.0, rough=0.9, dirt=0.0),
    "pine": painted("Nadeln", (0.03, 0.07, 0.05), rust=0.0, wear=0.0, rough=0.8, dirt=0.0,
                    frost=1.2),
    "parka": simple("Parka_Orange", (1.0, 0.25, 0.0), 0.0, 0.6, (1.0, 0.25, 0.0), 0.4),
    "skin": simple("Haut", (0.5, 0.33, 0.25), 0.0, 0.6),
})
P, P2, Pd, ICE = M["paint"], M["paint2"], M["dark"], M["ice"]
SIDES = (-1, 1)


# ---------------------------------------------------------------- Eis-Helfer
def icicles(b, p1, p2, count, lmin=0.4, lmax=2.2, rmax=0.22):
    """Eiszapfen entlang einer Kante (zeigen nach unten)."""
    p1, p2 = V(p1), V(p2)
    for _ in range(count):
        t = random.random()
        p = p1.lerp(p2, t) + V((random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05), 0))
        ln = random.uniform(lmin, lmax) * (0.4 + 0.6 * math.sin(math.pi * t) ** 0.5)
        r = random.uniform(0.35, 1.0) * rmax
        tilt = V((random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), -1)).normalized()
        b.cyl(r, ln, None, ICE, seg=7, r2=0.006, m=frame(tilt, (1, 0, 0), p + tilt * ln / 2))


def crystals(b, center, normal, count, size=1.0, mat=None):
    """Büschel aus sechseckigen Eiskristallen mit Spitze."""
    center, normal = V(center), V(normal).normalized()
    for _ in range(count):
        d = (normal + V((random.uniform(-0.7, 0.7), random.uniform(-0.7, 0.7),
                         random.uniform(-0.7, 0.7)))).normalized()
        if d.dot(normal) < 0.2:
            d = normal
        r = random.uniform(0.18, 0.5) * size
        ln = random.uniform(1.0, 3.2) * size
        base = center + V((random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 0)) * size
        b.cyl(r, ln, None, mat or M["ice_glow"], seg=6, smooth=False,
              m=frame(d, (0, 0, 1), base + d * ln / 2))
        b.cyl(r, r * 2.2, None, mat or M["ice_glow"], seg=6, r2=0.01, smooth=False,
              m=frame(d, (0, 0, 1), base + d * (ln + r * 1.1)))


def snow(b, center, size, flat=0.35, mat=None):
    """Weicher Schneehaufen (abgeflachte, verbeulte Kugel)."""
    sx, sy = size if isinstance(size, tuple) else (size, size)
    m = b.M @ Matrix.Translation(V(center)) @ Matrix.Diagonal((sx, sy, flat * min(sx, sy), 1))
    res = bmesh.ops.create_icosphere(b.bm, subdivisions=3, radius=1.0, matrix=m)
    c = b.M @ V(center)
    seed = V((random.random() * 50, random.random() * 50, 0))
    for v in res["verts"]:
        if v.co.z < c.z:  # Unterseite plattdrücken
            v.co.z = c.z - (c.z - v.co.z) * 0.15
        v.co += (v.co - c).normalized() * 0.12 * mnoise.noise(v.co * 0.8 + seed) * min(sx, sy)
    b._assign(res["verts"], mat or M["snow"], True)


def snow_strip(b, p1, p2, width, thick=0.35, n=None):
    """Schneeschicht entlang einer Oberkante aus mehreren Hügeln."""
    p1, p2 = V(p1), V(p2)
    n = n or max(2, int((p2 - p1).length / 1.6))
    for k in range(n):
        p = p1.lerp(p2, (k + random.random() * 0.6) / n)
        snow(b, p, (width * random.uniform(0.45, 0.6), width * random.uniform(0.45, 0.6)),
             flat=thick / max(width * 0.5, 0.01))


# ================================================================ PELVIS / TORSO
root = empty("FROSTHAUER2", (0, 0, 0))
PELV = V((0, 0, 12.5))
pb = B("Becken", bevel=0.15)
pd = B("Becken_Details")
pb.box((8.4, 5.4, 3.2), (0, 0, 12.8), Pd)
pb.box((5.0, 1.2, 3.6), (0, 3.0, 12.2), P2, rot=(rad(-12), 0, 0))       # Schurz vorn
pb.box((5.6, 1.0, 3.0), (0, -3.0, 12.4), P, rot=(rad(10), 0, 0))
pd.box((4.6, 0.3, 0.5), (0, 3.65, 11.0), M["hazard"], rot=(rad(-12), 0, 0))
icicles(pd, (-2.3, 3.6, 10.4), (2.3, 3.6, 10.4), 9, 0.3, 1.4, 0.14)
pd.greebles((0, 0, 11.18), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, -1)), 7.5, 4.5, 14, [Pd, P])
pelvis = pb.finish(PELV, root)
pd.finish(PELV, pelvis)

WAIST = V((0, 0, 15.0))
tb = B("Torso", bevel=0.22)
td = B("Torso_Details")
tb.cyl(2.7, 3.4, (0, 0, 15.2), Pd, seg=32)
tb.cyl(2.95, 0.5, (0, 0, 15.6), M["hazard"], seg=32)
for a in range(6):
    ang = a * math.pi / 3 + 0.3
    td.piston((math.cos(ang) * 3.2, math.sin(ang) * 2.4, 13.6),
              (math.cos(ang) * 3.6, math.sin(ang) * 2.8, 17.2), 0.3)
# Brustkorb
tb.box((10.5, 8.0, 3.0), (0, 0.2, 17.2), P, rot=(rad(4), 0, 0))
tb.box((13.0, 9.5, 7.5), (0, 0.5, 21.0), P)
tb.box((14.2, 4.2, 3.2), (0, 3.6, 23.6), P2, rot=(rad(-6), 0, 0))        # Brustpanzer oben
for sx in SIDES:
    tb.box((1.2, 8.5, 6.5), (sx * 6.7, 0.3, 20.6), P2, rot=(0, sx * rad(-5), 0))
    for k in range(9):  # Seitenlamellen
        td.box((0.25, 6.5, 0.22), (sx * 7.38, 0.3, 18.2 + k * 0.6), Pd, rot=(rad(-18), 0, 0))
    td.rivets_line((sx * 7.3, -3.6, 24.0), (sx * 7.3, 4.2, 24.0), (sx, 0, 0), 14)
# Kryo-Kern in der Brust
tb.box((6.4, 0.8, 5.0), (0, 5.15, 19.6), Pd)
td.box((5.6, 0.4, 4.3), (0, 5.45, 19.6), M["black"])
td.cyl(1.7, 0.5, (0, 5.5, 19.6), M["core"], rot=(rad(90), 0, 0), seg=48)
td.cyl(2.0, 0.35, (0, 5.62, 19.6), M["steel"], rot=(rad(90), 0, 0), seg=48, r2=1.8)
for k in range(7):
    td.box((5.4, 0.18, 0.16), (0, 5.85, 17.8 + k * 0.6), M["steel"])
for x in (-2.9, 2.9):
    td.box((0.35, 0.5, 4.8), (x, 5.75, 19.6), M["hazard"])
td.rivets_line((-3.1, 5.58, 22.25), (3.1, 5.58, 22.25), (0, 1, 0), 15)
td.rivets_line((-3.1, 5.58, 16.95), (3.1, 5.58, 16.95), (0, 1, 0), 15)
# Front-Scheinwerfer an den Brustecken
for sx in SIDES:
    td.box((1.4, 1.0, 1.0), (sx * 5.4, 5.6, 21.6), Pd)
    td.cyl(0.38, 0.12, (sx * 5.4, 6.12, 21.6), M["lamp"], rot=(rad(90), 0, 0), seg=24)
    td.box((1.4, 1.0, 1.0), (sx * 5.4, 5.6, 18.0), Pd)
    td.cyl(0.38, 0.12, (sx * 5.4, 6.12, 18.0), M["lamp"], rot=(rad(90), 0, 0), seg=24)
# Hals-Kragen (Kopf sitzt tief zwischen den Schultern)
for sx in SIDES:
    tb.box((3.0, 6.0, 4.6), (sx * 4.3, 0.6, 26.0), P, rot=(0, sx * rad(14), 0))
    td.box((3.1, 0.4, 0.5), (sx * 4.3, 3.65, 24.5), M["hazard"], rot=(0, sx * rad(14), 0))
# Rücken: zwei Kryo-Tanks + Kühler
for sx in SIDES:
    tb.cyl(1.75, 8.4, (sx * 3.2, -5.7, 21.2), P2, seg=40)
    tb.cyl(1.2, 0.8, (sx * 3.2, -5.7, 25.8), Pd, seg=32, r2=0.8)
    for z in (17.8, 20.0, 22.4, 24.6):
        td.cyl(1.85, 0.3, (sx * 3.2, -5.7, z), Pd, seg=40)
    td.tube([(sx * 3.2, -5.7, 26.2), (sx * 3.2, -5.6, 27.0), (sx * 2.0, -4.6, 27.4),
             (sx * 1.0, -3.0, 27.0)], 0.22, M["steel"], 10)
    icicles(td, (sx * 1.6, -7.4, 16.9), (sx * 4.8, -7.4, 16.9), 6, 0.4, 1.8, 0.18)
    td.cyl(0.25, 0.4, (sx * 6.0, -4.3, 25.3), M["beacon"], seg=16, r2=0.15)
tb.box((2.6, 2.4, 7.5), (0, -5.5, 20.8), Pd)
td.box((2.4, 0.08, 6.8), (0, -6.75, 20.8), M["steel"])
for k in range(12):
    td.box((0.08, 0.5, 6.8), (-1.1 + k * 0.2, -6.85, 20.8), M["steel"])
# Rücken-Kristalle (Eis wächst aus dem Kühler)
crystals(td, (0, -6.4, 24.9), (0, -0.4, 1), 9, 1.0)
# Schnee obendrauf + Eiszapfen an den Überhängen
snow_strip(td, (-5.8, 0.5, 24.85), (5.8, 0.5, 24.85), 3.2, 0.5)
snow_strip(td, (-6.4, 3.6, 25.3), (6.4, 3.6, 25.3), 2.4, 0.4)
for sx in SIDES:
    snow(td, (sx * 3.2, -5.7, 26.15), (1.0, 1.0), 0.5)
    snow(td, (sx * 4.6, 0.6, 28.4), (1.2, 2.3), 0.35)
icicles(td, (-6.9, 5.7, 22.0), (6.9, 5.4, 22.0), 26, 0.4, 2.4, 0.22)
icicles(td, (-6.4, 4.6, 16.9), (6.4, 4.6, 16.9), 14, 0.3, 1.5, 0.16)
for sx in SIDES:
    icicles(td, (sx * 7.3, -3.8, 17.4), (sx * 7.3, 4.6, 17.4), 10, 0.3, 1.6, 0.16)
# Schriftzug wird unten ergänzt
torso = tb.finish(WAIST, pelvis)
td.finish(WAIST, torso)
text("Schriftzug_Brust", "FROSTHAUER", (0, 5.82, 24.0), (rad(90) - rad(6), 0, rad(180)), 1.05,
     M["black"], torso)

# ================================================================ HEAD
HEAD_UP = Matrix.Translation((0, 0.9, 1.6))   # Kopf aus dem Kragen heben
NECK = V((0, 3.1, 26.2))
hb = B("Kopf", bevel=0.12)
hdd = B("Kopf_Details")
hb.push(HEAD_UP)
hdd.push(HEAD_UP)
hb.cyl(1.6, 2.2, (0, 2.6, 24.4), Pd, seg=32)                            # Hals
for k in range(4):
    hdd.cable(((-1.5 + k) * 0.9, 1.0, 23.4), ((-1.5 + k) * 0.6, 2.8, 24.6), 0.12, M["cable"], 0.2)
hb.box((4.6, 4.4, 3.4), (0, 3.7, 25.9), P)
hb.box((5.3, 1.8, 1.1), (0, 5.4, 27.4), P2, rot=(rad(14), 0, 0))         # Stirn
hb.box((3.9, 1.5, 1.5), (0, 5.4, 24.6), Pd)                              # Kiefer
for k in range(6):
    hdd.box((0.16, 0.3, 1.1), (-1.25 + k * 0.5, 6.2, 24.6), M["black"])
hb.box((4.2, 0.4, 0.85), (0, 5.95, 26.2), M["black"])                   # Visier-Schlitz
hdd.box((3.6, 0.42, 0.34), (0, 6.02, 26.2), M["glow"])
for sx in SIDES:
    hdd.cyl(0.3, 0.12, (sx * 1.85, 6.1, 26.9), M["lamp"], rot=(rad(90), 0, 0), seg=16)
    hdd.between((sx * 2.0, 2.4, 27.5), (sx * 2.4, 1.2, 30.4), 0.07, M["steel"], seg=8)
    hdd.sphere(0.14, (sx * 2.4, 1.2, 30.45), M["beacon"], 12)
    hdd.cyl(0.9, 0.5, (sx * 2.5, 3.6, 25.9), Pd, rot=(0, rad(90), 0), seg=32)
icicles(hdd, (-2.6, 6.1, 26.85), (2.6, 6.1, 26.85), 10, 0.2, 0.9, 0.09)
icicles(hdd, (-1.9, 6.1, 23.85), (1.9, 6.1, 23.85), 6, 0.3, 1.1, 0.1)
snow(hdd, (0, 3.6, 27.65), (2.0, 2.0), 0.35)
hb.pop()
hdd.pop()
head = hb.finish(NECK, torso)
hdd.finish(NECK, head)


# ================================================================ ARMS
def arm(sx):
    side = "L" if sx < 0 else "R"
    S = V((sx * 8.4, 0.6, 22.4))
    E = V((sx * 10.4, 2.6, 14.6))
    W = V((sx * 9.9, 8.4, 8.6))
    ub = B(f"Oberarm_{side}", bevel=0.14)
    ud = B(f"Oberarm_{side}_Details")
    ub.sphere(2.7, S, Pd, 32)
    # Schulterpanzer (zweilagig)
    ub.box((6.8, 7.8, 3.8), S + V((sx * 0.9, 0, 2.9)), P2, rot=(0, sx * rad(-14), 0))
    ub.box((6.0, 7.2, 1.4), S + V((sx * 1.9, 0, 0.7)), P, rot=(0, sx * rad(-24), 0))
    ub.box((0.5, 7.6, 0.6), S + V((sx * 4.25, 0, 1.6)), M["hazard"], rot=(0, sx * rad(-14), 0))
    ud.rivets_line(S + V((sx * 4.4, -3.4, 2.6)), S + V((sx * 4.4, 3.4, 2.6)), (sx, 0, 0), 12)
    if sx < 0:
        crystals(ud, S + V((sx * 0.6, -0.5, 4.6)), (sx * 0.3, 0, 1), 11, 1.2)
        snow(ud, S + V((sx * 0.4, 1.8, 4.7)), (1.5, 1.4), 0.4)
    else:
        snow_strip(ud, S + V((sx * 0.5, -3.2, 4.75)), S + V((sx * 0.5, 3.2, 4.75)), 4.0, 0.55)
    icicles(ud, S + V((sx * 4.0, -3.6, -0.15)), S + V((sx * 4.0, 3.6, -0.15)), 14, 0.4, 2.6, 0.2)
    icicles(ud, S + V((sx * 0.5, 3.95, 1.1)), S + V((sx * 3.6, 3.95, 0.4)), 7, 0.3, 1.8, 0.16)
    # Oberarm
    ub.beam(S, E, 3.0, 3.2, P, hint=(1, 0, 0))
    ub.beam(S + V((0, 1.7, -1.5)), E + V((0, 1.6, 0.8)), 2.6, 0.5, P2, hint=(1, 0, 0))
    ub.cyl(2.2, 3.8, E, Pd, rot=(0, rad(90), 0), seg=32)
    ub.cyl(1.4, 4.1, E, M["steel"], rot=(0, rad(90), 0), seg=24)
    ud.piston(S + V((sx * 1.4, -1.5, -1.6)), E + V((sx * 1.6, -1.9, 1.0)), 0.45)
    ud.piston(S + V((-sx * 1.2, -1.2, -2.2)), E + V((-sx * 1.6, -1.8, 1.2)), 0.4)
    for k in range(3):
        ud.cable(S + V((-sx * 1.5, 1.0 + k * 0.3, -1.0)), E + V((-sx * 1.6, 0.6 + k * 0.3, 1.4)),
                 0.1, M["cable"], sag=0.4 + 0.2 * k)
    upper = ub.finish(S, torso)
    ud.finish(S, upper)

    fb = B(f"Unterarm_{side}", bevel=0.12)
    fd = B(f"Unterarm_{side}_Details")
    fb.between(E, W, 2.7, P, seg=8, r2=2.1, hint=(1, 0, 0), smooth=False)
    fb.between(E.lerp(W, 0.12), E.lerp(W, 0.2), 2.85, M["hazard"], seg=8, r2=2.8,
               hint=(1, 0, 0), smooth=False)
    fb.beam(E + V((0, 0.6, 2.4)), W + V((0, -0.6, 1.9)), 2.6, 0.55, P2, hint=(1, 0, 0))
    for t in (0.35, 0.5, 0.65):
        fd.between(E.lerp(W, t), E.lerp(W, t + 0.03), 2.75 - t * 0.6, Pd, seg=8,
                   r2=2.7 - t * 0.6, hint=(1, 0, 0), smooth=False)
    fd.piston(E + V((sx * 2.2, 0.3, 0.6)), W + V((sx * 1.8, -1.2, 0.8)), 0.38)
    fd.greebles(E.lerp(W, 0.5) + V((-sx * 2.35, 0, 0)), V((0, 1, -0.7)).normalized(),
                V((0, 0.7, 1)).normalized(), V((-sx, 0, 0)), 4.0, 1.6, 8, [Pd, P2],
                depth=(0.05, 0.3))
    snow_strip(fd, E + V((0, 0.6, 2.75)), W + V((0, -0.6, 2.25)), 2.2, 0.45)
    icicles(fd, E + V((0, 0, -2.4)), W + V((0, -0.5, -1.9)), 12, 0.4, 2.0, 0.18)
    fore = fb.finish(E, upper)
    fd.finish(E, fore)
    return W, (W - E).normalized(), fore


W_L, D_L, fore_L = arm(-1)
W_R, D_R, fore_R = arm(1)

# --- links: Hydraulik-Brechhammer
hm = B("Brechhammer_L", bevel=0.08)
hm.push(frame(D_L, (0, 0, 1), W_L))
hm.cyl(2.0, 1.0, (0, 0, 0.3), Pd, seg=32)
hm.cyl(1.7, 4.4, (0, 0, 3.0), P2, seg=32)
for z in (1.4, 2.6, 3.8, 4.9):
    hm.cyl(1.85, 0.3, (0, 0, z), Pd, seg=32)
hm.cyl(1.3, 0.8, (0, 0, 5.6), M["hazard"], seg=32, r2=1.0)
hm.cyl(0.85, 0.6, (0, 0, 6.2), Pd, seg=24)
hm.cyl(0.62, 3.0, (0, 0, 7.9), M["steel"], seg=8, r2=0.55)
hm.cyl(0.55, 1.2, (0, 0, 10.0), M["steel"], seg=8, r2=0.04)
for a in range(6):
    ang = a * math.pi / 3
    hm.cyl(0.22, 4.6, (math.cos(ang) * 1.82, math.sin(ang) * 1.82, 3.0), M["steel"], seg=8)
hm.pop()
hmd = B("Brechhammer_L_Details")
icicles(hmd, W_L + D_L * 1.2 + V((0, 0, -1.6)), W_L + D_L * 4.6 + V((0, 0, -1.6)), 7, 0.3, 1.2, 0.14)
hammer = hm.finish(W_L, fore_L)
hmd.finish(W_L, hammer)

# --- rechts: Dreifinger-Greifklaue
cl = B("Greifklaue_R", bevel=0.08)
F_ = frame(D_R, (0, 0, 1), W_R)
cl.push(F_)
cl.cyl(1.9, 1.2, (0, 0, 0.4), Pd, seg=32)
cl.box((3.6, 3.4, 2.6), (0, 0, 2.2), P2)
cl.box((3.8, 0.5, 2.4), (0, 1.75, 2.2), M["hazard"])
fingers = [(-1.15, 1.0), (1.15, 1.0), (0.0, -1.3)]
for fx, fy in fingers:
    base = V((fx, fy, 3.4))
    out = V((fx, fy * 1.0, 0)).normalized() if fy > 0 else V((0, -1, 0))
    k1 = base + V((0, 0, 1.9)) + out * 0.7
    k2 = k1 + V((0, 0, 1.4)) - out * 0.9
    tip = k2 + V((0, 0, 0.4)) - out * 1.1
    cl.sphere(0.55, base, Pd, 16)
    cl.beam(base, k1, 0.9, 0.9, P, hint=(1, 0, 0))
    cl.sphere(0.5, k1, Pd, 16)
    cl.beam(k1, k2, 0.8, 0.8, P, hint=(1, 0, 0))
    cl.sphere(0.42, k2, Pd, 16)
    cl.between(k2, tip, 0.42, M["steel"], seg=6, r2=0.03, smooth=False)
cl.pop()
claw = cl.finish(W_R, fore_R)

# ================================================================ LEGS
STEP = {-1: 4.2, 1: -3.6}   # linker Fuß vorn, rechter hinten
FEET = {}
for sx in SIDES:
    side = "L" if sx < 0 else "R"
    H = V((sx * 4.3, 0.0, 12.0))
    F = V((sx * 5.6, STEP[sx], 0.0))
    A = F + V((0, -0.8, 3.0))
    K = V((sx * 5.6, (H.y + A.y) / 2 + 2.6, 7.0))
    FEET[side] = F
    hip = empty(f"Huefte_{side}", H, pelvis)

    th = B(f"Oberschenkel_{side}", bevel=0.14)
    tdd = B(f"Oberschenkel_{side}_Details")
    th.cyl(2.2, 2.8, H, Pd, rot=(0, rad(90), 0), seg=32)
    th.box((3.8, 5.0, 3.4), H + V((sx * 1.2, 0.2, 0.4)), P2, rot=(0, sx * rad(-12), 0))  # Hüftpanzer
    th.box((0.5, 5.0, 0.55), H + V((sx * 3.05, 0.2, -1.1)), M["hazard"], rot=(0, sx * rad(-12), 0))
    icicles(tdd, H + V((sx * 3.0, -2.2, -1.45)), H + V((sx * 3.0, 2.6, -1.45)), 9, 0.3, 1.6, 0.15)
    th.beam(H, K, 3.2, 3.4, P, hint=(1, 0, 0))
    th.beam(H + V((0, 1.9, -1.0)), K + V((0, 1.9, 0.6)), 3.3, 0.5, P2, hint=(1, 0, 0))
    th.cyl(2.1, 3.9, K, Pd, rot=(0, rad(90), 0), seg=32)
    th.cyl(1.3, 4.2, K, M["steel"], rot=(0, rad(90), 0), seg=24)
    th.box((3.6, 1.4, 3.0), K + V((0, 1.8, 0.2)), P2, rot=(rad(-10), 0, 0))           # Kniescheibe
    tdd.rivets_line(K + V((-1.5, 2.55, 1.2)), K + V((1.5, 2.55, 1.2)), (0, 1, 0), 7)
    icicles(tdd, K + V((-1.6, 2.4, -1.35)), K + V((1.6, 2.4, -1.35)), 8, 0.3, 1.5, 0.15)
    for ox in (-1.9, 1.9):
        tdd.piston(H + V((ox, -1.2, -0.6)), K + V((ox, -1.5, 1.4)), 0.42)
    snow(tdd, K + V((0, 1.7, 1.85)), (1.5, 0.8), 0.4)
    thigh = th.finish(H, hip)
    tdd.finish(H, thigh)

    sh = B(f"Unterschenkel_{side}", bevel=0.12)
    sdd = B(f"Unterschenkel_{side}_Details")
    sh.between(K, A, 2.1, P, seg=6, r2=1.65, hint=(1, 0, 0), smooth=False)
    sh.beam(K + V((0, 2.0, -0.9)), A + V((0, 1.7, 1.3)), 3.2, 0.55, P2, hint=(1, 0, 0))
    sh.between(K.lerp(A, 0.62), K.lerp(A, 0.72), 2.0, M["hazard"], seg=6, r2=1.95,
               hint=(1, 0, 0), smooth=False)
    sdd.piston(K + V((0, -1.9, -0.6)), A + V((0, -1.7, 0.9)), 0.45)
    sdd.greebles(K.lerp(A, 0.45) + V((sx * 1.95, 0, 0)), V((0, 1, 0)), (A - K).normalized() * -1,
                 V((sx, 0, 0)), 1.4, 2.6, 6, [Pd, P2], depth=(0.05, 0.25))
    sh.sphere(1.6, A, Pd, 32)
    shin = sh.finish(K, thigh)
    sdd.finish(K, shin)

    ft = B(f"Fuss_{side}", bevel=0.14)
    fdd = B(f"Fuss_{side}_Details")
    ft.box((5.4, 7.2, 1.9), F + V((0, 0.6, 1.05)), Pd)
    ft.box((5.7, 7.6, 0.4), F + V((0, 0.6, 0.2)), M["rubber"])
    ft.box((4.2, 4.6, 1.6), F + V((0, -0.2, 2.6)), P, rot=(rad(-8), 0, 0))
    ft.box((4.4, 0.4, 0.6), F + V((0, 2.15, 2.4)), M["hazard"], rot=(rad(-8), 0, 0))
    for k, tx in enumerate((-1.75, 0.0, 1.75)):
        ft.box((1.55, 2.6, 1.4), F + V((tx, 4.9, 0.75)), P2, rot=(rad(6), 0, 0))
        ft.cyl(0.55, 1.3, None, M["steel"], seg=6, r2=0.05, smooth=False,
               m=frame(V((0, 1, -0.35)), (0, 0, 1), F + V((tx, 6.6, 0.5))))
    ft.box((2.0, 2.2, 1.3), F + V((0, -3.6, 0.7)), P2)
    ft.cyl(0.5, 1.2, None, M["steel"], seg=6, r2=0.05, smooth=False,
           m=frame(V((0, -1, -0.35)), (0, 0, 1), F + V((0, -5.0, 0.45))))
    for k in range(10):
        fdd.cyl(0.1, 0.15, F + V((-2.5 + k * 0.555, 4.25, 2.02)), M["steel"], seg=8)
    snow(fdd, F + V((0.8, 2.6, 2.0)), (1.6, 1.1), 0.45)
    snow(fdd, F + V((-1.2, -2.0, 2.0)), (1.2, 1.0), 0.45)
    foot = ft.finish(A, shin)
    fdd.finish(A, foot)

# ================================================================ ENVIRONMENT
# Verschneites Gelände mit Schneewehen
gr = bpy.data.meshes.new("Gelaende")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=450)
for v in bm.verts:
    x, y = v.co.x, v.co.y
    h = 1.6 * mnoise.fractal(V((x * 0.02, y * 0.02, 0.3)), 0.6, 2.0, 4)
    h += 0.35 * mnoise.noise(V((x * 0.15, y * 0.15, 1.7)))
    dist = math.hypot(x, y * 0.7)
    h *= min(1.0, max(0.0, (dist - 12) / 18))      # flach um den Roboter
    if y > 15 and abs(x) < 25:                     # Blickachse zur Kamera flach halten
        h *= 0.3
    v.co.z = h - 0.15
for f in bm.faces:
    f.smooth = True
bm.to_mesh(gr)
bm.free()
gr.materials.append(M["snow"])
gob = bpy.data.objects.new("Gelaende", gr)
ENV.objects.link(gob)
far = B("Gelaende_Fern")                        # verdeckt den dunklen Himmel unter dem Horizont
far.box((12000, 12000, 1), (0, 0, -0.85), M["snow"])
far.finish((0, 0, 0), coll=ENV)

ev = B("Umgebung_Details")
# Fußspuren hinter dem Roboter (eingedrückt = dunkle, glatte Flächen)
trail = simple("Spur_Eis", (0.35, 0.45, 0.55), 0.0, 0.15)
for side, F in FEET.items():
    for k in range(1, 5):
        p = V((F.x, F.y - k * 7.8, 0.0))
        ev.box((5.2, 7.0, 0.04), p + V((0, 0.6, 0.0)), trail)
        for tx in (-1.75, 0.0, 1.75):
            ev.box((1.4, 2.2, 0.04), p + V((tx, 4.8, 0.0)), trail)
        snow(ev, p + V((3.3, 0.6, 0.0)), (0.8, 3.0), 0.25)
        snow(ev, p + V((-3.3, 0.6, 0.0)), (0.8, 3.0), 0.25)
# Gefrorene Felsen + Eisblöcke
for _ in range(70):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(14, 70)
    x, y = math.cos(a) * r, math.sin(a) * r
    if y > 10 and abs(x) < 14:
        continue
    s = random.uniform(0.4, 2.2)
    ev.rock(s, (x, y, s * 0.2), M["rock"])
    if random.random() < 0.5:
        snow(ev, (x, y, s * 0.75), (s * 0.7, s * 0.6), 0.35)
for _ in range(8):
    c = V((random.choice((-1, 1)) * random.uniform(16, 40), random.uniform(-30, 5), 0))
    crystals(ev, c, (0, 0, 1), 7, random.uniform(1.0, 2.2), M["ice"])
# Schneebedeckte Tannen
for _ in range(26):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(30, 75)
    x, y = math.cos(a) * r, math.sin(a) * r
    if (y > 0 and abs(x) < 22) or (x < 0 and abs(y) < 16):
        continue
    h = random.uniform(7, 14)
    ev.between((x, y, 0), (x, y, h * 0.3), 0.3, M["bark"], seg=8)
    for k in range(5):
        z0 = h * (0.2 + k * 0.15)
        rr = h * 0.28 * (1 - k * 0.17)
        ev.cyl(rr, h * 0.25, (x, y, z0 + h * 0.12), M["pine"], seg=10, r2=0.05)
        ev.cyl(rr * 0.75, h * 0.09, (x, y, z0 + h * 0.19), M["snow"], seg=10, r2=rr * 0.3)
# Bergarbeiter im Parka (Maßstab 1,8 m)
hp = V((-4.0, 15.0, 0))
for ox in (-0.12, 0.12):
    ev.cyl(0.09, 0.85, hp + V((ox, 0, 0.43)), M["dark"], seg=8)
ev.cyl(0.26, 0.7, hp + V((0, 0, 1.2)), M["parka"], seg=12, r2=0.2)
ev.sphere(0.17, hp + V((0, 0, 1.68)), M["parka"], 12)
ev.sphere(0.1, hp + V((0, 0.08, 1.66)), M["skin"], 10)
ev.between(hp + V((0.24, 0, 1.45)), hp + V((0.35, -0.15, 1.95)), 0.06, M["parka"], seg=6)
# Schneeflocken in der Luft
flake = simple("Schneeflocke", (1, 1, 1), 0.0, 0.5, (0.9, 0.95, 1.0), 0.6)
for _ in range(500):
    p = V((random.uniform(-30, 25), random.uniform(-10, 26), random.uniform(0.5, 32)))
    ev.sphere(random.uniform(0.025, 0.055), p, flake, 6)
ev.finish((0, 0, 0), coll=ENV)

# ================================================================ LIGHT / WORLD / CAMERA
world = bpy.data.worlds.new("Himmel")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = rad(2.5)
sky.sun_rotation = rad(150)
sky.air_density = 2.0
sky.dust_density = 3.0
world.node_tree.links.new(sky.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.55

shot = ARGS["shot"]
light("Sonne_Tief", "SUN", (0, 0, 50), (rad(86), 0, rad(150 + 180)), 2.2, (1.0, 0.62, 0.38), 1.0)
light("Kalte_Aufhellung", "AREA", (-35, 40, 25), (rad(60), 0, rad(-140)), 45000,
      (0.55, 0.72, 1.0), 30)
light("Randlicht", "AREA", (30, -30, 35), (rad(55), 0, rad(45)), 50000, (0.8, 0.9, 1.0), 20)
light("Kernlicht", "POINT", (0, 7.5, 19.6), (0, 0, 0), 9000, (0.35, 0.85, 1.0), 1.5)
light("Visierlicht", "SPOT", (0, 6.6, 26.2), (rad(70), 0, 0), 15000, (0.35, 0.85, 1.0), 0.4, 60)

SHOTS = {
    "hero": ((-22, 40, 2.2), (0, 4, 14.5), 22),
    "front": ((0, 60, 12), (0, 2, 16.5), 30),
    "side": ((-66, 2, 13), (0, 2, 15.5), 34),
    "top": ((-38, 34, 45), (0, 0, 14), 30),
}
camera(SHOTS, shot)
finalize(root, exposure=-0.9)
