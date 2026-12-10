"""
KUMPEL-7 – gigantischer, schlafwandelnder Bergbauroboter.

Komplett prozedural erzeugt (keine heruntergeladenen Modelle/Texturen).

Aufruf:
    blender -b -P tools/blender/build_kumpel.py -- \
        --blend assets/models/kumpel7/kumpel7.blend \
        --glb   assets/models/kumpel7/kumpel7.glb \
        --render renders/kumpel7_hero.png --samples 96 --res 1600 900 --shot hero

Koordinaten: X = rechts, Y = vorne (Laufrichtung), Z = oben. 1 Einheit = 1 Meter.
Der Roboter ist ca. 33 m hoch und läuft stur geradeaus in +Y.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, Euler

V = Vector
rad = math.radians
random.seed(7)

# ---------------------------------------------------------------- arguments
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ARGS = {"blend": None, "glb": None, "render": None, "samples": 96,
        "res": (1600, 900), "shot": "hero"}
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--res":
        ARGS["res"] = (int(argv[i + 1]), int(argv[i + 2])); i += 3; continue
    key = a.lstrip("-")
    ARGS[key] = int(argv[i + 1]) if key == "samples" else argv[i + 1]
    i += 2

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

ROBOT = bpy.data.collections.new("KUMPEL7")
ENV = bpy.data.collections.new("Umgebung")
scene.collection.children.link(ROBOT)
scene.collection.children.link(ENV)


# ================================================================ materials
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs[0])
    return m, nt, bs


def simple(name, col, metal=0.0, rough=0.5, emit=None, es=0.0):
    m, nt, bs = new_mat(name)
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = es
    m.diffuse_color = (*col, 1)
    return m


def painted(name, col, rust=0.5, wear=1.0, rough=0.45, hazard=False,
            metal_base=0.0, dirt=1.0):
    """Lack mit Kantenabrieb, Rost, Schmutz von unten und Regenschlieren."""
    m, nt, bs = new_mat(name)
    N, L = nt.nodes, nt.links.new
    m.diffuse_color = (*col, 1)
    tc = N.new("ShaderNodeTexCoord")
    geo = N.new("ShaderNodeNewGeometry")

    def noise(scale, detail=8.0, r=0.6, vec=None):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = r
        L(vec if vec is not None else tc.outputs["Object"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def mrange(inp, a, b, lo=0.0, hi=1.0):
        mr = N.new("ShaderNodeMapRange")
        mr.clamp = True
        L(inp, mr.inputs["Value"])
        mr.inputs["From Min"].default_value = a
        mr.inputs["From Max"].default_value = b
        mr.inputs["To Min"].default_value = lo
        mr.inputs["To Max"].default_value = hi
        return mr.outputs["Result"]

    def op(o, a, b=None, clamp=True):
        n = N.new("ShaderNodeMath")
        n.operation = o
        n.use_clamp = clamp
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L(x, n.inputs[k])
        return n.outputs[0]

    def mix(fac, c1, c2):
        n = N.new("ShaderNodeMixRGB")
        for sock, x in ((n.inputs["Fac"], fac), (n.inputs["Color1"], c1),
                        (n.inputs["Color2"], c2)):
            if isinstance(x, tuple):
                sock.default_value = (*x, 1) if len(x) == 3 else x
            elif isinstance(x, (int, float)):
                sock.default_value = x
            else:
                L(x, sock)
        return n.outputs["Color"]

    # --- base colour (optional hazard stripes)
    if hazard:
        vm = N.new("ShaderNodeVectorMath")
        vm.operation = "DOT_PRODUCT"
        L(tc.outputs["Object"], vm.inputs[0])
        vm.inputs[1].default_value = (0.9, 0.0, 0.9)
        fr = op("FRACT", vm.outputs["Value"], clamp=False)
        stripe = op("GREATER_THAN", fr, 0.5)
        base = mix(stripe, (0.92, 0.62, 0.04), (0.025, 0.025, 0.025))
    else:
        base = mix(0.0, col, col)

    # --- vertical rain streaks / grime
    vs = N.new("ShaderNodeVectorMath")
    vs.operation = "MULTIPLY"
    L(tc.outputs["Object"], vs.inputs[0])
    vs.inputs[1].default_value = (4.0, 4.0, 0.18)
    streak = mrange(noise(3.0, 4.0, 0.5, vs.outputs["Vector"]), 0.45, 0.75, 0, 0.45)
    grime = mrange(noise(0.6, 6.0), 0.4, 0.75, 0, 0.35)
    c = mix(op("ADD", streak, grime), base, (0.04, 0.035, 0.03))

    # --- rust patches
    rmask = op("MULTIPLY", mrange(noise(0.18, 10.0, 0.65), 0.56, 0.66), rust)
    rcol = mix(noise(4.0), (0.12, 0.04, 0.015), (0.42, 0.16, 0.05))
    c = mix(rmask, c, rcol)

    # --- mud from the ground up (world Z)
    sep = N.new("ShaderNodeSeparateXYZ")
    L(geo.outputs["Position"], sep.inputs[0])
    dmask = op("MULTIPLY", mrange(sep.outputs["Z"], 7.0, 0.5),
               mrange(noise(0.9, 8.0), 0.3, 0.6))
    dmask = op("MULTIPLY", dmask, dirt)
    c = mix(dmask, c, (0.16, 0.12, 0.085))

    # --- edge wear (Cycles bevel trick)
    bev = N.new("ShaderNodeBevel")
    bev.samples = 6
    bev.inputs["Radius"].default_value = 0.07
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L(bev.outputs["Normal"], dot.inputs[0])
    L(geo.outputs["Normal"], dot.inputs[1])
    edge = mrange(dot.outputs["Value"], 0.985, 0.85)
    edge = op("MULTIPLY", edge, mrange(noise(1.6, 10.0), 0.38, 0.62))
    edge = op("MULTIPLY", edge, wear)
    c = mix(edge, c, (0.5, 0.5, 0.52))

    L(c, bs.inputs["Base Color"])
    L(op("ADD", edge, metal_base), bs.inputs["Metallic"])
    rgh = op("ADD", op("MULTIPLY", rmask, 0.45), op("MULTIPLY", dmask, 0.4))
    rgh = op("ADD", rgh, mrange(noise(2.5), 0.3, 0.7, rough - 0.1, rough + 0.1))
    rgh = op("SUBTRACT", rgh, op("MULTIPLY", edge, 0.15))
    L(rgh, bs.inputs["Roughness"])

    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.02
    L(op("ADD", noise(9.0, 12.0, 0.7), op("MULTIPLY", rmask, 0.6), clamp=False),
      bump.inputs["Height"])
    L(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


M = {
    "paint": painted("Lack_Gelb", (0.80, 0.50, 0.035), rust=0.55),
    "paint2": painted("Lack_Grau", (0.20, 0.21, 0.22), rust=0.4, rough=0.5),
    "dark": painted("Stahl_Dunkel", (0.06, 0.06, 0.065), rust=0.35, rough=0.55,
                    metal_base=0.6),
    "hazard": painted("Warnstreifen", (0.9, 0.6, 0.05), rust=0.3, hazard=True),
    "chrome": simple("Hydraulik_Chrom", (0.85, 0.85, 0.87), 1.0, 0.12),
    "rubber": simple("Gummi", (0.025, 0.025, 0.025), 0.0, 0.85),
    "black": simple("Schwarz", (0.01, 0.01, 0.01), 0.0, 0.7),
    "glass": simple("Glas_Dunkel", (0.02, 0.03, 0.04), 0.0, 0.05,
                    (1.0, 0.65, 0.3), 0.4),
    "eye": simple("Auge_Schlummer", (0.2, 0.08, 0.0), 0.0, 0.2,
                  (1.0, 0.45, 0.08), 6.0),
    "lamp": simple("Scheinwerfer", (1, 1, 1), 0.0, 0.1, (1.0, 0.82, 0.6), 25.0),
    "beacon": simple("Rundumleuchte", (1.0, 0.35, 0.0), 0.0, 0.2,
                     (1.0, 0.35, 0.02), 18.0),
    "red": simple("Signal_Rot", (1.0, 0.02, 0.02), 0.0, 0.2,
                  (1.0, 0.02, 0.01), 20.0),
    "soot": simple("Russ", (0.015, 0.013, 0.012), 0.0, 1.0),
    "cable": simple("Kabel", (0.03, 0.03, 0.032), 0.0, 0.45),
    "steel": simple("Stahl_Blank", (0.55, 0.55, 0.57), 1.0, 0.35),
    "rock": painted("Erz_Gestein", (0.075, 0.065, 0.06), rust=0.9, wear=0.0,
                    rough=0.85, dirt=0.0),
    "copper": simple("Kupfer", (0.75, 0.38, 0.2), 1.0, 0.35),
    # Umgebung
    "mud": simple("Schlamm_Abdruck", (0.02, 0.017, 0.014), 0.0, 0.35),
    "ground": painted("Boden", (0.045, 0.04, 0.036), rust=0.2, wear=0.0,
                      rough=0.9, dirt=0.0),
    "asphalt": painted("Asphalt", (0.035, 0.035, 0.038), rust=0.0, wear=0.0,
                       rough=0.75, dirt=0.0),
    "brick": painted("Ziegel", (0.33, 0.1, 0.06), rust=0.0, wear=0.0, rough=0.85,
                     dirt=0.6),
    "roof": painted("Dach", (0.06, 0.06, 0.07), rust=0.2, wear=0.0, rough=0.7),
    "window": simple("Fenster_Licht", (0.9, 0.6, 0.3), 0.0, 0.1,
                     (1.0, 0.62, 0.28), 5.0),
    "wood": painted("Holz", (0.16, 0.09, 0.05), rust=0.0, wear=0.0, rough=0.8),
    "vest": simple("Warnweste", (1.0, 0.3, 0.0), 0.0, 0.5, (1.0, 0.3, 0.0), 0.5),
    "skin": simple("Haut", (0.5, 0.33, 0.25), 0.0, 0.6),
}


# ================================================================ geometry
def frame(direction, hint=(0, 0, 1), origin=(0, 0, 0)):
    """Matrix whose local Z points along `direction`."""
    z = V(direction).normalized()
    h = V(hint).normalized()
    if abs(z.dot(h)) > 0.98:
        h = V((1, 0, 0)) if abs(z.x) < 0.9 else V((0, 1, 0))
    x = h.cross(z).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = V(origin)
    return m


def rotm(rot):
    return Euler(rot).to_matrix().to_4x4() if rot is not None else Matrix()


PIVOT = {}  # object name -> world pivot (all pivots are un-rotated)


class B:
    """Collects many primitives into one bmesh -> one object."""

    def __init__(self, name, bevel=0.0):
        self.name, self.bevel = name, bevel
        self.bm = bmesh.new()
        self.mats = []
        self.T = [Matrix()]

    @property
    def M(self):
        return self.T[-1]

    def push(self, m):
        self.T.append(self.M @ m)

    def pop(self):
        self.T.pop()

    def _assign(self, verts, mat, smooth):
        if mat not in self.mats:
            self.mats.append(mat)
        idx = self.mats.index(mat)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = idx
            f.smooth = smooth

    def box(self, size, loc, mat, rot=None):
        m = self.M @ Matrix.Translation(V(loc)) @ rotm(rot) @ Matrix.Diagonal((*size, 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._assign(r["verts"], mat, False)

    def cyl(self, r, depth, loc, mat, rot=None, seg=24, r2=None, smooth=True,
            caps=True, m=None):
        mm = self.M @ (m if m is not None else Matrix.Translation(V(loc)) @ rotm(rot))
        res = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False,
                                    segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2,
                                    depth=depth, matrix=mm)
        self._assign(res["verts"], mat, smooth)

    def between(self, p1, p2, r, mat, seg=16, r2=None, hint=(0, 0, 1), smooth=True):
        p1, p2 = V(p1), V(p2)
        d = p2 - p1
        self.cyl(r, d.length, None, mat, seg=seg, r2=r2, smooth=smooth,
                 m=frame(d, hint, (p1 + p2) / 2))

    def beam(self, p1, p2, w, h, mat, hint=(0, 0, 1)):
        p1, p2 = V(p1), V(p2)
        d = p2 - p1
        m = self.M @ frame(d, hint, (p1 + p2) / 2) @ Matrix.Diagonal((w, h, d.length, 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._assign(r["verts"], mat, False)

    def sphere(self, r, loc, mat, seg=24):
        m = self.M @ Matrix.Translation(V(loc))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=seg // 2,
                                        radius=r, matrix=m)
        self._assign(res["verts"], mat, True)

    def rock(self, r, loc, mat):
        m = self.M @ Matrix.Translation(V(loc)) @ rotm(
            (random.random() * 6, random.random() * 6, random.random() * 6))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=2, radius=r, matrix=m)
        c = self.M @ V(loc)
        for v in res["verts"]:
            v.co = c + (v.co - c) * (0.7 + random.random() * 0.45)
        self._assign(res["verts"], mat, False)

    def tube(self, pts, r, mat, seg=8, caps=True):
        pts = [V(p) for p in pts]
        n = len(pts)
        rings, prev = [], None
        for k, p in enumerate(pts):
            t = (pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)]).normalized()
            if prev is None:
                h = V((0, 0, 1)) if abs(t.z) < 0.9 else V((1, 0, 0))
                nrm = h.cross(t).normalized()
            else:
                nrm = (prev - t * prev.dot(t)).normalized()
            prev = nrm
            b = t.cross(nrm)
            rings.append([self.bm.verts.new(self.M @ (p + (nrm * math.cos(a) + b * math.sin(a)) * r))
                          for a in (2 * math.pi * j / seg for j in range(seg))])
        for r0, r1 in zip(rings, rings[1:]):
            for j in range(seg):
                self.bm.faces.new((r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]))
        if caps:
            self.bm.faces.new(list(reversed(rings[0])))
            self.bm.faces.new(rings[-1])
        self._assign([v for ring in rings for v in ring], mat, True)

    def cable(self, p1, p2, r, mat, sag=0.6, n=14, seg=8):
        p1, p2 = V(p1), V(p2)
        pts = [p1.lerp(p2, t / (n - 1)) - V((0, 0, 4 * sag * (t / (n - 1)) * (1 - t / (n - 1))))
               for t in range(n)]
        self.tube(pts, r, mat, seg)

    def piston(self, p1, p2, r):
        """Hydraulikzylinder: lackierte Hülse + Chromkolben + Augen."""
        p1, p2 = V(p1), V(p2)
        mid = p1.lerp(p2, 0.55)
        self.between(p1, mid, r, M["dark"], seg=16)
        self.between(p1.lerp(p2, 0.48), p1.lerp(p2, 0.56), r * 1.18, M["paint"], seg=16)
        self.between(mid, p2, r * 0.55, M["chrome"], seg=16)
        self.sphere(r * 0.9, p1, M["dark"], 12)
        self.sphere(r * 0.75, p2, M["dark"], 12)

    def rivets_line(self, p1, p2, normal, count, r=0.07, mat=None):
        p1, p2, nrm = V(p1), V(p2), V(normal)
        for k in range(count):
            p = p1.lerp(p2, k / max(count - 1, 1))
            self.cyl(r, 0.06, None, mat or M["dark"], seg=8,
                     m=frame(nrm, (0, 0, 1) if abs(nrm.z) < 0.9 else (0, 1, 0), p + nrm * 0.03))

    def greebles(self, center, u, v, n, w, h, count, mats, depth=(0.05, 0.35)):
        """Zufällige Technik-Aufbauten auf einer Fläche (Kästen, Lüfter, Rohre)."""
        center, u, v, n = V(center), V(u), V(v), V(n)
        rot = Matrix((u, v, n)).transposed().to_4x4()
        for _ in range(count):
            gw = random.uniform(0.25, 1.6)
            gh = random.uniform(0.25, 1.2)
            gd = random.uniform(*depth)
            pu = random.uniform(-w / 2 + gw / 2, w / 2 - gw / 2)
            pv = random.uniform(-h / 2 + gh / 2, h / 2 - gh / 2)
            p = center + u * pu + v * pv + n * gd / 2
            mat = random.choice(mats)
            kind = random.random()
            if kind < 0.65:
                m = self.M @ Matrix.Translation(p) @ rot @ Matrix.Diagonal((gw, gh, gd, 1))
                r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
                self._assign(r["verts"], mat, False)
            elif kind < 0.85:  # Lüftungsgitter
                m = self.M @ Matrix.Translation(p) @ rot @ Matrix.Diagonal((gw, gh, 0.06, 1))
                r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
                self._assign(r["verts"], M["dark"], False)
                for s in range(int(gh / 0.12)):
                    q = p + v * (-gh / 2 + 0.06 + s * 0.12) + n * 0.05
                    m = self.M @ Matrix.Translation(q) @ rot @ Matrix.Diagonal((gw * 0.9, 0.04, 0.08, 1))
                    r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
                    self._assign(r["verts"], M["black"], False)
            else:  # runde Anschlussdose
                self.cyl(min(gw, gh) * 0.35, gd, None, mat, seg=12,
                         m=frame(n, v, p))

    def finish(self, pivot=(0, 0, 0), parent=None, coll=ROBOT):
        pv = V(pivot)
        bmesh.ops.translate(self.bm, verts=self.bm.verts, vec=-pv)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if hasattr(me, "use_auto_smooth"):
            me.use_auto_smooth = True
            me.auto_smooth_angle = rad(40)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        PIVOT[ob.name] = pv
        if parent is not None:
            ob.parent = parent
            ob.location = pv - PIVOT[parent.name]
        else:
            ob.location = pv
        if self.bevel > 0:
            mod = ob.modifiers.new("Fase", "BEVEL")
            mod.width = self.bevel
            mod.segments = 2
            mod.limit_method = "ANGLE"
            mod.angle_limit = rad(60)
            mod.harden_normals = True
            mod.miter_outer = "MITER_ARC"
        return ob


def empty(name, loc, parent=None):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 2
    ROBOT.objects.link(ob)
    PIVOT[name] = V(loc)
    ob.location = V(loc) - (PIVOT[parent.name] if parent else V())
    ob.parent = parent
    return ob


def text(name, body, loc, rot, size, mat, parent, extrude=0.05):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    ROBOT.objects.link(ob)
    ob.parent = parent
    ob.location = V(loc) - PIVOT[parent.name]
    ob.rotation_euler = rot
    return ob


P, Pd = M["paint"], M["dark"]
SIDES = (-1, 1)

# ================================================================ ROOT / HULL
root = empty("KUMPEL7", (0, 0, 0))
HULL_PIV = V((0, 0, 21))
hb = B("Rumpf", bevel=0.12)
hd = B("Rumpf_Details")

# Hauptkörper
hb.box((13, 20, 7), (0, 0, 21), P)
hb.box((12, 19, 0.6), (0, 0, 24.8), Pd)                       # Deck
hb.box((9, 16, 3), (0, 0, 16.5), Pd)                          # Bauch
hb.box((12.4, 3.2, 4), (0, 9.4, 18.4), P, rot=(rad(35), 0, 0))  # Bug-Schräge
hb.box((11, 0.6, 4.2), (0, 10.25, 21.8), M["hazard"])          # Rammschild
hb.box((12, 0.6, 2.6), (0, -10.6, 23.0), Pd)                   # Heck-Kühler
hb.box((12.4, 3.2, 4), (0, -9.4, 18.4), P, rot=(rad(-35), 0, 0))
for k in range(30):                                             # Kühlrippen
    hb.box((0.07, 0.7, 2.3), (-5.6 + k * 0.385, -10.95, 23.0), M["steel"])
for z in (21.2, 20.0):                                          # Heck-Lüfter
    for x in (-3.2, 3.2):
        hd.cyl(1.0, 0.3, (x, -10.95, z - 0.2), Pd, rot=(rad(90), 0, 0), seg=32)
        hd.cyl(0.25, 0.5, (x, -11.0, z - 0.2), M["steel"], rot=(rad(90), 0, 0), seg=12)
        for b in range(7):
            a = b * 2 * math.pi / 7
            hd.box((0.16, 0.04, 0.85), (x + math.cos(a) * 0.5, -11.15, z - 0.2 + math.sin(a) * 0.5),
                   M["black"], rot=(0, -a + rad(90), 0))
        for g in range(6):
            hd.box((2.0, 0.05, 0.05), (x, -11.25, z - 1.0 + 0.32 * g + 0.02), M["steel"])
# Seitenschürzen (segmentiert) + Warnstreifen
for sx in SIDES:
    for k in range(4):
        y = -6.9 + k * 4.6
        hb.box((0.5, 4.4, 4.2), (sx * 6.75, y, 19.8), P, rot=(0, sx * rad(-6), 0))
        hb.box((0.56, 4.4, 0.55), (sx * 6.62, y, 17.85), M["hazard"], rot=(0, sx * rad(-6), 0))
        hd.rivets_line((sx * 7.02, y - 2.0, 21.7), (sx * 7.02, y + 2.0, 21.7), (sx, 0, 0), 9)
        hd.rivets_line((sx * 6.86, y - 2.0, 18.4), (sx * 6.86, y + 2.0, 18.4), (sx, 0, 0), 9)
    # Technik oberhalb der Schürzen
    hd.greebles((sx * 6.5, 0, 23.3), V((0, -sx, 0)), V((0, 0, 1)), V((sx, 0, 0)),
                18, 1.8, 26, [P, Pd, M["paint2"]])
    # Rohrleitungen entlang der Seite
    for j, z in enumerate((23.85, 22.55)):
        x = sx * (6.75 + 0.15 * j)
        pts = [(sx * 6.45, -9.6, z - 0.8), (sx * 6.6, -9.4, z - 0.2), (x, -9.0, z),
               (x, 8.6, z), (sx * 6.6, 9.1, z - 0.3), (sx * 6.45, 9.4, z - 0.9)]
        hd.tube(pts, 0.17, M["copper"] if j else Pd, seg=12)
        for y in range(-8, 9, 2):
            hd.box((0.25, 0.18, 0.5), (x + sx * 0.02, y, z), M["steel"])
    # Leiter
    for ry in (-9.25, -8.45):
        hd.between((sx * 7.35, ry, 15.8), (sx * 7.35, ry, 26.3), 0.06, M["steel"], seg=8)
    for k in range(29):
        hd.between((sx * 7.35, -9.25, 16.1 + k * 0.35), (sx * 7.35, -8.45, 16.1 + k * 0.35),
                   0.035, M["steel"], seg=6, hint=(0, 0, 1))
    for z in (17.0, 21.0, 25.0):
        hd.between((sx * 7.0, -8.85, z), (sx * 7.35, -8.85, z), 0.05, M["steel"], seg=6)
    # Typenschild
# Bug- und Heck-Schräge: Panzerplatten, Greebles
for sy in (1, -1):
    ang = rad(35) * sy
    n_ = V((0, math.cos(rad(35)) * sy, -math.sin(rad(35))))
    u_ = V((1, 0, 0))
    v_ = n_.cross(u_)
    c_ = V((0, sy * 9.4, 18.4)) + n_ * 1.6
    hd.greebles(c_, u_, v_, n_, 11, 3.0, 22, [Pd, P, M["paint2"]], depth=(0.05, 0.25))
# Plattennähte am Hauptkörper
for sx in SIDES:
    for y in (-6.6, -2.2, 2.2, 6.6):
        hd.box((0.06, 0.08, 2.2), (sx * 6.52, y, 23.3), M["black"])
for y in (-6.5, -3.0, 3.0, 6.5):
    hd.box((12.1, 0.08, 0.04), (0, y, 25.11), M["black"])
# Bauch-Flutlichter
for x in (-3, 0, 3):
    for y in (-5, 5):
        hd.box((1.0, 0.8, 0.5), (x, y, 14.75), Pd)
        hd.cyl(0.3, 0.1, (x, y, 14.47), M["lamp"], seg=16)
# Unterboden
hd.greebles((0, 0, 14.98), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, -1)), 8, 15, 30, [Pd, M["paint2"]])
# Front-Greebles über dem Rammschild
hd.greebles((0, 10.52, 24.1), V((1, 0, 0)), V((0, 0, 1)), V((0, 1, 0)), 12, 0.6, 10, [Pd, P])
hd.rivets_line((-5.3, 10.57, 23.75), (5.3, 10.57, 23.75), (0, 1, 0), 22)
hd.rivets_line((-5.3, 10.57, 19.85), (5.3, 10.57, 19.85), (0, 1, 0), 22)
for sx in SIDES:
    hd.rivets_line((sx * 6.52, -9.6, 24.35), (sx * 6.52, 9.6, 24.35), (sx, 0, 0), 40)

DECK = 25.1
# Geländer rund ums Deck
rail_pts = []
for x, y in [(-5.85, -9.3), (5.85, -9.3), (5.85, 9.3), (-5.85, 9.3)]:
    rail_pts.append(V((x, y, DECK)))
for a, b in zip(rail_pts, rail_pts[1:] + rail_pts[:1]):
    n = max(2, int((b - a).length / 1.5))
    for k in range(n + 1):
        p = a.lerp(b, k / n)
        hd.between(p, p + V((0, 0, 1.1)), 0.045, M["steel"], seg=8)
    for h in (0.55, 1.1):
        hd.between(a + V((0, 0, h)), b + V((0, 0, h)), 0.04, M["steel"], seg=8)
    hd.between(a + V((0, 0, 0.08)), b + V((0, 0, 0.08)), 0.06, M["hazard"], seg=4)
# Rundumleuchten an den Deckecken
for x, y in [(-5.85, -9.3), (5.85, -9.3), (5.85, 9.3), (-5.85, 9.3)]:
    hd.cyl(0.18, 0.3, (x, y, DECK + 1.3), Pd, seg=12)
    hd.cyl(0.2, 0.35, (x, y, DECK + 1.6), M["beacon"], seg=16, r2=0.12)

# Erz-Trichter (Bunker) hinten
hb.box((10.4, 9.4, 0.3), (0, -5, DECK + 0.15), Pd)
for sx in SIDES:
    hb.box((0.3, 9.4, 4.2), (sx * 5.3, -5, DECK + 2.2), P, rot=(0, sx * rad(12), 0))
    for k in range(6):
        hd.box((0.22, 0.25, 4.0), (sx * 5.62, -9.0 + k * 1.6, DECK + 2.1), Pd,
               rot=(0, sx * rad(12), 0))
for sy, y in ((1, -0.35), (-1, -9.65)):
    hb.box((11.8, 0.3, 4.2), (0, y, DECK + 2.2), P, rot=(sy * rad(-10), 0, 0))
    for k in range(7):
        hd.box((0.25, 0.22, 4.0), (-5.0 + k * 1.66, y + sy * 0.3, DECK + 2.1), Pd,
               rot=(sy * rad(-10), 0, 0))
hb.box((12.8, 0.4, 0.35), (0, -0.0, DECK + 4.3), M["hazard"])
hb.box((12.8, 0.4, 0.35), (0, -10.0, DECK + 4.3), M["hazard"])

rk = B("Erz_Ladung")
for _ in range(110):
    x, y = random.uniform(-4.8, 4.8), random.uniform(-9.0, -1.0)
    heap = 2.6 * (1 - (x / 5.5) ** 2) * (1 - ((y + 5) / 5) ** 2)
    rk.rock(random.uniform(0.45, 1.25), (x, y, DECK + 1.4 + heap + random.uniform(-0.3, 0.4)),
            M["rock"])

# Förderband vom Bug in den Trichter (linke Deckseite)
cv0, cv1 = V((-4.0, 9.6, DECK + 0.9)), V((-4.0, -1.6, DECK + 5.2))
for sx in (-0.75, 0.75):
    hb.beam(cv0 + V((sx, 0, 0)), cv1 + V((sx, 0, 0)), 0.18, 0.45, Pd, hint=(0, 0, 1))
n = 16
for k in range(n + 1):
    p = cv0.lerp(cv1, k / n)
    hd.cyl(0.13, 1.4, p + V((0, 0, 0.1)), M["steel"], rot=(0, rad(90), 0), seg=12)
d = cv1 - cv0
slope = math.atan2(d.z, -d.y)
hd.box((1.3, d.length, 0.06), (cv0 + cv1) / 2 + V((0, 0, 0.26)), M["rubber"],
       rot=(slope, 0, 0))
for t in (0.15, 0.5, 0.85):
    p = cv0.lerp(cv1, t)
    for sx in (-0.75, 0.75):
        hb.between((p.x + sx, p.y, DECK), (p.x + sx, p.y, p.z - 0.2), 0.12, Pd, seg=8)

# Tanks vor dem Trichter
for x in (-1.9, 0.3):
    hb.cyl(0.85, 6.0, (x, 5.6, DECK + 1.15), M["paint2"], rot=(rad(90), 0, 0), seg=32)
    for y in (3.4, 7.8):
        hb.box((1.9, 0.3, 0.6), (x, y, DECK + 0.35), Pd)
        hd.tube([(x + 0.87 * math.cos(a), y, DECK + 1.15 + 0.87 * math.sin(a))
                 for a in [math.pi * k / 12 for k in range(13)]], 0.05, M["steel"], 6)
    hd.cyl(0.3, 0.25, (x, 8.7, DECK + 1.15), M["steel"], rot=(rad(90), 0, 0), seg=12)
    hd.tube([(x, 8.8, DECK + 1.15), (x, 9.1, DECK + 1.0), (x, 9.3, DECK + 0.3), (x, 9.6, DECK - 0.3)],
            0.09, M["cable"], 8)

# Bedienkabine (rechts vorne auf dem Deck)
cb = V((3.4, 6.6, DECK))
hb.box((3.2, 3.2, 2.6), cb + V((0, 0, 1.3)), M["paint2"])
hb.box((3.6, 3.6, 0.3), cb + V((0, 0, 2.75)), Pd)
hd.box((2.7, 0.08, 1.1), cb + V((0, 1.62, 1.75)), M["glass"])
hd.box((0.08, 2.5, 1.1), cb + V((1.62, 0, 1.75)), M["glass"])
hd.box((0.08, 1.0, 2.0), cb + V((-1.62, 0.6, 1.0)), Pd)  # Tür
hd.cyl(0.25, 0.3, cb + V((0.9, 0.9, 3.05)), M["beacon"], seg=16, r2=0.15)
hd.box((0.5, 0.4, 0.35), cb + V((-0.8, -0.8, 3.05)), Pd)  # Klimagerät
for k in range(4):
    hd.box((0.2, 0.06, 0.25), cb + V((-0.95 + k * 0.6, 1.66, 2.45)), M["lamp"])

# Antennenmast (Gittermast)
am = V((5.0, 1.2, DECK))
tri = [V((math.cos(a) * 0.45, math.sin(a) * 0.45, 0)) for a in (0, 2.09, 4.19)]
H_MAST = 8.5
for t in tri:
    hd.between(am + t, am + t * 0.5 + V((0, 0, H_MAST)), 0.06, M["steel"], seg=8)
for s in range(10):
    z0, z1 = s * H_MAST / 10, (s + 1) * H_MAST / 10
    f0, f1 = 1 - 0.5 * z0 / H_MAST, 1 - 0.5 * z1 / H_MAST
    for a, b in zip(tri, tri[1:] + tri[:1]):
        hd.between(am + a * f0 + V((0, 0, z0)), am + b * f1 + V((0, 0, z1)), 0.025, M["steel"], seg=6)
hd.sphere(0.2, am + V((0, 0, H_MAST + 0.15)), M["red"], 12)
hd.cyl(0.8, 0.3, am + V((0.5, 0, H_MAST - 1.5)), M["steel"], rot=(0, rad(70), 0), r2=0.1, seg=24)
hd.between(am + V((0, 0, H_MAST - 3)), am + V((1.2, 0, H_MAST - 3)), 0.03, M["steel"], seg=6)

# Auspuffrohre
for sx in SIDES:
    ex = V((sx * 6.2, -8.0, DECK))
    hb.box((1.6, 1.6, 1.0), ex + V((0, 0, 0.5)), Pd)
    hd.cyl(0.55, 8.0, ex + V((0, 0, 4.5)), M["steel"], seg=24)
    hd.cyl(0.72, 2.8, ex + V((0, 0, 4.0)), Pd, seg=24)
    for z in (2.0, 3.0, 4.0, 5.0, 6.5):
        hd.cyl(0.62, 0.12, ex + V((0, 0, z)), Pd, seg=24)
    hd.cyl(0.6, 1.2, ex + V((0, 0, 8.4)), M["soot"], seg=24)
    hd.cyl(0.75, 0.08, ex + V((0, 0.35, 9.15)), Pd, rot=(rad(-25), 0, 0), seg=24)

# Schriftzug wird nach finish() hinzugefügt
hull = hb.finish(HULL_PIV, root)
hd.finish(HULL_PIV, hull).name = "Rumpf_Details"
rk.finish(HULL_PIV, hull)
for sx in SIDES:
    text(f"Schriftzug_{'L' if sx < 0 else 'R'}", "KUMPEL-7", (sx * 7.06, 0.4, 19.85),
         (rad(90), 0, rad(90) * sx), 2.0, M["black"], hull)
    text(f"Warnung_{'L' if sx < 0 else 'R'}", "GEFAHR · NICHT WECKEN", (sx * 7.06, 0.4, 18.6),
         (rad(90), 0, rad(90) * sx), 0.42, M["black"], hull, 0.02)

# ================================================================ HEAD
NECK = V((0, 10.0, 22.6))
HM = Matrix.Translation(NECK) @ Matrix.Rotation(rad(-14), 4, "X")  # müde nach vorn gesenkt
kb = B("Kopf", bevel=0.08)
kd = B("Kopf_Details")
for b_ in (kb, kd):
    b_.push(HM)
kb.cyl(1.9, 4.6, (0, 0.4, 0), Pd, rot=(0, rad(90), 0), seg=32)     # Nackengelenk
kb.box((4.5, 3.0, 3.2), (0, 1.2, 0), Pd)
kb.box((7, 5, 4.6), (0, 4.2, 0.6), P)                               # Schädel
kb.box((6.4, 4.0, 0.8), (0, 3.9, 3.1), P, rot=(rad(-6), 0, 0))
kb.box((7.7, 1.4, 1.0), (0, 6.6, 2.25), M["hazard"], rot=(rad(10), 0, 0))  # Stirnschild
for sx in SIDES:
    ex = sx * 1.75
    kb.box((2.3, 0.4, 1.5), (ex, 6.75, 0.85), M["black"])           # Augenhöhle
    kd.cyl(0.78, 0.25, (ex, 6.86, 0.8), Pd, rot=(rad(90), 0, 0), seg=32)
    kd.cyl(0.6, 0.3, (ex, 6.98, 0.8), M["eye"], rot=(rad(90), 0, 0), seg=32)
    kd.cyl(0.25, 0.1, (ex, 7.14, 0.8), M["black"], rot=(rad(90), 0, 0), seg=16)  # Pupille
    # Augenlid – hängt schläfrig herab
    kb.box((2.55, 0.45, 1.08), (ex, 7.12, 1.27), P, rot=(rad(-8), 0, sx * rad(5)))
    kd.rivets_line((ex - 1.1, 7.36, 0.82), (ex + 1.1, 7.36, 0.78), (0, 1, 0), 7, 0.05)
    # Ohren / Seitentrommeln
    kb.cyl(1.3, 0.7, (sx * 3.8, 3.8, 1.0), Pd, rot=(0, rad(90), 0), seg=32)
    kb.cyl(0.95, 0.35, (sx * 4.25, 3.8, 1.0), P, rot=(0, rad(90), 0), seg=32)
    for b in range(10):
        a = b * 2 * math.pi / 10
        kd.cyl(0.08, 0.12, (sx * 4.45, 3.8 + math.cos(a) * 0.7, 1.0 + math.sin(a) * 0.7),
               M["steel"], rot=(0, rad(90), 0), seg=8)
    # Antennen
    kd.between((sx * 4.0, 3.0, 2.2), (sx * 4.6, 1.4, 6.2), 0.07, M["steel"], seg=8)
    kd.sphere(0.16, (sx * 4.6, 1.4, 6.25), M["red"], 12)
    # Kiemen-Lüftung
    for k in range(6):
        kd.box((0.2, 2.2, 0.12), (sx * 3.55, 4.6, -1.0 + k * 0.3), Pd, rot=(rad(-20), 0, 0))
    kd.box((0.1, 2.5, 2.0), (sx * 3.5, 4.6, -0.25), M["black"])
# Scheinwerferleiste auf der Stirn
for x in (-2.7, -0.9, 0.9, 2.7):
    kb.box((1.1, 0.9, 0.85), (x, 6.9, 3.05), Pd)
    kd.cyl(0.33, 0.1, (x, 7.38, 3.05), M["lamp"], rot=(rad(90), 0, 0), seg=24)
    kd.cyl(0.42, 0.12, (x, 7.33, 3.05), M["steel"], rot=(rad(90), 0, 0), seg=24, r2=0.36)
# Brecher-Maul
kb.box((6.3, 2.4, 1.7), (0, 5.8, -1.9), Pd, rot=(rad(-8), 0, 0))
kb.box((5.7, 0.4, 1.0), (0, 6.85, -1.05), M["black"])
for k in range(9):
    x = -2.4 + k * 0.6
    kd.cyl(0.24, 0.85, (x, 7.0, -0.85), M["steel"], rot=(rad(180), 0, 0), r2=0.03, seg=8)
    kd.cyl(0.22, 0.7, (x + 0.3, 7.05, -1.45), M["steel"], r2=0.03, seg=8)
kd.rivets_line((-3.0, 6.95, -2.55), (3.0, 6.95, -2.55), (0, 1, 0), 13)
kd.rivets_line((-3.3, 6.72, 2.85), (3.3, 6.72, 2.85), (0, 1, 0), 14)
# Dachluke + Griffe
kd.cyl(0.9, 0.25, (0, 2.9, 3.6), Pd, seg=32)
kd.between((-0.4, 2.9, 3.85), (0.4, 2.9, 3.85), 0.05, M["steel"], seg=6)
kd.greebles((0, 4.2, 3.55), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 5.5, 2.5, 8, [Pd, P])
for b_ in (kb, kd):
    b_.pop()
head = kb.finish(NECK, hull)
head.rotation_euler = (0, 0, 0)  # Neigung ist in die Mesh-Daten eingebacken
kd.finish(NECK, head)
for sx in SIDES:
    t = text(f"Kopfnummer_{'L' if sx < 0 else 'R'}", "07", (0, 0, 0), (0, 0, 0), 1.1,
             M["black"], head)
    p = HM @ V((sx * 3.53, 3.0, 2.0))
    t.location = p - NECK
    t.rotation_euler = (rad(90) - rad(14) * 0, 0, rad(90) * sx)

# Versorgungskabel Rumpf -> Kopf
cab = B("Nackenkabel")
for k, x in enumerate((-2.2, -1.5, 1.5, 2.2)):
    a = V((x, 9.0, DECK + 0.1))
    b = HM @ V((x * 0.8, 2.2, 3.0))
    cab.cable(a, b, 0.16 if k % 3 else 0.22, M["cable"], sag=-0.5)
cab.finish(NECK, head)

# ================================================================ ARMS
def arm(sx):
    side = "L" if sx < 0 else "R"
    S = V((sx * 7.0, 8.0, 21.0))
    E = V((sx * 7.7, 17.0, 20.4))
    W = V((sx * 6.3, 25.5, 19.4))
    up = B(f"Oberarm_{side}", bevel=0.08)
    ud = B(f"Oberarm_{side}_Details")
    up.sphere(2.0, S, Pd, 32)
    up.cyl(2.2, 1.6, S + V((sx * 0.6, 0, 0)), P, rot=(0, rad(90), 0), seg=32)
    up.cyl(1.4, 0.4, S + V((sx * 1.5, 0, 0)), M["hazard"], rot=(0, rad(90), 0), seg=32)
    up.beam(S, E, 2.0, 2.4, P, hint=(0, 0, 1))
    up.beam(S + V((0, 1.5, 1.35)), E + V((0, -1.2, 1.35)), 2.3, 0.35, Pd, hint=(0, 0, 1))
    up.cyl(1.4, 2.8, E, Pd, rot=(0, rad(90), 0), seg=32)
    up.cyl(0.9, 3.1, E, M["steel"], rot=(0, rad(90), 0), seg=24)
    ud.piston(S + V((0, 1.0, 2.2)), E + V((0, -1.6, 1.8)), 0.38)
    ud.piston(S + V((0, 1.4, -1.6)), E + V((0, -1.4, -1.2)), 0.32)
    ud.greebles(S.lerp(E, 0.5) + V((sx * 1.0, 0, 0)), V((0, 1, 0)) * -sx, V((0, 0, 1)),
                V((sx, 0, 0)), 5.0, 1.6, 9, [Pd, M["paint2"]])
    for k in range(3):
        ud.cable(S + V((sx * 0.9, 0.5, -0.8 - k * 0.3)), E + V((sx * 1.0, -0.5, -0.8 - k * 0.3)),
                 0.08, M["cable"], sag=0.5 + k * 0.15)
    upper = up.finish(S, hull)
    ud.finish(S, upper)

    fa = B(f"Unterarm_{side}", bevel=0.08)
    fd = B(f"Unterarm_{side}_Details")
    fa.beam(E, W, 1.8, 2.0, P, hint=(0, 0, 1))
    fa.beam(E + V((sx * 0.95, 1.0, 0)), W + V((sx * 0.95, -1.2, 0)), 0.25, 1.4, M["hazard"],
            hint=(0, 0, 1))
    fa.cyl(1.5, 1.2, W, Pd, m=frame(W - E, (0, 0, 1), W))
    fd.piston(E + V((0, 1.2, 1.3)), W + V((0, -1.6, 1.1)), 0.3)
    fd.rivets_line(E + V((-sx * 0.92, 1.0, 0.7)), W + V((-sx * 0.92, -1.2, 0.7)), (-sx, 0, 0), 14)
    for k in range(2):
        fd.cable(E + V((0, 0.5, -1.0 - k * 0.25)), W + V((0, -0.8, -1.0 - k * 0.25)), 0.08,
                 M["cable"], sag=0.4 + 0.2 * k)
    fore = fa.finish(E, upper)
    fd.finish(E, fore)
    return W, fore


W_L, fore_L = arm(-1)
W_R, fore_R = arm(1)

# --- Bohrkopf links (dreht sich im Spiel um seine lokale Achse)
fwd = V((0, 1, -0.06)).normalized()
dr = B("Bohrer_L", bevel=0.05)
dr.push(frame(fwd, (0, 0, 1), W_L))
dr.cyl(1.6, 2.0, (0, 0, 1.0), Pd, seg=32)
dr.cyl(1.85, 0.45, (0, 0, 2.2), M["hazard"], seg=32)
for b in range(12):
    a = b * 2 * math.pi / 12
    dr.cyl(0.1, 0.2, (math.cos(a) * 1.6, math.sin(a) * 1.6, 2.45), M["steel"], seg=8)
dr.cyl(1.45, 7.5, (0, 0, 2.4 + 3.75), M["steel"], r2=0.08, seg=48)
for fl in range(2):
    pts, tips = [], []
    for k in range(141):
        t = k / 140
        a = fl * math.pi + t * 5.5 * 2 * math.pi
        r = 1.45 - 1.37 * t + 0.22
        pts.append(V((math.cos(a) * r, math.sin(a) * r, 2.45 + 7.3 * t)))
        if k % 9 == 4:
            tips.append((a, r, 2.45 + 7.3 * t))
    dr.tube(pts, 0.13, M["steel"], seg=8)
    for a, r, z in tips:
        p = V((math.cos(a) * (r + 0.1), math.sin(a) * (r + 0.1), z))
        dr.cyl(0.09, 0.3, None, M["dark"], seg=6, r2=0.01,
               m=frame(V((math.cos(a), math.sin(a), 0)), (0, 0, 1), p))
dr.pop()
dr.finish(W_L, fore_L)

# --- Schaufelrad rechts (dreht sich um die lokale X-Achse)
C = W_R + V((0, 4.2, -0.6))
fk = B("Radgabel_R", bevel=0.06)
for ox in (-1.15, 1.15):
    fk.beam(W_R + V((ox, 0, 0)), C + V((ox, 0, 0)), 0.3, 1.6, P, hint=(0, 0, 1))
    fk.cyl(0.9, 0.35, C + V((ox, 0, 0)), Pd, rot=(0, rad(90), 0), seg=32)
fk.cyl(0.5, 1.2, C + V((1.6, 0, 0)), Pd, rot=(0, rad(90), 0), seg=24)  # Antriebsmotor
fk.finish(W_R, fore_R)

wh = B("Schaufelrad_R", bevel=0.04)
wh.push(Matrix.Translation(C))
wh.cyl(0.85, 2.1, (0, 0, 0), M["steel"], rot=(0, rad(90), 0), seg=32)
for sx in (-0.75, 0.75):
    ring = [V((sx, math.cos(a) * 3.35, math.sin(a) * 3.35))
            for a in [2 * math.pi * k / 72 for k in range(73)]]
    wh.tube(ring, 0.17, P, seg=12, caps=False)
for k in range(10):
    a = 2 * math.pi * k / 10
    for sx in (-0.75, 0.75):
        wh.beam(V((sx, math.cos(a) * 0.8, math.sin(a) * 0.8)),
                V((sx, math.cos(a) * 3.3, math.sin(a) * 3.3)), 0.2, 0.32, Pd, hint=(1, 0, 0))
    wh.push(Matrix.Rotation(a, 4, "X") @ Matrix.Translation((0, 3.75, 0)))
    wh.box((1.6, 0.14, 1.45), (0, -0.55, 0), P)                  # Boden
    wh.box((1.6, 1.25, 0.14), (0, 0.05, -0.7), P)                # Rückwand
    for sx in (-0.8, 0.8):
        wh.box((0.14, 1.25, 1.45), (sx, 0.05, 0), Pd)            # Seiten
    wh.box((1.75, 0.16, 0.2), (0, 0.65, 0.7), M["steel"])        # Lippe
    for t in range(4):
        wh.cyl(0.12, 0.55, (-0.6 + t * 0.4, 0.62, 0.95), M["steel"], r2=0.02, seg=8)
    wh.pop()
wh.pop()
wh.finish(C, fore_R)

# ================================================================ LEGS
LEGS = [  # name, sx, sy, gehoben?
    ("VL", -1, 1, True), ("VR", 1, 1, False),
    ("HL", -1, -1, False), ("HR", 1, -1, True),
]
FEET = {}
for name, sx, sy, lifted in LEGS:
    H = V((sx * 6.4, sy * 6.8, 18.0))
    fy = sy * 12.0 + (3.5 if lifted else -2.0)
    fz = 2.4 if lifted else 0.0
    F = V((sx * 17.0, fy, fz))
    A = F + V((0, 0, 2.9))
    K = V((sx * 15.0, (H.y + A.y) / 2 + sy * 0.6, 26.0 if not lifted else 27.0))
    FEET[name] = F

    hip = empty(f"Huefte_{name}", H, hull)
    th = B(f"Oberschenkel_{name}", bevel=0.1)
    td = B(f"Oberschenkel_{name}_Details")
    th.cyl(2.1, 2.6, H, Pd, seg=32)                                 # Drehkranz
    th.cyl(2.3, 0.35, H + V((0, 0, 1.4)), M["hazard"], seg=32)
    th.cyl(1.6, 3.0, H + V((sx * 0.4, 0, 0.3)), P, rot=(rad(90), 0, 0), seg=32)
    th.beam(H, K, 2.0, 2.4, P, hint=(0, 1, 0))
    th.beam(H + V((0, 0, 1.5)), K + V((0, 0, 1.5)), 2.5, 0.4, Pd, hint=(0, 1, 0))
    for o in (-1.05, 1.05):
        th.beam(H + V((0, o, -0.2)), K + V((0, o, -0.2)), 0.6, 0.25, Pd, hint=(0, 1, 0))
    th.cyl(1.7, 2.8, K, Pd, rot=(rad(90), 0, 0), seg=32)            # Knie
    th.cyl(1.05, 3.1, K, M["steel"], rot=(rad(90), 0, 0), seg=24)
    th.cyl(1.2, 1.4, K + V((sx * 0.4, 0, 1.6)), P, r2=0.2, seg=4,
           rot=(0, 0, rad(45)))                                   # Knie-Dorn
    td.piston(H + V((-sx * 0.2, 0, 4.2)), H.lerp(K, 0.62) + V((0, 0, 1.8)), 0.48)
    td.piston(H.lerp(K, 0.3) + V((0, sy * 1.3, 0.3)), K + V((0, sy * 1.3, -2.0)), 0.36)
    td.rivets_line(H + V((0, 1.22, 0.5)), K + V((0, 1.22, 0.5)), (0, 1, 0), 18)
    td.rivets_line(H + V((0, -1.22, 0.5)), K + V((0, -1.22, 0.5)), (0, -1, 0), 18)
    for k in range(3):
        td.cable(H + V((0, -sy * (0.6 + k * 0.3), -1.0)), K + V((0, -sy * (0.6 + k * 0.3), -1.3)),
                 0.09, M["cable"], sag=0.8 + k * 0.3)
    thigh = th.finish(H, hip)
    td.finish(H, thigh)

    sh = B(f"Unterschenkel_{name}", bevel=0.08)
    sd = B(f"Unterschenkel_{name}_Details")
    sh.between(K, A, 1.55, P, seg=4, r2=1.0, hint=(0, 1, 0), smooth=False)
    sh.between(K.lerp(A, 0.78), K.lerp(A, 0.86), 1.42, M["hazard"], seg=4,
               r2=1.36, hint=(0, 1, 0), smooth=False)
    sh.between(K.lerp(A, 0.05), K.lerp(A, 0.12), 1.63, Pd, seg=4, r2=1.6, hint=(0, 1, 0),
               smooth=False)
    sh.sphere(1.15, A, Pd, 32)
    sh.cyl(1.3, 0.3, A + V((0, 0, 0.9)), M["steel"], seg=32)
    sd.piston(K + V((sx * 1.4, 0, 1.4)), K.lerp(A, 0.45) + V((sx * 1.2, 0, 0)), 0.34)
    sd.greebles(K.lerp(A, 0.45) + V((-sx * 1.02, 0, 0)), V((0, 1, 0)), (A - K).normalized(),
                V((-sx, 0, 0)), 1.2, 9.0, 10, [Pd, M["paint2"]], depth=(0.05, 0.2))
    for k in range(2):
        sd.cable(K + V((0, sy * (0.9 + k * 0.3), -1.0)), A + V((0, sy * (0.8 + k * 0.2), 1.0)),
                 0.08, M["cable"], sag=-0.6 - 0.3 * k)
    shin = sh.finish(K, thigh)
    sd.finish(K, shin)

    ft = B(f"Fuss_{name}", bevel=0.08)
    fd = B(f"Fuss_{name}_Details")
    ft.cyl(2.6, 1.1, F + V((0, 0, 1.0)), Pd, r2=2.1, seg=40)
    ft.cyl(2.75, 0.45, F + V((0, 0, 0.23)), M["rubber"], seg=40)
    ft.cyl(1.6, 0.6, F + V((0, 0, 1.8)), P, seg=32)
    for ox in (-0.9, 0.9):
        ft.beam(A + V((0, ox, 0)), F + V((0, ox * 1.3, 1.7)), 0.3, 1.0, P, hint=(1, 0, 0))
    for ang in (0, 50, -50, 180):
        d = V((0, sy, 0))
        d.rotate(Euler((0, 0, rad(ang) * -sx * sy)))
        if ang == 180:
            d = V((0, -sy, 0))
        a0 = F + d * 2.0 + V((0, 0, 1.0))
        a1 = F + d * 3.8 + V((0, 0, 0.5))
        ft.beam(a0, a1, 0.9, 0.7, P, hint=(0, 0, 1))
        ft.cyl(0.42, 1.4, None, M["steel"], seg=6, r2=0.04,
               m=frame(d + V((0, 0, -0.5)), (0, 0, 1), a1 + d * 0.5 + V((0, 0, -0.25))))
    for b in range(16):
        a = b * 2 * math.pi / 16
        fd.cyl(0.09, 0.15, F + V((math.cos(a) * 2.3, math.sin(a) * 2.3, 1.45)), M["steel"], seg=8)
    foot = ft.finish(A, shin)
    fd.finish(A, foot)

# ================================================================ ENVIRONMENT
gr = B("Boden")
gr.box((600, 600, 1), (0, 0, -0.5), M["ground"])
gr.box((11, 400, 0.06), (0, 150, 0.02), M["asphalt"])
for k in range(25):  # Fahrbahnmarkierung
    gr.box((0.25, 3.0, 0.02), (0, 16 + k * 8, 0.06), simple("Markierung", (0.8, 0.75, 0.6), 0, 0.6)
           if k == 0 else bpy.data.materials["Markierung"])
gr.finish((0, 0, 0), coll=ENV)

sc = B("Geroell")
for _ in range(260):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(9, 90)
    x, y = math.cos(a) * r, math.sin(a) * r
    if abs(x) < 6 and y > 12:
        continue
    sc.rock(random.uniform(0.15, 0.9) * (1 + r / 60), (x, y, 0.1), M["rock"])
# Fußabdrücke/Krater hinter dem Roboter
for name, F in FEET.items():
    for back in range(1, 4):
        p = V((F.x + random.uniform(-0.4, 0.4), F.y - back * 11.0, 0.0))
        sc.cyl(2.9, 0.04, p + V((0, 0, 0.02)), M["mud"], seg=40)
        for k in range(4):  # Krallenspuren
            a = rad(90 * k + 45)
            sc.box((0.6, 1.6, 0.04), p + V((math.cos(a) * 3.4, math.sin(a) * 3.4, 0.02)), M["mud"],
                   rot=(0, 0, a + rad(90)))
        for k in range(5):
            a = random.uniform(0, 2 * math.pi)
            sc.rock(random.uniform(0.2, 0.5), p + V((math.cos(a) * 3.3, math.sin(a) * 3.3, 0.05)),
                    M["rock"])
sc.finish((0, 0, 0), coll=ENV)

# Haus direkt im Weg (Größenvergleich & Story)
hs = B("Haus", bevel=0.03)
hp = V((1.5, 46, 0))
hs.box((8, 7, 5.6), hp + V((0, 0, 2.8)), M["brick"])
for s in (-1, 1):
    hs.box((8.8, 4.6, 0.3), hp + V((0, s * 1.9, 6.75)), M["roof"], rot=(s * rad(-38), 0, 0))
hs.box((0.9, 0.9, 2.4), hp + V((2.2, 1.2, 7.6)), M["brick"])
for x in (-2.3, 2.3):
    for z in (1.6, 4.2):
        hs.box((1.2, 0.1, 1.2), hp + V((x, -3.52, z)), M["window"])
        hs.box((1.4, 0.15, 0.12), hp + V((x, -3.55, z - 0.66)), M["wood"])
hs.box((1.1, 0.1, 2.1), hp + V((0, -3.52, 1.05)), M["wood"])
for z in (1.6, 4.2):
    hs.box((0.1, 1.2, 1.2), hp + V((-4.02, 0, z)), M["window"])
hs.finish((0, 0, 0), coll=ENV)

# Strommasten mit Leitungen entlang der Straße
pl = B("Strommasten")
poles = [V((-7.5, 18 + k * 14, 0)) for k in range(7)]
for p in poles:
    pl.between(p, p + V((0, 0, 9.5)), 0.17, M["wood"], seg=10, r2=0.12)
    pl.between(p + V((-1.4, 0, 8.9)), p + V((1.4, 0, 8.9)), 0.08, M["wood"], seg=6)
for a, b in zip(poles, poles[1:]):
    for ox in (-1.2, 0, 1.2):
        pl.cable(a + V((ox, 0, 8.95)), b + V((ox, 0, 8.95)), 0.025, M["cable"], sag=0.7, n=16, seg=6)
pl.finish((0, 0, 0), coll=ENV)

# Bergarbeiter (Maßstab: 1,8 m)
hu = B("Arbeiter")
hpos = V((-6.5, 27.0, 0))
for ox in (-0.11, 0.11):
    hu.cyl(0.08, 0.85, hpos + V((ox, 0, 0.43)), M["dark"], seg=8)
hu.cyl(0.21, 0.65, hpos + V((0, 0, 1.18)), M["vest"], seg=12, r2=0.18)
hu.sphere(0.12, hpos + V((0, 0, 1.63)), M["skin"], 12)
hu.cyl(0.15, 0.09, hpos + V((0, 0, 1.73)), M["paint"], seg=12, r2=0.11)
hu.between(hpos + V((0.2, 0, 1.45)), hpos + V((0.3, -0.2, 1.9)), 0.05, M["vest"], seg=6)
hu.finish((0, 0, 0), coll=ENV)


# ================================================================ LIGHTS / WORLD / CAMERA
def light(name, kind, loc, rot, energy, color=(1, 1, 1), size=1.0, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "SUN":
        ld.angle = rad(size)
    elif kind == "AREA":
        ld.size = size
    elif kind == "SPOT":
        ld.spot_size = rad(spot or 60)
        ld.spot_blend = 0.6
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    ENV.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


world = bpy.data.worlds.new("Himmel")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
world.node_tree.links.new(sky.outputs[0], bg.inputs[0])

shot = ARGS["shot"]
if shot == "night":
    sky.sun_elevation = rad(-4)
    sky.sun_rotation = rad(160)
    bg.inputs[1].default_value = 0.6
    light("Mond", "SUN", (0, 0, 50), (rad(55), 0, rad(-140)), 0.25, (0.55, 0.65, 1.0), 1)
    for x in (-2.7, -0.9, 0.9, 2.7):
        p = HM @ V((x, 7.6, 3.05))
        light(f"Stirnlampe_{x}", "SPOT", p, (rad(48), 0, 0), 60000, (1.0, 0.8, 0.55), 0.3, 35)
    for x in (-3, 0, 3):
        for y in (-5, 5):
            light(f"Bauchlicht_{x}_{y}", "SPOT", (x, y, 14.3), (0, 0, 0), 25000,
                  (1.0, 0.8, 0.55), 0.3, 70)
    light("Hauslicht", "POINT", hp + V((0, -5, 3)), (0, 0, 0), 800, (1.0, 0.6, 0.3), 1.0)
    M["eye"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 30
else:
    sky.sun_elevation = rad(5)
    sky.sun_rotation = rad(205)
    bg.inputs[1].default_value = 0.35
    light("Sonne", "SUN", (0, 0, 50), (rad(84), 0, rad(-25)), 3.0, (1.0, 0.72, 0.45), 1.5)
    light("Aufhellung", "AREA", (-40, 40, 30), (rad(60), 0, rad(-135)), 40000,
          (0.6, 0.7, 1.0), 25)
    light("Randlicht", "AREA", (25, -35, 40), (rad(55), 0, rad(35)), 60000, (1.0, 0.8, 0.6), 20)

target = bpy.data.objects.new("Kameraziel", None)
ENV.objects.link(target)
cam_d = bpy.data.cameras.new("Kamera")
cam_d.lens = 28
cam = bpy.data.objects.new("Kamera", cam_d)
ENV.objects.link(cam)
c = cam.constraints.new("TRACK_TO")
c.target = target
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam
SHOTS = {
    "hero": ((-38, 54, 2.5), (0, 13, 18.0), 24),
    "night": ((-30, 50, 2.5), (0, 10, 18.0), 26),
    "side": ((-70, 4, 16), (0, 4, 15), 40),
    "front": ((0, 70, 12), (0, 10, 16), 35),
    "top": ((-45, -40, 55), (0, 2, 16), 32),
}
cl, tl, lens = SHOTS.get(shot, SHOTS["hero"])
cam.location = cl
target.location = tl
cam_d.lens = lens

# ================================================================ RENDER SETTINGS
r = scene.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = ARGS["res"]
r.resolution_percentage = 100
scene.cycles.device = "CPU"
scene.cycles.samples = ARGS["samples"]
# Die apt-Version von Blender hat kein OpenImageDenoise -> nur wenn verfügbar
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 6
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    scene.view_settings.view_transform = "Filmic"
scene.view_settings.exposure = -0.5 if shot != "night" else 0.6

if ARGS["blend"]:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(ARGS["blend"]), compress=True)
    print("SAVED", ARGS["blend"])

if ARGS["glb"]:
    bpy.ops.object.select_all(action="DESELECT")
    for ob in ROBOT.all_objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=ARGS["glb"], export_format="GLB", use_selection=True,
                              export_apply=True)
    print("EXPORTED", ARGS["glb"])

if ARGS["render"]:
    r.filepath = ARGS["render"]
    bpy.ops.render.render(write_still=True)
    print("RENDERED", ARGS["render"])

# Statistik
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for ob in ROBOT.all_objects:
    if ob.type == "MESH":
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ob.evaluated_get(dg).to_mesh_clear()
print(f"STATS objects={len(ROBOT.all_objects)} triangles={tris}")
