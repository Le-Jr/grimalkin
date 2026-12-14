"""Gera o modelo 3D da Lumi (Mago): antropomórfica (de pé, bípede), com rig e animações.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/lumi.py             # exporta o .glb
    blender -b --python-exit-code 1 -P art/blender/lumi.py -- --render  # e renderiza vistas em art/renders/

Saída: assets/characters/lumi/lumi.glb com esqueleto e as animações idle, walk e dash.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
from lib_gatos import (Animator, Part, count_tris, export_glb, lin, make_armature, make_mat, mix,  # noqa: E402
                       paint_vertex_colors, render, setup_render, smoothstep)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_GLB = os.path.join(ROOT, "assets", "characters", "lumi", "lumi.glb")
RENDER_DIR = os.path.join(ROOT, "art", "renders")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
random.seed(7)

# ---------------------------------------------------------------- cores (sRGB)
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

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# ---------------------------------------------------------------- esqueleto
BONES = [
    ("root", (0, 0, 0), (0, 0.12, 0), None),
    ("hips", (0, 0, 0.18), (0, 0, 0.32), "root"),
    ("chest", (0, 0, 0.32), (0, 0.01, 0.53), "hips"),
    ("head", (0, 0.02, 0.53), (0, 0.04, 0.88), "chest"),
    ("tail1", (0, -0.10, 0.20), (0, -0.30, 0.15), "hips"),
    ("tail2", (0, -0.30, 0.15), (0, -0.43, 0.30), "tail1"),
    ("tail3", (0, -0.43, 0.30), (0.10, -0.42, 0.58), "tail2"),
    ("cape1", (0, -0.17, 0.52), (0, -0.21, 0.38), "chest"),
    ("cape2", (0, -0.21, 0.38), (0, -0.24, 0.24), "cape1"),
]
for side, sx in ((".R", 1), (".L", -1)):
    BONES += [
        ("thigh" + side, (sx * 0.095, 0, 0.20), (sx * 0.095, 0, 0.11), "hips"),
        ("shin" + side, (sx * 0.095, 0, 0.11), (sx * 0.095, 0.05, 0.02), "thigh" + side),
        ("upperarm" + side, (sx * 0.14, 0.03, 0.50), (sx * 0.165, 0.07, 0.42), "chest"),
        ("forearm" + side, (sx * 0.165, 0.07, 0.42), (sx * 0.15, 0.15, 0.31), "upperarm" + side),
    ]


def blend3(u, a, b, c, e1=(0.2, 0.4), e2=(0.55, 0.75)):
    wa = 1 - smoothstep(*e1, u)
    wc = smoothstep(*e2, u)
    return {a: wa, b: max(0.0, 1 - wa - wc), c: wc}


# ---------------------------------------------------------------- corpo
def fur_color(p, region):
    if region == "paw":
        return PAW
    if region == "muzzle":
        return FUR_LIGHT
    c = FUR
    if region == "torso":
        c = mix(c, FUR_LIGHT, smoothstep(0.03, 0.12, p.y))                                   # peito e barriga
        stripe = smoothstep(0.35, 0.9, math.sin(p.z * 42 + math.sin(p.x * 10) * 1.5))
        c = mix(c, FUR_STRIPE, stripe * 0.55 * smoothstep(0.0, -0.08, p.y))                  # tabby nas costas
    elif region == "head":
        c = mix(c, FUR_LIGHT, smoothstep(0.66, 0.58, p.z) * smoothstep(0.08, 0.18, p.y))
        stripe = smoothstep(0.4, 0.9, math.sin(p.x * 70))
        c = mix(c, FUR_STRIPE, stripe * 0.5 * smoothstep(0.76, 0.82, p.z) * smoothstep(0.10, 0.18, p.y))
    elif region == "cheek":
        c = mix(c, FUR_LIGHT, 0.35)
    elif region == "tail":
        c = mix(c, FUR_STRIPE, smoothstep(0.2, 0.8, math.sin((p.y - p.z) * 45)) * 0.6)
    elif region == "limb":
        c = mix(c, FUR_STRIPE, smoothstep(0.5, 0.95, math.sin(p.z * 60)) * 0.3)
    return c


EYES = [Vector((sx * 0.085, 0.198, 0.735)) for sx in (-1, 1)]


def fur_mask(co, region):
    """Comprimento relativo do pelo em camadas: nada sobre olhos/nariz/bigodes, curto no focinho."""
    if region in ("", "eye"):
        return 0.0
    m = 1.0
    if region == "muzzle":
        m = 0.3
    elif region == "paw":
        m = 0.6
    d = min((co - e).length for e in EYES)
    return m * smoothstep(0.075, 0.11, d)


def build_body(arm):
    b = Part("Lumi_Corpo")
    # materiais: 0 pelo, 1 olho, 2 brilho do olho, 3 nariz, 4 bigode
    torso_w = lambda v: {"hips": 1 - smoothstep(0.28, 0.45, v.co.z), "chest": smoothstep(0.28, 0.45, v.co.z)}  # noqa: E731
    b.tag(b.sphere((0, 0, 0.25), 1.0, (0.165, 0.15, 0.16)), torso_w, "torso")                 # quadril/barriga
    b.tag(b.sphere((0, 0.015, 0.42), 1.0, (0.145, 0.13, 0.165)), torso_w, "torso")            # peito
    b.tag(b.sphere((0, 0.04, 0.70), 0.20, segs=32, rings=20), {"head": 1}, "head")            # cabeça de filhote
    for sx in (-1, 1):
        b.tag(b.sphere((sx * 0.12, 0.12, 0.63), 1.0, (0.08, 0.07, 0.065)), {"head": 1}, "cheek")
        b.tag(b.sphere((sx * 0.042, 0.205, 0.645), 1.0, (0.062, 0.05, 0.05)), {"head": 1}, "muzzle")
    b.tag(b.sphere((0, 0.195, 0.598), 0.04), {"head": 1}, "muzzle")

    for side, sx in ((".R", 1), (".L", -1)):
        # pernas curtas de gato de pé
        b.tag(b.sphere((sx * 0.095, -0.005, 0.16), 1.0, (0.08, 0.10, 0.10)), {"thigh" + side: 1}, "limb")
        b.tag(b.cylinder_between((sx * 0.095, 0.0, 0.13), (sx * 0.095, 0.03, 0.04), 0.045, 0.04, caps=False),
              {"shin" + side: 1}, "limb")
        b.tag(b.sphere((sx * 0.095, 0.06, 0.03), 1.0, (0.06, 0.095, 0.04)), {"shin" + side: 1}, "paw")
        # braços e patas da frente (brancas, à mostra como na key art)
        arm_v = b.tube([(sx * 0.14, 0.03, 0.51), (sx * 0.165, 0.07, 0.42), (sx * 0.15, 0.13, 0.33)],
                       lambda u: 0.046 - 0.01 * u, nu=12, nv=10)
        b.tag(arm_v, lambda v, s=side: {"upperarm" + s: 1 - smoothstep(0.35, 0.6, b.u[v]),
                                        "forearm" + s: smoothstep(0.35, 0.6, b.u[v])}, "limb")
        b.tag(b.sphere((sx * 0.15, 0.155, 0.31), 1.0, (0.05, 0.06, 0.045)), {"forearm" + side: 1}, "paw")

    tail = b.tube([(0, -0.08, 0.21), (0, -0.26, 0.14), (0, -0.40, 0.22), (0.04, -0.46, 0.42), (0.10, -0.42, 0.58)],
                  lambda u: 0.045 * (1 - 0.35 * u) * math.sqrt(max(0.0, min(1.0, (1 - u) * 10))), nu=24, nv=10)
    b.tag(tail, lambda v: blend3(b.u[v], "tail1", "tail2", "tail3"), "tail")

    # olhos enormes, redondos e escuros, com brilho
    for sx in (-1, 1):
        b.tag(b.sphere((sx * 0.085, 0.198, 0.735), 1.0, (0.066, 0.045, 0.068), mat=1, segs=24, rings=16), {"head": 1}, "eye")
        b.tag(b.sphere((sx * 0.085 + 0.02, 0.238, 0.762), 0.016, mat=2, segs=10, rings=6), {"head": 1}, "eye")
        b.tag(b.sphere((sx * 0.085 - 0.02, 0.240, 0.712), 0.007, mat=2, segs=8, rings=4), {"head": 1}, "eye")
    b.tag(b.sphere((0, 0.258, 0.672), 1.0, (0.022, 0.015, 0.015), mat=3, segs=12, rings=8), {"head": 1})
    # bigodes brancos longos
    for sx in (-1, 1):
        for dz, ang in ((0.012, 8), (0.0, 0), (-0.012, -9)):
            a = math.radians(ang)
            d = Vector((sx * math.cos(a) * 0.95, 0.25, math.sin(a))).normalized()
            start = Vector((sx * 0.065, 0.235, 0.64 + dz))
            b.tag(b.cylinder_between(start, start + d * 0.24, 0.0035, 0.0008, mat=4, segs=5, caps=False), {"head": 1})

    b.on_mesh = lambda bm: paint_vertex_colors(b, fur_color)
    return b.to_object([
        make_mat("pelo", vcol=True, rough=0.85),
        make_mat("olho", EYE, rough=0.04),
        make_mat("brilho_olho", (1, 1, 1), emission=(1, 1, 1), strength=2.0),
        make_mat("nariz", NOSE, rough=0.5),
        make_mat("bigode", (1, 1, 1), rough=0.4),
    ], arm, arm, rest_uv=True, fur_mask=fur_mask)


# ---------------------------------------------------------------- acessórios
def build_hat(arm):
    """Chapéu de papel-alumínio: cone de mago amassado à mão, ponta torcida com fiapo. Cobre as orelhas."""
    from mathutils import Matrix
    p = Part("Lumi_Chapeu")
    base = Vector((0, 0.03, 0.835))
    R, H = 0.235, 0.56
    tilt = Matrix.Rotation(math.radians(-10), 4, "X")

    def f(u, v):
        a = v * math.tau + u * u * 2.5                      # torção perto da ponta
        r = R * (1 - u) ** 0.85 + 0.004
        crumple = noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, u * 9))) * 0.022 * (1 - 0.6 * u)
        q = Vector((math.cos(a) * (r + crumple), math.sin(a) * (r + crumple), H * u))
        q.x += 0.05 * smoothstep(0.55, 1.0, u) ** 1.5      # ponta dobrando
        return base + (tilt @ q)

    cone = p.surface(f, 14, 40, wrap_v=True, smooth=False)
    p.tag(p.orient_outward(cone, base + tilt @ Vector((0, 0, H * 0.3))), {"head": 1})
    p.tag(p.torus(base + Vector((0, 0, 0.012)), tilt @ Vector((0, 0, 1)), R + 0.004, 0.013, nu=40, nv=6,
                  lumpy=0.5, smooth=False), {"head": 1})
    tip = base + tilt @ Vector((0.05, 0, H))
    p.tag(p.tube([tip, tip + Vector((0.03, -0.02, 0.05)), tip + Vector((0.09, -0.01, 0.07)),
                  tip + Vector((0.13, -0.03, 0.04))], lambda u: 0.006, mat=1, nu=10, nv=5), {"head": 1})
    return p.to_object([make_mat("aluminio", FOIL, metallic=0.7, rough=0.28),
                        make_mat("barbante", TWINE, rough=0.9)], arm, arm)


def constellation_texture(w=1024, h=512):
    """Tecido roxo gasto com constelações, estrelas e círculos astrológicos dourados."""
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = (np.sin(xx * 0.045 + np.sin(yy * 0.03) * 3.0) * 0.5 + 0.5) * 0.18 + rng.random((h, w)) * 0.06
    col = np.array(PURPLE, np.float32)[None, None, :] * (0.8 + n[..., None])
    gold = np.array(GOLD, np.float32)

    def paint(mask, a=1.0):
        col[mask] = col[mask] * (1 - a) + gold * a

    def disc(cx, cy, r, a=1.0):
        paint((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r, a)

    def ring(cx, cy, r, t, a=0.9):
        paint(np.abs(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) - r) < t, a)

    def line(x0, y0, x1, y1, t=1.3, a=0.8):
        dx, dy = x1 - x0, y1 - y0
        s = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        paint(np.sqrt((xx - x0 - s * dx) ** 2 + (yy - y0 - s * dy) ** 2) < t, a)

    for cx, cy, r in ((260, 250, 120), (760, 200, 95), (540, 420, 70)):    # círculos astrológicos
        ring(cx, cy, r, 2.2)
        ring(cx, cy, r * 0.72, 1.4, 0.7)
        for k in range(12):
            ang = k * math.tau / 12
            line(cx + math.cos(ang) * r * 0.72, cy + math.sin(ang) * r * 0.72,
                 cx + math.cos(ang) * r, cy + math.sin(ang) * r, 1.0, 0.7)
    for _ in range(9):                                                      # constelações
        cx, cy = rng.uniform(40, w - 40), rng.uniform(40, h - 40)
        pts = [(cx + rng.normal(0, 55), cy + rng.normal(0, 40)) for _ in range(int(rng.integers(4, 7)))]
        for a, b in zip(pts, pts[1:]):
            line(*a, *b, 1.1, 0.75)
        for q in pts:
            disc(*q, 4.5)
    for _ in range(260):                                                    # estrelas soltas
        disc(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.8, 2.2), rng.uniform(0.5, 1.0))
    edge = np.clip(1.0 - np.minimum(yy, h - 1 - yy) / 60.0, 0, 1)[..., None]
    col = col * (1 - 0.45 * edge)                                           # bordas gastas

    img = bpy.data.images.new("capa_constelacoes", w, h, alpha=False)
    rgba = np.concatenate([np.clip(col, 0, 1), np.ones((h, w, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    img.pack()
    return img


def build_cape(arm):
    """Capa roxa estrelada caindo dos ombros pelas costas, esfarrapada, com xale amassado no pescoço."""
    p = Part("Lumi_Capa")
    nu, nv = 14, 30

    def jag(seed, x):
        return noise.noise(Vector((x * 7.0, seed, 0.3))) * 0.5 + 0.5

    def f(u, v):
        th = math.radians(62 + 236 * v)                    # das laterais da frente, passando pelas costas
        length = 0.29 + 0.09 * jag(1.0, v)                  # barra irregular
        z = 0.55 - u * length
        r = 0.165 + 0.10 * u
        wave = noise.noise(Vector((u * 4, v * 6, 1.7))) * 0.02 * u
        return Vector((r * math.sin(th) + wave, -0.01 + r * math.cos(th) - 0.03 * u, z))

    def keep(i, j):
        if i == nu - 1 and random.random() < 0.3:          # rasgos na barra
            return False
        return not ((j == 0 or j == nv - 1) and i > nu / 2 and random.random() < 0.3)

    cape_w = lambda v: blend3(p.u.get(v, 0.0), "chest", "cape1", "cape2", (0.15, 0.45), (0.6, 0.9))  # noqa: E731
    p.tag(p.surface(f, nu, nv, keep=keep, uv=True), cape_w)
    p.tag(p.torus((0, 0.02, 0.555), (0, 0.12, 1), 0.155, 0.06, nu=36, nv=12, lumpy=0.35, uv=True), {"chest": 1})

    def front(u, v):                                        # ponta de pano caindo na frente, sob o broche
        return Vector(((v - 0.5) * 0.15 * (1 - 0.4 * u), 0.20 + 0.01 * u, 0.52 - 0.13 * u - 0.035 * jag(4.0, v) * u))
    p.tag(p.surface(front, 4, 6, uv=True), {"chest": 1})
    ob = p.to_object([make_mat("capa", image=constellation_texture(), rough=0.9, double=True)], arm, arm)
    ob.modifiers.new("espessura", "SOLIDIFY").thickness = 0.008
    ob.modifiers.move(len(ob.modifiers) - 1, 0)             # espessura antes do esqueleto
    return ob


def build_brooch(arm):
    """Broche-astrolábio de bronze (esfera armilar) prendendo a capa no peito."""
    p = Part("Lumi_Broche")
    c = Vector((0, 0.245, 0.515))
    p.tag(p.sphere(c, 0.026), {"chest": 1})
    p.tag(p.torus(c, (0, 1, -0.2), 0.055, 0.007, nu=32, nv=6), {"chest": 1})
    p.tag(p.torus(c, (1, 0.3, 0.2), 0.042, 0.005, nu=28, nv=6), {"chest": 1})
    p.tag(p.torus(c, (-0.4, 0.3, 1), 0.042, 0.005, nu=28, nv=6), {"chest": 1})
    return p.to_object([make_mat("bronze", BRONZE, metallic=0.9, rough=0.35)], arm, arm)


def build_straps(arm):
    """Correias de couro cruzando o peito e cinto com fivela."""
    p = Part("Lumi_Correias")
    p.tag(p.band((0, 0, 0.31), Z, 0.152, 0.168, 0.045), {"hips": 1})                      # cinto
    for ax in ((1, 0, -1), (1, 0, 1)):                                                   # X no peito
        p.tag(p.band((0, 0.015, 0.42), ax, 0.148, 0.19, 0.032), {"chest": 1})
    p.tag(p.cylinder((0, 0.155, 0.31), 0.028, 0.028, 0.012, mat=1, segs=4,
                     rot=Vector(Y).to_track_quat("Z", "X").to_matrix().to_4x4(), smooth=False), {"hips": 1})
    return p.to_object([make_mat("couro", LEATHER, rough=0.7),
                        make_mat("fivela", BRASS, metallic=0.9, rough=0.35)], arm, arm)


def build_spyglass(arm):
    """Luneta de latão na cintura, do lado em que aparece na key art (direita dela)."""
    p = Part("Lumi_Luneta")
    axis = Vector((-0.45, 0.85, -0.27)).normalized()      # deitada na cintura, na frente, sob a pata
    start = Vector((0.19, 0.0, 0.27))
    off = 0.0
    for r, L in ((0.040, 0.11), (0.033, 0.09), (0.027, 0.075)):
        p.tag(p.cylinder_between(start + axis * off, start + axis * (off + L), r, r, segs=18), {"hips": 1})
        p.tag(p.cylinder_between(start + axis * (off + L - 0.012), start + axis * (off + L), r + 0.005, r + 0.005,
                                 mat=1, segs=18), {"hips": 1})
        off += L - 0.01
    p.tag(p.cylinder_between(start + axis * off, start + axis * (off + 0.004), 0.02, 0.02, mat=2, segs=18), {"hips": 1})
    return p.to_object([make_mat("latao", BRASS, metallic=0.95, rough=0.3),
                        make_mat("latao_escuro", BRONZE, metallic=0.9, rough=0.45),
                        make_mat("lente", (0.6, 0.75, 0.85), metallic=0.2, rough=0.05)], arm, arm)


def build_lantern(arm):
    """Lanterna-ampulheta de vidro e latão com brilho azul, pendurada no cinto (esquerda dela)."""
    p = Part("Lumi_Lanterna")
    c = Vector((-0.19, 0.05, 0.21))
    w = {"hips": 1}
    p.tag(p.cylinder(c, 0.046, 0.046, 0.11), w)                                          # vidro
    for dz in (-0.062, 0.062):
        p.tag(p.cylinder(c + Vector((0, 0, dz)), 0.052, 0.052, 0.016, mat=1), w)
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        p.tag(p.cylinder(c + Vector((math.cos(a) * 0.048, math.sin(a) * 0.048, 0)), 0.005, 0.005, 0.11, mat=1, segs=6), w)
    p.tag(p.torus(c + Vector((0, 0, 0.09)), X, 0.022, 0.005, mat=1, nu=16, nv=6), w)        # alça
    p.tag(p.cylinder_between(c + Vector((0, 0, 0.11)), (-0.17, 0.04, 0.30), 0.004, 0.004, mat=1, segs=6), w)
    p.tag(p.cylinder(c + Vector((0, 0, 0.024)), 0.006, 0.032, 0.046, mat=2, segs=12), w)  # ampulheta luminosa
    p.tag(p.cylinder(c + Vector((0, 0, -0.024)), 0.032, 0.006, 0.046, mat=2, segs=12), w)
    return p.to_object([
        make_mat("vidro", (0.75, 0.88, 0.95), rough=0.05, alpha=0.3, double=True),
        make_mat("latao_lanterna", BRASS, metallic=0.95, rough=0.3),
        make_mat("areia_azul", HOURGLASS_BLUE, emission=HOURGLASS_BLUE, strength=6.0),
    ], arm, arm)


# ---------------------------------------------------------------- animações
def tail_sway(a, t, amp=1.0, speed=1.0):
    for i, bone in enumerate(("tail1", "tail2", "tail3")):
        a.rot(bone, Z, amp * (10 + 6 * i) * math.sin(math.tau * t * speed - 0.6 * i))


def idle(a, t):
    s = math.sin(math.tau * t)
    a.rot("chest", X, -1.2 * s)                                  # respiração
    a.move("hips", (0, 0, 0.004 * s))
    a.rot("head", Y, 3 * math.sin(math.tau * t + 0.8))
    a.rot("head", X, 1.5 * math.sin(math.tau * t * 2))
    for side in (".R", ".L"):
        a.rot("upperarm" + side, X, 3 * s)
    tail_sway(a, t)
    a.rot("cape1", X, -2 - 2 * math.sin(math.tau * t + 0.5))


def walk(a, t):
    """Corrida curta de filhote (ciclo de 12 quadros); a velocidade é ajustada no Godot."""
    p = math.tau * t
    s = math.sin(p)
    a.rot("thigh.R", X, 35 * s)
    a.rot("thigh.L", X, -35 * s)
    a.rot("shin.R", X, -30 * max(0.0, math.cos(p)))
    a.rot("shin.L", X, -30 * max(0.0, -math.cos(p)))
    a.rot("upperarm.R", X, -30 * s)
    a.rot("upperarm.L", X, 30 * s)
    for side in (".R", ".L"):
        a.rot("forearm" + side, X, 25)
    a.move("hips", (0, 0, 0.018 * math.cos(2 * p)))
    a.rot("hips", Y, 4 * s)
    a.rot("chest", Z, 6 * s)
    a.rot("chest", X, -8)
    a.rot("head", X, 6)
    tail_sway(a, t, 1.2)
    a.rot("cape1", X, -15 - 5 * math.cos(2 * p))
    a.rot("cape2", X, -10 - 6 * math.cos(2 * p - 0.5))


def dash(a, t):
    p = math.tau * t
    a.rot("hips", X, -15)
    a.rot("chest", X, -25)
    a.rot("head", X, 20)
    a.rot("thigh.R", X, 40)
    a.rot("thigh.L", X, -45)
    a.rot("shin.L", X, -40)
    for side in (".R", ".L"):
        a.rot("upperarm" + side, X, -55)
        a.rot("forearm" + side, X, -10)
    a.rot("cape1", X, -50 - 6 * math.sin(2 * p))
    a.rot("cape2", X, -25 - 8 * math.sin(2 * p - 0.7))
    a.rot("tail1", X, -10)
    tail_sway(a, t, 0.4, 2)


# ---------------------------------------------------------------- main
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("Lumi", None)
    bpy.context.scene.collection.objects.link(root)
    arm = make_armature("Lumi_Rig", BONES, root)

    parts = [build_body(arm), build_hat(arm), build_cape(arm), build_brooch(arm),
             build_straps(arm), build_spyglass(arm), build_lantern(arm)]
    count_tris(parts)

    anim = Animator(arm)
    acts = {"idle": anim.action("idle", 48, idle, step=2),
            "walk": anim.action("walk", 12, walk),
            "dash": anim.action("dash", 12, dash)}
    arm.animation_data.action = acts["idle"]
    bpy.context.scene.frame_set(0)
    export_glb(OUT_GLB)

    if "--render" in ARGS:
        os.makedirs(RENDER_DIR, exist_ok=True)
        cam = setup_render()
        target = (0, 0, 0.55)
        views = {
            "lumi_frente_3q": ((1.5, 2.6, 1.1), 70),
            "lumi_lado": ((3.2, 0.1, 0.7), 70),
            "lumi_costas_3q": ((-1.6, -2.6, 1.3), 70),
            "lumi_topdown_jogo": ((0, -2.6, 3.3), 50),
        }
        for name, (pos, lens) in views.items():
            render(cam, os.path.join(RENDER_DIR, name + ".png"), pos, target, lens)
        for act, frame in (("walk", 3), ("dash", 3)):
            arm.animation_data.action = acts[act]
            bpy.context.scene.frame_set(frame)
            render(cam, os.path.join(RENDER_DIR, f"lumi_anim_{act}.png"), (2.2, 2.2, 1.0), target, 60)


main()
