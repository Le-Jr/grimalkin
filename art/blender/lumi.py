"""Gera o modelo 3D da Lumi (Mago): antropomórfica (de pé), com rig e animações.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/lumi.py             # exporta o .glb
    blender -b --python-exit-code 1 -P art/blender/lumi.py -- --render  # e renderiza vistas em art/renders/

Saída: assets/characters/lumi/lumi.glb. Corpo, esqueleto e animações vêm de gato_base.py.
"""
import math
import os
import sys

import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
from gato_base import X, Y, Z, Gato, image_from_array  # noqa: E402
from lib_gatos import Part, make_mat, smoothstep  # noqa: E402

PURPLE = (0.22, 0.10, 0.34)
GOLD = (0.95, 0.76, 0.36)
BRONZE = (0.72, 0.48, 0.24)
BRASS = (0.80, 0.62, 0.30)
LEATHER = (0.36, 0.22, 0.13)
TWINE = (0.78, 0.68, 0.50)
FOIL = (0.86, 0.87, 0.90)
HOURGLASS_BLUE = (0.35, 0.75, 1.0)

G = Gato("Lumi", olhos="redondos", cores={
    "base": (0.96, 0.84, 0.66),    # creme / ruivo bem claro
    "claro": (0.99, 0.94, 0.84),   # focinho, peito, barriga
    "listra": (0.88, 0.66, 0.44),  # tabby suave
    "pata": (1.0, 0.97, 0.92),     # patas brancas/creme
})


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
                        make_mat("pano_barbante", TWINE, rough=0.9)], arm, arm)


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

    return image_from_array("capa_constelacoes", col)


def build_cape(arm):
    """Capa roxa estrelada caindo dos ombros pelas costas, esfarrapada, com xale amassado no pescoço."""
    p = Part("Lumi_Capa")
    G.cape(p)
    G.shawl(p)

    def front(u, v):                                        # ponta de pano caindo na frente, sob o broche
        jag = noise.noise(Vector((v * 7.0, 4.0, 0.3))) * 0.5 + 0.5
        return Vector(((v - 0.5) * 0.15 * (1 - 0.4 * u), 0.20 + 0.01 * u, 0.52 - 0.13 * u - 0.035 * jag * u))
    p.tag(p.surface(front, 4, 6, uv=True), {"chest": 1})
    ob = p.to_object([make_mat("pano_capa", image=constellation_texture(), rough=0.9, double=True)], arm, arm)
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
    return p.to_object([make_mat("pano_couro", LEATHER, rough=0.7),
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


def main():
    arm = G.start()
    parts = [G.build_body(), build_hat(arm), build_cape(arm), build_brooch(arm),
             build_straps(arm), build_spyglass(arm), build_lantern(arm)]
    G.finalizar(parts)


main()
