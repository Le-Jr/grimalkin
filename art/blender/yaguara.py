"""Gera o modelo 3D do Yaguara (Paladino berserker): antropomórfico (de pé), com rig e animações.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/yaguara.py -- --render

Ícones: coroa/elmo de espinhos de ferro, armadura escura de couro e metal (rebites, fivelas, correntes),
broche de crânio de animal, espadão nas costas com fita vermelho-ferrugem. Pelo longo e espetado,
expressão carrancuda, olhos estreitos esverdeados-âmbar. É o mais alto do grupo.
"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from gato_base import Gato, image_from_array  # noqa: E402
from lib_gatos import Part, frame, make_mat  # noqa: E402

IRON = (0.20, 0.19, 0.19)
PLATE = (0.17, 0.16, 0.16)
LEATHER_DARK = (0.21, 0.14, 0.10)
BONE = (0.88, 0.84, 0.74)
RUST_RED = (0.55, 0.19, 0.12)
SCARF = (0.17, 0.13, 0.14)
BLADE = (0.55, 0.56, 0.58)

G = Gato("Yaguara", s=1.18, w=1.12, hs=0.95, limb=1.2, olhos="estreitos", tufos=24, juba=36, listras=0.3, cores={
    "base": (0.93, 0.80, 0.60),    # creme/ruivo claro, bem peludo
    "claro": (0.98, 0.92, 0.80),
    "listra": (0.85, 0.66, 0.45),
    "pata": (0.98, 0.92, 0.80),    # patas grandes e claras
})
rnd = random.Random(31)
P, H = G.P, G.H
s = G.s


def scarf_texture(w=512, h=256):
    rng = np.random.default_rng(8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    streak = (np.sin(xx * 0.09 + np.sin(yy * 0.05) * 2) * 0.5 + 0.5) * 0.25
    col = np.array(SCARF, np.float32)[None, None, :] * (0.8 + streak[..., None] + rng.random((h, w, 1)) * 0.15)
    return image_from_array("cachecol", col)


def build_crown(arm):
    """Coroa de espinhos: faixa de ferro escuro cravejada de espinhos irregulares, sobre o pelo arrepiado."""
    p = Part("Yaguara_Coroa")
    c = H(0, -0.01, 0.10)
    axis = Vector((0, 0.1, 1)).normalized()
    R = 0.178 * s * G.hs
    p.tag(p.torus(c, axis, R, 0.022 * s, nu=40, nv=8, lumpy=0.4, smooth=False), {"head": 1})
    x, y, _ = frame(axis)
    for k in range(17):
        a = k * math.tau / 17 + rnd.uniform(-0.1, 0.1)
        radial = x * math.cos(a) + y * math.sin(a)
        base = c + radial * R
        d = (radial * rnd.uniform(0.4, 0.9) + axis * rnd.uniform(0.6, 1.0)).normalized()
        L = rnd.uniform(0.05, 0.11) * s
        p.tag(p.cylinder_between(base, base + d * L, 0.017 * s, 0.002, segs=6, smooth=False), {"head": 1})
    return p.to_object([make_mat("ferro", IRON, metallic=0.75, rough=0.5)], arm, arm)


def build_armor(arm):
    """Armadura escura: placas sobrepostas no peito, ombreiras, cintos, rebites, fivelas e correntes."""
    p = Part("Yaguara_Armadura")
    c = P(0, 0.015, 0.42)
    rx, ry, rz = 0.145 * G.w * s, 0.13 * s, 0.165 * s
    rivets = []
    for e0, e1, k in ((-38, 0, 1.15), (-6, 30, 1.13), (24, 62, 1.11)):           # placas sobrepostas
        def plate(u, v, e0=e0, e1=e1, k=k):
            e = math.radians(e0 + (e1 - e0) * u)
            th = math.radians(-78 + 156 * v)
            return c + Vector((rx * math.cos(e) * math.sin(th), ry * math.cos(e) * math.cos(th), rz * math.sin(e))) * k
        p.tag(p.surface(plate, 4, 16), {"chest": 1})
        for j in range(1, 8):
            rivets.append(plate(0.08, j / 8) * 1.0 + Vector((0, 0.004, 0)))
    for sx in (-1, 1):                                                            # ombreiras em camadas
        side = ".R" if sx > 0 else ".L"
        for i, (dz, sc) in enumerate(((0.0, 1.0), (-0.035, 1.12), (-0.07, 1.22))):
            ctr = P(sx * 0.165, 0.01, 0.52 + dz)
            p.tag(p.sphere(ctr, 1.0, (0.075 * sc * s, 0.085 * sc * s, 0.045 * s), segs=16, rings=8),
                  {"chest": 0.5, "upperarm" + side: 0.5})
            rivets.append(ctr + Vector((sx * 0.06 * sc, 0.03, 0.02)) * s)
    for pos in rivets:
        p.tag(p.sphere(pos, 0.008 * s, mat=1, segs=6, rings=4), {"chest": 1})
    # cintos de couro: cintura e diagonal sobre o peito
    p.tag(p.band(P(0, 0, 0.31), (0, 0, 1), 0.16 * s, 0.18 * G.w * s, 0.055 * s, mat=2), {"hips": 1})
    p.tag(p.band(P(0, 0.015, 0.42), (1, 0, -1), 0.17 * s, 0.22 * s, 0.04 * s, mat=2), {"chest": 1})
    p.tag(p.box(P(0, 0.165, 0.31), (0.05 * s, 0.012 * s, 0.045 * s), mat=1), {"hips": 1})     # fivela
    p.tag(p.box(P(0.11, 0.13, 0.48), (0.035 * s, 0.012 * s, 0.03 * s), mat=1), {"chest": 1})
    # corrente pendurada na frente do cinto
    a, b = P(-0.12, 0.165, 0.29), P(0.09, 0.17, 0.285)
    for i in range(10):
        t = i / 9
        pos = a.lerp(b, t) - Vector((0, 0, 0.05 * s * math.sin(math.pi * t)))
        axis = (b - a).normalized().cross(Vector((0, 0, 1))) if i % 2 else Vector((0, 0, 1))
        p.tag(p.torus(pos, axis, 0.011 * s, 0.003 * s, mat=1, nu=10, nv=4), {"hips": 1})
    return p.to_object([make_mat("metal_escuro", PLATE, metallic=0.55, rough=0.55),
                        make_mat("rebite", (0.45, 0.42, 0.38), metallic=0.85, rough=0.4),
                        make_mat("pano_couro_escuro", LEATHER_DARK, rough=0.8)], arm, arm)


def build_skull(arm):
    """Broche de crânio de animal, ósseo/claro, no centro do peito."""
    p = Part("Yaguara_Cranio")
    c = P(0, 0.175, 0.45)
    w = {"chest": 1}
    p.tag(p.sphere(c, 1.0, (0.045 * s, 0.035 * s, 0.04 * s)), w)
    p.tag(p.sphere(c + Vector((0, 0.035, -0.03)) * s, 1.0, (0.026 * s, 0.035 * s, 0.022 * s)), w)
    for sx in (-1, 1):
        p.tag(p.sphere(c + Vector((sx * 0.019, 0.03, 0.006)) * s, 0.011 * s, mat=1, segs=10, rings=6), w)
        p.tag(p.tube([c + Vector((sx * 0.035, 0, 0.02)) * s, c + Vector((sx * 0.065, 0.0, 0.03)) * s,
                      c + Vector((sx * 0.08, 0.01, 0.065)) * s], lambda u: 0.01 * s * (1 - 0.85 * u), nu=8, nv=6), w)
    return p.to_object([make_mat("osso", BONE, rough=0.7), make_mat("osso_buraco", (0.06, 0.05, 0.05), rough=0.9)], arm, arm)


def build_scarf(arm):
    """Cachecol/capa escura esfarrapada sobre os ombros."""
    p = Part("Yaguara_Cachecol")
    G.shawl(p, R=0.16, r=0.07, z=0.565, lumpy=0.45)
    G.cape(p, th0=72, th1=288, top=0.57, length=0.22, jag=0.13, r0=0.20, r1=0.07, holes=0.4, seed=3.0)
    ob = p.to_object([make_mat("pano_cachecol", image=scarf_texture(), rough=0.9, double=True)], arm, arm)
    ob.modifiers.new("espessura", "SOLIDIFY").thickness = 0.008
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def build_flask(arm):
    """Pequeno frasco pendurado no cinto por corrente."""
    p = Part("Yaguara_Frasco")
    c = P(-0.205, 0.03, 0.22)
    w = {"hips": 1}
    p.tag(p.cylinder(c, 0.028 * s, 0.03 * s, 0.06 * s, segs=12), w)
    p.tag(p.cylinder(c + Vector((0, 0, 0.042)) * s, 0.012 * s, 0.012 * s, 0.025 * s, segs=10), w)
    p.tag(p.cylinder(c + Vector((0, 0, 0.06)) * s, 0.014 * s, 0.012 * s, 0.014 * s, mat=1, segs=10), w)
    for i in range(4):
        pos = c + Vector((0.005 * i, 0, 0.075 + 0.016 * i)) * s
        p.tag(p.torus(pos, (1, 0, 0) if i % 2 else (0, 1, 0), 0.008 * s, 0.0025 * s, mat=2, nu=8, nv=4), w)
    return p.to_object([make_mat("frasco", (0.6, 0.22, 0.12), rough=0.1, emission=(1.0, 0.45, 0.15), strength=0.8, alpha=0.75),
                        make_mat("rolha", (0.45, 0.32, 0.2), rough=0.9),
                        make_mat("corrente", IRON, metallic=0.8, rough=0.45)], arm, arm)


def build_sword(arm):
    """Espadão nas costas: o cabo aparece sobre o ombro direito, com uma fita vermelho-ferrugem rasgada."""
    p = Part("Yaguara_Espadao")
    a, b = P(-0.15, -0.27, 0.05), P(0.13, -0.27, 0.66)
    d = (b - a).normalized()
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    w = {"chest": 1}
    p.tag(p.box((a + b) / 2, (0.075 * s, 0.014 * s, (b - a).length), mat=0, rot=rot), w)              # lâmina
    p.tag(p.box(b, (0.17 * s, 0.03 * s, 0.03 * s), mat=1, rot=rot), w)                                  # guarda
    grip_end = b + d * 0.14 * s
    p.tag(p.cylinder_between(b, grip_end, 0.018 * s, 0.018 * s, mat=2, segs=10), w)                     # empunhadura
    for i in range(1, 4):
        p.tag(p.torus(b.lerp(grip_end, i / 4), d, 0.019 * s, 0.004 * s, mat=2, nu=10, nv=4), w)
    p.tag(p.sphere(grip_end + d * 0.02 * s, 0.028 * s, mat=1, segs=12, rings=8), w)                      # pomo
    # fita rasgada amarrada abaixo da guarda, tremulando
    start = b + d * 0.02 * s
    for k, off in enumerate((-0.02, 0.025)):
        def ribbon(u, v, off=off, k=k):
            sway = 0.05 * s * math.sin(u * 5 + k)
            return start + Vector((off * s + (v - 0.5) * 0.035 * s + sway, -0.03 * s * u - 0.02 * s,
                                   -0.30 * s * u * (0.8 + 0.2 * k)))
        p.tag(p.surface(ribbon, 8, 1, mat=3, uv=True,
                        keep=lambda i, j: not (i == 7 and rnd.random() < 0.5)),
              lambda v: {"chest": 1 - p.u.get(v, 0), "cape1": p.u.get(v, 0)})
    return p.to_object([make_mat("lamina", BLADE, metallic=0.9, rough=0.35),
                        make_mat("metal_guarda", IRON, metallic=0.8, rough=0.45),
                        make_mat("pano_empunhadura", (0.07, 0.06, 0.06), rough=0.8),
                        make_mat("pano_fita", RUST_RED, rough=0.9, double=True)], arm, arm)


def main():
    arm = G.start()
    parts = [G.build_body(iris=(0.60, 0.60, 0.22)), build_crown(arm), build_armor(arm), build_skull(arm),
             build_scarf(arm), build_flask(arm), build_sword(arm)]
    G.finalizar(parts)


main()
