"""Gera o modelo 3D do Kage (Samurai): antropomórfico (de pé), com rig e animações.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/kage.py -- --render

Ícones: pelagem frajola (preto/cinza-escuro, peito, focinho e queixo brancos), orelhas eretas,
olhos esverdeados e altivos, manto/haori preto com reflexos roxos, muito rasgado, com bordados de
nuvens em cinza, e katana com empunhadura em losangos preto e branco, tsuba escura e bainha preta.
"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from gato_base import RABO_BAIXO, Gato, image_from_array  # noqa: E402
from lib_gatos import Part, frame, make_mat  # noqa: E402

CLOAK = (0.10, 0.08, 0.12)        # preto com reflexo roxo
CLOUD = (0.42, 0.41, 0.45)        # bordado cinza
SAYA = (0.04, 0.04, 0.05)
TSUBA = (0.13, 0.12, 0.12)

G = Gato("Kage", s=1.08, w=0.88, hs=0.9, limb=0.9, olhos="altivos", orelhas=True, smoking=True, listras=0.0,
         rabo=RABO_BAIXO, cores={
    "base": (0.13, 0.13, 0.15),    # preto / cinza-escuro
    "claro": (0.97, 0.97, 0.95),   # peito, focinho e queixo brancos
    "pata": (0.16, 0.16, 0.18),
    "orelha": (0.55, 0.38, 0.40),
    "nariz": (0.35, 0.25, 0.27),
})
rnd = random.Random(41)
P, s = G.P, G.s


def cloak_texture(w=1024, h=512):
    """Tecido preto-arroxeado com nuvens japonesas bordadas (espirais e arcos) em cinza."""
    rng = np.random.default_rng(13)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sheen = (np.sin(xx * 0.02 + np.sin(yy * 0.04) * 2.5) * 0.5 + 0.5)
    col = np.array(CLOAK, np.float32)[None, None, :] * (0.75 + 0.5 * sheen[..., None])
    col[..., 2] += 0.03 * sheen                                  # reflexo roxo
    cloud = np.array(CLOUD, np.float32)

    def stamp(px, py, r=2.6, a=0.75):
        x0, x1 = int(max(px - 3, 0)), int(min(px + 4, w))
        y0, y1 = int(max(py - 3, 0)), int(min(py + 4, h))
        sub = (slice(y0, y1), slice(x0, x1))
        d = (xx[sub] - px) ** 2 + (yy[sub] - py) ** 2
        m = d <= r * r
        col[sub][m] = col[sub][m] * (1 - a) + cloud * a

    def spiral(cx, cy, R, turns=1.6, flip=1):
        n = int(R * turns * 6)
        for i in range(n):
            t = i / n
            ang = flip * t * turns * math.tau
            r = R * (1 - t * 0.85)
            stamp(cx + math.cos(ang) * r, cy + math.sin(ang) * r)

    for _ in range(7):                                           # nuvens: arcos com pontas em espiral
        cx, cy, R = rng.uniform(120, w - 120), rng.uniform(90, h - 90), rng.uniform(26, 38)
        for k in range(3):
            ax = cx + (k - 1) * R * 1.6
            for i in range(40):
                ang = math.pi * i / 39
                stamp(ax + math.cos(ang) * R, cy - math.sin(ang) * R * 0.9)
        spiral(cx - R * 2.6, cy, R * 0.8, flip=-1)
        spiral(cx + R * 2.6, cy, R * 0.8)
        for i in range(int(R * 6)):                              # base da nuvem
            stamp(cx - R * 2.6 + i * (R * 5.2) / (R * 6), cy + 2)
    edge = np.clip(1.0 - np.minimum(yy, h - 1 - yy) / 50.0, 0, 1)[..., None]
    col = col * (1 - 0.4 * edge) + rng.random((h, w, 1)).astype(np.float32) * 0.02
    # Desenhado com x = volta do manto; a UV do manto tem x = comprimento (de cima para baixo): transpõe.
    return image_from_array("manto_nuvens", np.ascontiguousarray(col.transpose(1, 0, 2)))


def build_cloak(arm):
    """Manto/haori preto grande, muito rasgado nas bordas, esvoaçando como fumaça."""
    p = Part("Kage_Manto")
    G.shawl(p, R=0.15, r=0.05, z=0.55, lumpy=0.3)
    G.cape(p, th0=52, th1=308, top=0.565, length=0.40, jag=0.10, r0=0.165, r1=0.17, back=0.12, nu=18, nv=44,
           holes=0.4, strips=0.06, seed=5.0, wave=0.05)
    ob = p.to_object([make_mat("pano_manto", image=cloak_texture(), rough=0.9, double=True)], arm, arm)
    ob.modifiers.new("espessura", "SOLIDIFY").thickness = 0.008
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def tsuka_texture(w=256, h=64):
    """Amarração em losangos preto e branco (tsuka-ito)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx / w * 8) % 1.0 - 0.5
    v = (yy / h * 2) % 1.0 - 0.5
    diamond = (np.abs(u) + np.abs(v)) < 0.32
    col = np.where(diamond[..., None], np.array((0.92, 0.92, 0.9), np.float32), np.array((0.05, 0.05, 0.05), np.float32))
    return image_from_array("tsuka_ito", col.astype(np.float32))


def build_katana(arm):
    """Katana na cintura: cabo para a frente e para cima, bainha preta indo para trás."""
    p = Part("Kage_Katana")
    w = {"hips": 1}
    mouth = P(-0.17, 0.10, 0.31)
    fwd = Vector((0.18, 0.80, 0.42)).normalized()
    back = Vector((-0.05, -0.90, -0.35)).normalized()
    p.tag(p.cylinder_between(mouth, mouth + back * 0.62 * s, 0.021 * s, 0.017 * s, mat=0, segs=10), w)   # saya
    x, y, _ = frame(fwd)
    p.tag(p.cylinder_between(mouth - fwd * 0.004 * s, mouth + fwd * 0.008 * s, 0.038 * s, 0.038 * s, mat=1, segs=16),
          w)                                                                                            # tsuba
    L, r = 0.2 * s, 0.017 * s

    def grip(u, v):
        a = v * math.tau
        return mouth + fwd * (0.008 * s + u * L) + (x * math.cos(a) + y * math.sin(a)) * r * (1 - 0.1 * u)
    p.tag(p.surface(grip, 6, 10, wrap_v=True, mat=2, uv=True), w)                                       # tsuka-ito
    end = mouth + fwd * (0.008 * s + L)
    p.tag(p.cylinder_between(end, end + fwd * 0.012 * s, 0.018 * s, 0.015 * s, mat=1, segs=10), w)      # kashira
    return p.to_object([make_mat("saya", SAYA, rough=0.2),
                        make_mat("tsuba", TSUBA, metallic=0.6, rough=0.45),
                        make_mat("pano_tsuka", image=tsuka_texture(), rough=0.8)], arm, arm)


def main():
    arm = G.start(capa_longa=True)
    parts = [G.build_body(iris=(0.42, 0.62, 0.30)), build_cloak(arm), build_katana(arm)]
    G.finalizar(parts)


main()
