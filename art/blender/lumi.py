"""Gera o modelo 3D da Lumi (Mago) para o protótipo.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/lumi.py            # exporta o .glb
    blender -b --python-exit-code 1 -P art/blender/lumi.py -- --render # e renderiza vistas em art/renders/

Convenções: Z para cima, o gato olha para +Y (vira -Z no Godot). 1 unidade = 1 m do jogo.
Cada acessório é um objeto separado (docs/06-direcao-de-arte.md), filho do vazio "Lumi".
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_GLB = os.path.join(ROOT, "assets", "characters", "lumi", "lumi.glb")
RENDER_DIR = os.path.join(ROOT, "art", "renders")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

random.seed(7)


# ---------------------------------------------------------------- cores
def lin(c):
    """sRGB (0..1) -> linear."""
    return tuple(x ** 2.2 for x in c)


FUR = (0.96, 0.84, 0.66)        # creme / ruivo bem claro
FUR_LIGHT = (0.99, 0.94, 0.84)  # focinho, peito, barriga
FUR_STRIPE = (0.88, 0.66, 0.44) # tabby suave
PAW = (1.0, 0.97, 0.92)         # patas brancas/creme
NOSE = (0.93, 0.58, 0.60)
EYE = (0.05, 0.035, 0.03)
FOIL = (0.86, 0.87, 0.90)
PURPLE = (0.22, 0.10, 0.34)
GOLD = (0.95, 0.76, 0.36)
BRONZE = (0.72, 0.48, 0.24)
BRASS = (0.80, 0.62, 0.30)
LEATHER = (0.36, 0.22, 0.13)
TWINE = (0.78, 0.68, 0.50)
HOURGLASS_BLUE = (0.35, 0.75, 1.0)


# ---------------------------------------------------------------- materiais
def make_mat(name, color=(1, 1, 1), metallic=0.0, rough=0.6, emission=None, strength=0.0,
             alpha=1.0, vcol=False, image=None, double=False):
    m = bpy.data.materials.new(name)  # no Blender 5, materiais já usam nós
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*lin(color), 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emission:
        p.inputs["Emission Color"].default_value = (*lin(emission), 1.0)
        p.inputs["Emission Strength"].default_value = strength
    if vcol:
        n = nt.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "Col"
        nt.links.new(n.outputs["Color"], p.inputs["Base Color"])
    if image is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    m.use_backface_culling = not double
    return m


def constellation_texture(w=1024, h=512):
    """Tecido roxo gasto com constelações, estrelas e círculos astrológicos dourados."""
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = (np.sin(xx * 0.045 + np.sin(yy * 0.03) * 3.0) * 0.5 + 0.5) * 0.18 + rng.random((h, w)) * 0.06
    col = np.array(PURPLE, np.float32)[None, None, :] * (0.8 + n[..., None])
    gold = np.array(GOLD, np.float32)

    def paint(mask, c, a=1.0):
        col[mask] = col[mask] * (1 - a) + c * a

    def disc(cx, cy, r, a=1.0):
        paint((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r, gold, a)

    def ring(cx, cy, r, t, a=0.9):
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        paint(np.abs(d - r) < t, gold, a)

    def line(x0, y0, x1, y1, t=1.3, a=0.8):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy + 1e-6
        s = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
        d = np.sqrt((xx - x0 - s * dx) ** 2 + (yy - y0 - s * dy) ** 2)
        paint(d < t, gold, a)

    # círculos astrológicos com marcações
    for cx, cy, r in ((260, 250, 120), (760, 200, 95), (540, 420, 70)):
        ring(cx, cy, r, 2.2)
        ring(cx, cy, r * 0.72, 1.4, 0.7)
        for k in range(12):
            ang = k * math.tau / 12
            line(cx + math.cos(ang) * r * 0.72, cy + math.sin(ang) * r * 0.72,
                 cx + math.cos(ang) * r, cy + math.sin(ang) * r, 1.0, 0.7)
    # constelações
    for _ in range(9):
        cx, cy = rng.uniform(40, w - 40), rng.uniform(40, h - 40)
        pts = [(cx + rng.normal(0, 55), cy + rng.normal(0, 40)) for _ in range(int(rng.integers(4, 7)))]
        for a, b in zip(pts, pts[1:]):
            line(*a, *b, 1.1, 0.75)
        for p in pts:
            disc(*p, 4.5)
    # estrelas soltas
    for _ in range(260):
        disc(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.8, 2.2), rng.uniform(0.5, 1.0))
    # bordas gastas/escurecidas
    edge = np.clip(1.0 - np.minimum(yy, h - 1 - yy) / 60.0, 0, 1)[..., None]
    col = col * (1 - 0.45 * edge)

    img = bpy.data.images.new("capa_constelacoes", w, h, alpha=False)
    rgba = np.concatenate([np.clip(col, 0, 1), np.ones((h, w, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    img.pack()
    return img


# ---------------------------------------------------------------- geometria
def faces_of(verts):
    return {f for v in verts for f in v.link_faces}


def finish(faces, mat_index, smooth=True):
    for f in faces:
        f.material_index = mat_index
        f.smooth = smooth


def xform(center=(0, 0, 0), scale=(1, 1, 1), rot=None):
    R = rot if rot is not None else Matrix.Identity(4)
    return Matrix.Translation(Vector(center)) @ R @ Matrix.Diagonal((*scale, 1.0))


def sphere(bm, center, radius, scale=(1, 1, 1), mat=0, segs=24, rings=14, rot=None, smooth=True):
    v = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)["verts"]
    bmesh.ops.transform(bm, matrix=xform(center, scale, rot), verts=v)
    finish(faces_of(v), mat, smooth)
    return v


def cylinder(bm, center, r1, r2, depth, mat=0, segs=16, rot=None, smooth=True, caps=True):
    v = bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs,
                              radius1=r1, radius2=r2, depth=depth)["verts"]
    bmesh.ops.transform(bm, matrix=xform(center, rot=rot), verts=v)
    finish(faces_of(v), mat, smooth)
    return v


def surface(bm, f, nu, nv, wrap_u=False, wrap_v=False, mat=0, smooth=True, keep=None, uv=None):
    """Superfície paramétrica f(u, v) -> Vector, u, v em [0, 1]."""
    pu = nu if wrap_u else nu + 1
    pv = nv if wrap_v else nv + 1
    grid = [[bm.verts.new(f(i / nu, j / nv)) for j in range(pv)] for i in range(pu)]
    faces = []
    for i in range(nu):
        for j in range(nv):
            if keep is not None and not keep(i, j):
                continue
            quad = (grid[i][j], grid[(i + 1) % pu][j], grid[(i + 1) % pu][(j + 1) % pv], grid[i][(j + 1) % pv])
            fc = bm.faces.new(quad)
            faces.append(fc)
            if uv is not None:
                for loop, (a, b) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uv].uv = (a / nu, b / nv)
    finish(faces, mat, smooth)
    return [v for row in grid for v in row]


def frame(direction):
    """Base ortonormal com Z = direction."""
    z = Vector(direction).normalized()
    ref = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
    x = ref.cross(z).normalized()
    y = z.cross(x)
    return x, y, z


def torus(bm, center, axis, R, r, mat=0, nu=32, nv=10, scale_r=(1, 1), lumpy=0.0, uv=None, smooth=True):
    x, y, z = frame(axis)
    c = Vector(center)

    def f(u, v):
        a, b = u * math.tau, v * math.tau
        radial = x * math.cos(a) * scale_r[0] + y * math.sin(a) * scale_r[1]
        rr = r * (1 + lumpy * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, v * 4))))
        return c + radial * R + radial.normalized() * math.cos(b) * rr + z * math.sin(b) * rr

    return surface(bm, f, nu, nv, wrap_u=True, wrap_v=True, mat=mat, uv=uv, smooth=smooth)


def band(bm, center, axis, rx, ry, width, mat=0, nu=40, phase=0.0):
    """Correia/cinto: faixa achatada em volta de um eixo."""
    x, y, z = frame(axis)
    c = Vector(center)

    def f(u, v):
        a = u * math.tau + phase
        radial = x * math.cos(a) * rx + y * math.sin(a) * ry
        return c + radial + z * (v - 0.5) * width

    return surface(bm, f, nu, 1, wrap_u=True, mat=mat)


def spline(points, t):
    """Catmull-Rom por pontos, t em [0, 1]."""
    pts = [Vector(p) for p in points]
    n = len(pts) - 1
    s = min(t * n, n - 1e-6)
    i = int(s)
    u = s - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def tube(bm, points, radius_fn, mat=0, nu=24, nv=12):
    # Referenciais por transporte paralelo: o tubo não torce quando a curva sobe.
    def tangent(u):
        return (spline(points, min(u + 0.01, 1)) - spline(points, max(u - 0.01, 0))).normalized()

    frames = []
    t = tangent(0.0)
    n = frame(t)[0]
    for i in range(nu + 1):
        t2 = tangent(i / nu)
        n = (t.rotation_difference(t2) @ n).normalized()
        t = t2
        frames.append((n, t.cross(n)))

    def f(u, v):
        x, y = frames[round(u * nu)]
        a = v * math.tau
        return spline(points, u) + (x * math.cos(a) + y * math.sin(a)) * radius_fn(u)

    return surface(bm, f, nu, nv, wrap_v=True, mat=mat)


def new_object(name, bm, mats, parent):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # superfícies paramétricas nascem com normais variadas
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


# ---------------------------------------------------------------- partes
def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def paint_fur(bm, region_of):
    """Pinta cores de vértice: região -> cor base, com tabby suave e partes claras."""
    layer = bm.loops.layers.color.new("Col")
    for f in bm.faces:
        for loop in f.loops:
            p = loop.vert.co
            region = region_of.get(loop.vert.index, "body")
            if region == "paw":
                c = PAW
            elif region in ("muzzle", "chin"):
                c = FUR_LIGHT
            else:
                c = FUR
                if region == "body":
                    c = mix(c, FUR_LIGHT, smoothstep(0.34, 0.22, p.z))           # barriga
                    c = mix(c, FUR_LIGHT, smoothstep(0.20, 0.36, p.y) * smoothstep(0.52, 0.36, p.z))  # peito
                    stripe = smoothstep(0.35, 0.9, math.sin(p.y * 38 + math.sin(p.x * 12) * 1.5))
                    c = mix(c, FUR_STRIPE, stripe * 0.55 * smoothstep(0.38, 0.5, p.z))
                elif region == "head":
                    c = mix(c, FUR_LIGHT, smoothstep(0.66, 0.56, p.z) * smoothstep(0.38, 0.5, p.y))
                    stripe = smoothstep(0.4, 0.9, math.sin(p.x * 70))
                    c = mix(c, FUR_STRIPE, stripe * 0.5 * smoothstep(0.76, 0.84, p.z) * smoothstep(0.38, 0.48, p.y))
                elif region == "tail":
                    stripe = smoothstep(0.2, 0.8, math.sin(p.y * 45 + p.z * 45))
                    c = mix(c, FUR_STRIPE, stripe * 0.6)
                elif region == "leg":
                    c = mix(FUR, FUR_LIGHT, smoothstep(0.14, 0.05, p.z))
            loop[layer] = (*lin(c), 1.0)


def build_body(root):
    bm = bmesh.new()
    regions = {}

    def tag(verts, name):
        for v in verts:
            v.index = len(regions)
            regions[v.index] = name

    # índices: 0 pelo, 1 olho, 2 brilho do olho, 3 nariz, 4 bigode
    tag(sphere(bm, (0, -0.02, 0.37), 1.0, (0.20, 0.34, 0.19)), "body")       # tronco
    tag(sphere(bm, (0, 0.22, 0.46), 1.0, (0.17, 0.15, 0.20)), "body")        # peito / pescoço
    tag(sphere(bm, (0, 0.33, 0.68), 0.21, segs=32, rings=20), "head")        # cabeça de filhote
    for sx in (-1, 1):
        tag(sphere(bm, (sx * 0.045, 0.50, 0.625), 1.0, (0.07, 0.05, 0.055)), "muzzle")
        tag(sphere(bm, (sx * 0.13, 0.42, 0.62), 1.0, (0.08, 0.07, 0.07)), "head")   # bochechas fofas
    tag(sphere(bm, (0, 0.49, 0.58), 0.042), "chin")
    for sx in (-1, 1):
        for y in (0.19, -0.22):
            tag(cylinder(bm, (sx * 0.11, y, 0.17), 0.05, 0.06, 0.30, caps=False), "leg")
            tag(sphere(bm, (sx * 0.11, y + 0.02, 0.035), 1.0, (0.065, 0.085, 0.045)), "paw")
    tag(tube(bm, [(0, -0.22, 0.40), (0, -0.48, 0.36), (0, -0.66, 0.44), (0.06, -0.78, 0.66), (0.12, -0.74, 0.82)],
             lambda u: 0.05 * (1 - 0.35 * u) * math.sqrt(max(0.0, min(1.0, (1 - u) * 10)))), "tail")

    # olhos enormes, redondos e escuros
    for sx in (-1, 1):
        tag(sphere(bm, (sx * 0.085, 0.497, 0.725), 1.0, (0.068, 0.045, 0.07), mat=1, segs=24, rings=16), "eye")
        tag(sphere(bm, (sx * 0.085 + 0.022, 0.538, 0.752), 0.016, mat=2, segs=10, rings=6), "eye")
        tag(sphere(bm, (sx * 0.085 - 0.02, 0.540, 0.70), 0.007, mat=2, segs=8, rings=4), "eye")
    tag(sphere(bm, (0, 0.552, 0.658), 1.0, (0.024, 0.016, 0.016), mat=3, segs=12, rings=8), "nose")
    # bigodes brancos longos
    for sx in (-1, 1):
        for k, (dz, ang) in enumerate(((0.012, 8), (0.0, 0), (-0.012, -9))):
            a = math.radians(ang)
            d = Vector((sx * math.cos(a) * 0.95, 0.25, math.sin(a)))
            rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            start = Vector((sx * 0.07, 0.535, 0.625 + dz))
            tag(cylinder(bm, start + d.normalized() * 0.12, 0.0035, 0.0008, 0.24, mat=4, segs=5, rot=rot, caps=False), "whisker")

    paint_fur(bm, regions)
    mats = [
        make_mat("pelo", vcol=True, rough=0.85),
        make_mat("olho", EYE, rough=0.04),
        make_mat("brilho_olho", (1, 1, 1), emission=(1, 1, 1), strength=2.0),
        make_mat("nariz", NOSE, rough=0.5),
        make_mat("bigode", (1, 1, 1), rough=0.4),
    ]
    return new_object("Lumi_Corpo", bm, mats, root)


def build_hat(root):
    """Chapéu de papel-alumínio: cone de mago amassado à mão, ponta torcida com fiapo."""
    bm = bmesh.new()
    base = Vector((0, 0.30, 0.815))
    R, H = 0.225, 0.52
    tilt = Matrix.Rotation(math.radians(-14), 4, "X")

    def f(u, v):
        a = v * math.tau + u * u * 2.5                      # torção perto da ponta
        r = R * (1 - u) ** 0.85 + 0.004
        crumple = noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, u * 9))) * 0.022 * (1 - 0.6 * u)
        p = Vector((math.cos(a) * (r + crumple), math.sin(a) * (r + crumple), H * u))
        p.x += 0.05 * smoothstep(0.55, 1.0, u) ** 1.5      # ponta dobrando
        return base + (tilt @ p)

    surface(bm, f, 14, 40, wrap_v=True, mat=0, smooth=False)
    # aba amassada (dobra do alumínio)
    torus(bm, base + Vector((0, 0, 0.012)), tilt @ Vector((0, 0, 1)), R + 0.004, 0.013, mat=0, nu=40, nv=6,
          lumpy=0.5, smooth=False)
    # fiapo de barbante saindo da ponta
    tip = base + tilt @ Vector((0.05, 0, H))
    tube(bm, [tip, tip + Vector((0.03, -0.02, 0.05)), tip + Vector((0.09, -0.01, 0.07)), tip + Vector((0.13, -0.03, 0.04))],
         lambda u: 0.006, mat=1, nu=10, nv=5)
    return new_object("Lumi_Chapeu", bm, [make_mat("aluminio", FOIL, metallic=0.7, rough=0.28),
                                          make_mat("barbante", TWINE, rough=0.9)], root)


def build_cape(root, tex):
    """Capa roxa estrelada, esfarrapada nas bordas, presa por um xale amassado no pescoço."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    nu, nv = 18, 26

    def jag(seed, x):
        return noise.noise(Vector((x * 6.0, seed, 0.3))) * 0.5 + 0.5

    def f(u, v):
        side = 1 if v >= 0.5 else -1
        s = abs(v - 0.5) * 2                                  # 0 no dorso, 1 na barra
        y = 0.30 - 0.62 * u - 0.10 * u * jag(2.0, v) ** 2     # barra de trás irregular
        rx, rz, zc = 0.235 + 0.045 * u, 0.215, 0.40 - 0.03 * u
        arc = rx * math.pi / 2
        hem = 0.12 + 0.11 * jag(1.0, u + side * 3)            # barra lateral irregular
        dist = s * (arc + hem)
        if dist <= arc:
            a = dist / rx
            x, z = side * rx * math.sin(a), zc + rz * math.cos(a)
        else:
            x, z = side * (rx + 0.06 * (dist - arc)), zc - (dist - arc)
        wave = noise.noise(Vector((u * 5, v * 5, 1.7))) * 0.018
        return Vector((x + side * wave, y, z + wave * 0.5))

    def keep(i, j):
        edge = min(nu - 1 - i, j, nv - 1 - j)
        return not (edge == 0 and random.random() < 0.3)   # rasgos

    surface(bm, f, nu, nv, mat=0, keep=keep, uv=uv)
    # xale amassado em volta do pescoço
    torus(bm, (0, 0.27, 0.52), (0, 0.6, 0.8), 0.165, 0.065, mat=0, nu=36, nv=12, lumpy=0.35, uv=uv)
    # ponta de pano caindo na frente, sob o broche
    def front(u, v):
        return Vector(((v - 0.5) * 0.16 * (1 - 0.4 * u), 0.43 + 0.02 * u, 0.40 - 0.16 * u - 0.04 * jag(4.0, v) * u))
    surface(bm, front, 4, 6, mat=0, uv=uv)
    ob = new_object("Lumi_Capa", bm, [make_mat("capa", image=tex, rough=0.9, double=True)], root)
    mod = ob.modifiers.new("espessura", "SOLIDIFY")
    mod.thickness = 0.008
    return ob


def build_brooch(root):
    """Broche-astrolábio de bronze (esfera armilar) prendendo a capa no peito."""
    bm = bmesh.new()
    c = Vector((0, 0.455, 0.43))
    facing = Vector((0, 1, -0.25))
    sphere(bm, c, 0.026, mat=0)
    torus(bm, c, facing, 0.055, 0.007, mat=0, nu=32, nv=6)
    torus(bm, c, Vector((1, 0.3, 0.2)), 0.042, 0.005, mat=0, nu=28, nv=6)
    torus(bm, c, Vector((-0.4, 0.3, 1)), 0.042, 0.005, mat=0, nu=28, nv=6)
    return new_object("Lumi_Broche", bm, [make_mat("bronze", BRONZE, metallic=0.9, rough=0.35)], root)


def build_straps(root):
    """Correias de couro cruzando o peito e cinto com fivelas."""
    bm = bmesh.new()
    band(bm, (0, 0.04, 0.36), (0, 1, 0), 0.212, 0.198, 0.05, mat=0)              # cinto
    for sx in (-1, 1):                                                           # X no peito
        band(bm, (0, 0.22, 0.46), (sx, 0, -1), 0.205, 0.175, 0.035, mat=0)
        cylinder(bm, (sx * 0.214, 0.04, 0.36), 0.03, 0.03, 0.012, mat=1, segs=4,
                 rot=Matrix.Rotation(math.pi / 2, 4, "Y"), smooth=False)          # fivelas
    return new_object("Lumi_Correias", bm, [make_mat("couro", LEATHER, rough=0.7),
                                            make_mat("fivela", BRASS, metallic=0.9, rough=0.35)], root)


def build_spyglass(root):
    """Luneta de latão presa na cintura (lado em que aparece na key art)."""
    bm = bmesh.new()
    rot = Matrix.Rotation(math.radians(-80), 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Y")
    axis = (rot @ Vector((0, 0, 1)).to_4d()).to_3d()
    start = Vector((0.245, -0.06, 0.29))
    off = 0.0
    for r, L in ((0.040, 0.11), (0.033, 0.09), (0.027, 0.075)):
        cylinder(bm, start + axis * (off + L / 2), r, r, L, mat=0, segs=18, rot=rot)
        cylinder(bm, start + axis * (off + L - 0.006), r + 0.005, r + 0.005, 0.012, mat=1, segs=18, rot=rot)
        off += L - 0.01
    cylinder(bm, start + axis * (off + 0.006), 0.02, 0.02, 0.004, mat=2, segs=18, rot=rot)  # lente
    return new_object("Lumi_Luneta", bm, [make_mat("latao", BRASS, metallic=0.95, rough=0.3),
                                          make_mat("latao_escuro", BRONZE, metallic=0.9, rough=0.45),
                                          make_mat("lente", (0.6, 0.75, 0.85), metallic=0.2, rough=0.05)], root)


def build_lantern(root):
    """Lanterna-ampulheta de vidro e latão com brilho azul, pendurada no cinto."""
    bm = bmesh.new()
    c = Vector((-0.255, 0.02, 0.255))
    cylinder(bm, c, 0.046, 0.046, 0.11, mat=0, segs=16)                        # vidro
    for dz in (-0.062, 0.062):
        cylinder(bm, c + Vector((0, 0, dz)), 0.052, 0.052, 0.016, mat=1, segs=16)
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        cylinder(bm, c + Vector((math.cos(a) * 0.048, math.sin(a) * 0.048, 0)), 0.005, 0.005, 0.11, mat=1, segs=6)
    torus(bm, c + Vector((0, 0, 0.09)), (1, 0, 0), 0.022, 0.005, mat=1, nu=16, nv=6)   # alça
    cylinder(bm, c + Vector((0.02, 0.0, 0.12)), 0.004, 0.004, 0.06, mat=1, segs=6)      # corrente até o cinto
    # ampulheta luminosa dentro
    cylinder(bm, c + Vector((0, 0, 0.024)), 0.006, 0.032, 0.046, mat=2, segs=12)
    cylinder(bm, c + Vector((0, 0, -0.024)), 0.032, 0.006, 0.046, mat=2, segs=12)
    return new_object("Lumi_Lanterna", bm, [
        make_mat("vidro", (0.75, 0.88, 0.95), rough=0.05, alpha=0.3, double=True),
        make_mat("latao_lanterna", BRASS, metallic=0.95, rough=0.3),
        make_mat("areia_azul", HOURGLASS_BLUE, emission=HOURGLASS_BLUE, strength=6.0),
    ], root)


# ---------------------------------------------------------------- render de conferência
def setup_render():
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    scene.render.resolution_x = scene.render.resolution_y = 900
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("mundo")
    scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin((0.32, 0.27, 0.27)), 1)
    bg.inputs["Strength"].default_value = 1.3
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    def light(name, kind, rot, energy, color):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = color
        ob = bpy.data.objects.new(name, ld)
        ob.rotation_euler = [math.radians(a) for a in rot]
        scene.collection.objects.link(ob)

    light("sol_contraluz", "SUN", (55, 0, 150), 4.0, (1.0, 0.78, 0.5))   # pôr do sol atrás, à direita
    light("principal", "SUN", (50, 0, -25), 3.0, (1.0, 0.96, 0.9))
    light("preenchimento", "SUN", (70, 0, 40), 1.0, (0.85, 0.85, 1.0))

    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render_views(cam):
    os.makedirs(RENDER_DIR, exist_ok=True)
    target = Vector((0, 0.0, 0.58))
    views = {
        "lumi_frente_3q": (Vector((1.5, 2.6, 1.1)), 70),
        "lumi_lado": (Vector((3.2, 0.1, 0.7)), 70),
        "lumi_costas_3q": (Vector((-1.6, -2.6, 1.3)), 70),
        "lumi_topdown_jogo": (Vector((0, -2.6, 3.3)), 50),   # ~52°, como a câmera do jogo
    }
    for name, (pos, lens) in views.items():
        cam.location = pos
        cam.data.lens = lens
        cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(RENDER_DIR, name + ".png")
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- main
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("Lumi", None)
    bpy.context.scene.collection.objects.link(root)

    parts = [build_body(root), build_hat(root), build_cape(root, constellation_texture()),
             build_brooch(root), build_straps(root), build_spyglass(root), build_lantern(root)]

    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in parts:
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        print(f"  {ob.name:16s} {len(me.loop_triangles):6d} tris")
        ob.evaluated_get(dg).to_mesh_clear()
    print(f"  TOTAL            {tris:6d} tris (orçamento de herói: 15-25k)")

    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_apply=True, export_yup=True)
    print("exportado:", OUT_GLB)

    if "--render" in ARGS:
        render_views(setup_render())


main()
