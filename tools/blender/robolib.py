"""
robolib – gemeinsame Bausteine für prozedurale Roboter in Blender (Cycles).

Wird von build_kumpel.py, build_frosthauer.py usw. per `from robolib import *` genutzt.
Keine heruntergeladenen Modelle oder Texturen – alles entsteht aus Code.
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

ROBOT = bpy.data.collections.new("Roboter")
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
            metal_base=0.0, dirt=1.0, frost=0.0, hazard_cols=None, camo=None):
    """Lack mit Kantenabrieb, Rost, Schmutz von unten, Regenschlieren und optional Raureif."""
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
        ha, hb_ = hazard_cols or ((0.92, 0.62, 0.04), (0.025, 0.025, 0.025))
        base = mix(stripe, ha, hb_)
    elif camo:
        # Drei-Ton-Tarnmuster mit harten, leicht ausgefransten Kanten
        warp = N.new("ShaderNodeTexNoise")
        warp.inputs["Scale"].default_value = 0.09
        warp.inputs["Detail"].default_value = 3.0
        warp.inputs["Distortion"].default_value = 0.6
        L(tc.outputs["Object"], warp.inputs["Vector"])
        warp2 = N.new("ShaderNodeTexNoise")
        warp2.inputs["Scale"].default_value = 0.13
        warp2.inputs["Detail"].default_value = 3.0
        warp2.noise_dimensions = "4D"
        warp2.inputs["W"].default_value = 3.7
        L(tc.outputs["Object"], warp2.inputs["Vector"])
        base = mix(mrange(warp.outputs["Fac"], 0.5, 0.52), col, camo[0])
        base = mix(mrange(warp2.outputs["Fac"], 0.56, 0.58), base, camo[1])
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
    rcol = mix(noise(2.0, 4.0, 0.5), (0.12, 0.04, 0.015), (0.42, 0.16, 0.05))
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
    bev.samples = 16
    bev.inputs["Radius"].default_value = 0.07
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L(bev.outputs["Normal"], dot.inputs[0])
    L(geo.outputs["Normal"], dot.inputs[1])
    edge = mrange(dot.outputs["Value"], 0.985, 0.85)
    edge = op("MULTIPLY", edge, mrange(noise(1.2, 4.0, 0.5), 0.4, 0.6))
    edge = op("MULTIPLY", edge, wear)
    c = mix(edge, c, (0.5, 0.5, 0.52))

    if frost > 0:
        sepn = N.new("ShaderNodeSeparateXYZ")
        L(geo.outputs["Normal"], sepn.inputs[0])
        up = mrange(sepn.outputs["Z"], 0.25, 0.75)
        fmask = op("ADD", up, op("MULTIPLY", edge, 2.0))
        fmask = op("MULTIPLY", fmask, mrange(noise(0.7, 5.0, 0.55), 0.3, 0.55))
        fmask = op("MULTIPLY", fmask, frost)
        c = mix(fmask, c, (0.82, 0.9, 0.97))
    else:
        fmask = None
    L(c, bs.inputs["Base Color"])
    L(op("ADD", edge, metal_base), bs.inputs["Metallic"])
    rgh = op("ADD", op("MULTIPLY", rmask, 0.45), op("MULTIPLY", dmask, 0.4))
    rgh = op("ADD", rgh, mrange(noise(1.2, 3.0, 0.5), 0.3, 0.7, rough - 0.08, rough + 0.08))
    rgh = op("SUBTRACT", rgh, op("MULTIPLY", edge, 0.15))
    if fmask is not None:
        rgh = op("ADD", rgh, op("MULTIPLY", fmask, 0.4))
        bs.inputs["Coat Weight"].default_value = 0.0
    L(rgh, bs.inputs["Roughness"])

    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.02
    L(op("ADD", noise(3.0, 3.0, 0.45), op("MULTIPLY", rmask, 0.6), clamp=False),
      bump.inputs["Height"])
    L(bump.outputs["Normal"], bs.inputs["Normal"])
    return m





M = {}  # Material-Tabelle; Skripte füllen sie mit M.update({...}).
        # B.piston/greebles/rivets erwarten die Schlüssel paint, dark, chrome, black.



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

    def hull(self, pts, mat):
        """Facettierte Panzerplatte: konvexe Hülle aus Eckpunkten."""
        vs = [self.bm.verts.new(self.M @ V(p)) for p in pts]
        res = bmesh.ops.convex_hull(self.bm, input=vs, use_existing_faces=False)
        drop = list({g for g in res.get("geom_interior", []) + res.get("geom_unused", [])
                     if isinstance(g, bmesh.types.BMVert)})
        if drop:
            bmesh.ops.delete(self.bm, geom=drop, context="VERTS")
        self._assign([v for v in vs if v.is_valid], mat, False)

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

    def finish(self, pivot=(0, 0, 0), parent=None, coll=ROBOT, cut=None):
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
        if cut is not None:  # Schaden: Schneidekörper exakt abziehen (vor der Fase)
            bo = ob.modifiers.new("Schaden", "BOOLEAN")
            bo.operation = "DIFFERENCE"
            bo.solver = "EXACT"
            bo.object = cut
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
    if hasattr(ob, "visible_camera"):
        ob.visible_camera = False  # Lichtquellen selbst nicht als Kugeln rendern
    ENV.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ================================================================ CAMERA / RENDER / OUTPUT
def camera(shots, shot):
    target = bpy.data.objects.new("Kameraziel", None)
    ENV.objects.link(target)
    cam_d = bpy.data.cameras.new("Kamera")
    cam = bpy.data.objects.new("Kamera", cam_d)
    ENV.objects.link(cam)
    c = cam.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    scene.camera = cam
    cl, tl, lens = shots.get(shot, next(iter(shots.values())))
    cam.location, target.location, cam_d.lens = cl, tl, lens
    return cam


def setup_denoise(strength=1.0):
    """Entrauschen ohne OpenImageDenoise (fehlt in der apt-Version von Blender).

    Kantenerhaltender Bilateral-Filter im Compositor. Gesteuert wird er von Normalen + Albedo:
    Geometrie- und Texturkanten bleiben scharf, nur das Sample-Rauschen in den Flächen wird
    geglättet. Leuchtende Stellen (Emission) werden danach wieder unverändert darübergelegt.
    """
    vl = scene.view_layers[0]
    vl.use_pass_normal = True
    vl.use_pass_diffuse_color = True
    vl.use_pass_emit = True
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    comp = nt.nodes.new("CompositorNodeComposite")
    # Steuerbild: Albedo + Normalen
    nmix = nt.nodes.new("CompositorNodeMixRGB")
    nmix.blend_type = "ADD"
    nmix.inputs[0].default_value = 0.5
    nt.links.new(rl.outputs["DiffCol"], nmix.inputs[1])
    nt.links.new(rl.outputs["Normal"], nmix.inputs[2])
    img = rl.outputs["Image"]
    for it in range(2):
        bil = nt.nodes.new("CompositorNodeBilateralblur")
        bil.iterations = 2
        bil.sigma_color = 0.08 * strength
        bil.sigma_space = 3.0 + 2.0 * it
        nt.links.new(img, bil.inputs["Image"])
        nt.links.new(nmix.outputs[0], bil.inputs["Determinator"])
        img = bil.outputs[0]
    # Leuchtflächen scharf wieder drüberlegen (die würden sonst ausfransen)
    add = nt.nodes.new("CompositorNodeMixRGB")
    add.blend_type = "LIGHTEN"
    add.inputs[0].default_value = 1.0
    nt.links.new(img, add.inputs[1])
    nt.links.new(rl.outputs["Emit"], add.inputs[2])
    nt.links.new(add.outputs[0], comp.inputs["Image"])


def finalize(root, exposure=0.0, look="AgX - Medium High Contrast", clamp_direct=0.0):
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = ARGS["res"]
    r.resolution_percentage = 100
    cy = scene.cycles
    cy.device = "CPU"
    cy.samples = ARGS["samples"]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.008
    cy.use_denoising = False          # kein OIDN in diesem Build -> setup_denoise()
    cy.max_bounces = 6
    cy.sample_clamp_direct = clamp_direct
    cy.sample_clamp_indirect = 3.0    # verhindert "Glühwürmchen"-Pixel
    cy.blur_glossy = 1.0              # Filter Glossy: weniger Reflexionsrauschen
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    r.filter_size = 1.8               # etwas weicheres Pixel-Filter
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = look
    except Exception:
        scene.view_settings.view_transform = "Filmic"
    scene.view_settings.exposure = exposure
    if ARGS.get("denoise", "1") != "0":
        setup_denoise()

    if ARGS["blend"]:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(ARGS["blend"]), compress=True)
        print("SAVED", ARGS["blend"])
    if ARGS["glb"]:
        try:
            bpy.ops.object.select_all(action="DESELECT")
            for ob in ROBOT.all_objects:
                ob.select_set(True)
            bpy.context.view_layer.objects.active = root
            bpy.ops.export_scene.gltf(filepath=ARGS["glb"], export_format="GLB",
                                      use_selection=True, export_apply=True)
            print("EXPORTED", ARGS["glb"])
        except Exception as e:  # z. B. fehlendes numpy
            print("GLB-EXPORT FEHLGESCHLAGEN:", e)
    if ARGS["render"]:
        r.filepath = ARGS["render"]
        bpy.ops.render.render(write_still=True)
        print("RENDERED", ARGS["render"])

    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in ROBOT.all_objects:
        if ob.type == "MESH":
            me = ob.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            ob.evaluated_get(dg).to_mesh_clear()
    print(f"STATS objects={len(ROBOT.all_objects)} triangles={tris}")
