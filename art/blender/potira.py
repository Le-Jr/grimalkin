"""Gera o modelo 3D da Potira (Curandeira): antropomórfica (de pé), com rig e animações.

Fonte da verdade: docs/02-personagens.md e docs/referencias/key-art-os-quatro-gatos.png.
Rodar (da raiz do repositório):
    blender -b --python-exit-code 1 -P art/blender/potira.py -- --render

Ícones: olhos sempre fechados, capuz e manto de folhas verdes gigantes (nervuras, orvalho,
bordas secas), cipó com florzinhas brancas de cinco pétalas e miolo amarelo, orbe âmbar com broto.
"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
from gato_base import Gato, image_from_array  # noqa: E402
from lib_gatos import Part, frame, make_mat, smoothstep  # noqa: E402

LEAF = (0.36, 0.56, 0.20)
LEAF_LIGHT = (0.50, 0.70, 0.27)
VEIN = (0.74, 0.82, 0.46)
DRY = (0.58, 0.47, 0.22)
VINE = (0.40, 0.27, 0.15)
PETAL = (0.97, 0.96, 0.92)
FLOWER_CORE = (0.98, 0.80, 0.18)
AMBER = (0.98, 0.66, 0.18)
SPROUT = (0.55, 0.95, 0.40)

G = Gato("Potira", s=0.97, w=1.1, hs=1.05, olhos="fechados", listras=0.65, cores={
    "base": (0.93, 0.55, 0.22),    # laranja/ruivo vivo
    "claro": (0.98, 0.84, 0.66),
    "listra": (0.76, 0.36, 0.12),  # tabby com listras visíveis na testa
    "pata": (0.97, 0.78, 0.58),
})
rnd = random.Random(21)


def leaf_texture(w=1024, h=512):
    """Folha: x = comprimento (base -> ponta), y = largura. Nervura central, nervuras laterais, borda seca."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (yy / (h - 1) - 0.5) * 2                       # -1..1 na largura
    u = xx / (w - 1)                                   # 0..1 no comprimento
    rng = np.random.default_rng(5)
    grain = rng.random((h, w)).astype(np.float32) * 0.06
    col = (np.array(LEAF, np.float32) * (1 - np.abs(v))[..., None] ** 0.3
           + np.array(LEAF_LIGHT, np.float32) * (1 - (1 - np.abs(v)) ** 0.3)[..., None] * 0.0)
    col = col * (0.9 + 0.2 * (1 - np.abs(v)))[..., None] + grain[..., None]
    vein = np.array(VEIN, np.float32)
    mid = np.abs(v) < 0.018 * (1.2 - u)                # nervura central afinando
    col[mid] = vein
    for k in range(1, 12):                             # nervuras laterais em direção à ponta
        x0 = k / 12.0
        side = np.abs(v)
        line = np.abs(u - (x0 + side * 0.22)) < 0.004 * (1.3 - side)
        col[line & (side < 0.9)] = col[line & (side < 0.9)] * 0.4 + vein * 0.6
    edge = noise_edge(u, v)
    col = col * (1 - edge[..., None]) + np.array(DRY, np.float32) * edge[..., None]
    for _ in range(40):                                # gotinhas de orvalho
        cx, cy, r = rng.uniform(0, w), rng.uniform(h * 0.15, h * 0.85), rng.uniform(2, 5)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        col[d < r] = col[d < r] * 0.5 + 0.5 * np.array((0.85, 0.95, 0.85), np.float32)
        col[d < r * 0.35] = 1.0
    return image_from_array("folha", col)


def noise_edge(u, v):
    wobble = (np.sin(u * 50) * 0.04 + np.sin(u * 13 + 1) * 0.05)
    return np.clip((np.abs(v) - 0.8 - wobble) / 0.12, 0, 1)


def leaf_shape(u):
    """Largura relativa: estreita no talo, larga no meio, pontuda na ponta."""
    return math.sin(math.pi * (0.06 + 0.94 * u)) ** 0.7 * (1 - 0.25 * u)


def mantle_leaf(p, angle, top, length, width, r_top, r_bot, weights, dew):
    s = G.s

    def f(u, v):
        z = top - u * length
        a = v * 2 - 1
        r = r_top + (r_bot - r_top) * u ** 0.8 + 0.012 * a * a - 0.006 * (1 - abs(a))
        r += noise.noise(Vector((u * 3, angle, 0.5))) * 0.012
        hw = width * leaf_shape(u) / r
        th = math.radians(angle) + a * hw
        return Vector((r * math.sin(th) * G.w, r * math.cos(th), z)) * s

    def keep(i, j):
        return not ((j == 0 or j == 7) and rnd.random() < 0.25)

    verts = p.tag(p.surface(f, 12, 8, keep=keep, uv=True), weights)
    for _ in range(dew):
        u, v = rnd.uniform(0.2, 0.8), rnd.uniform(0.25, 0.75)
        c = f(u, v)
        out = Vector((c.x, c.y, 0)).normalized() * 0.007 * s
        dew_drops.append((c + out, weights if not callable(weights) else {"chest": 1}))
    return verts


dew_drops = []


def build_leaves(arm):
    p = Part("Potira_Folhas")
    s = G.s
    # capuz: uma folha grande envolvendo a cabeça, aberta na frente, com ponta alta caindo para trás
    hc, hr = G.head_c, G.head_r * 1.14

    def hood(u, v):
        el = math.radians(90 - 128 * u)
        th = math.radians(38 + 284 * v)
        r = hr * (1 + 0.04 * noise.noise(Vector((u * 3, v * 5, 2.0))))
        q = Vector((math.cos(el) * math.sin(th), math.cos(el) * math.cos(th), math.sin(el))) * r
        tip = (1 - u) ** 4
        q += Vector((0, -0.08, 0.22)) * tip * s + Vector((0, 0, 0)) 
        edge = abs(v - 0.5) * 2
        q += Vector((q.x, q.y, 0)).normalized() * 0.015 * s * edge ** 6   # borda dobrada para fora
        return hc + q

    p.tag(p.surface(hood, 16, 28, uv=True), {"head": 1})
    # manto: folhas sobrepostas em volta do corpo (frente fechada: ela está "enrolada")
    for ang, top, L, wd, layer in ((180, 0.56, 0.40, 0.13, 0), (125, 0.56, 0.40, 0.13, 0), (235, 0.56, 0.40, 0.13, 0),
                                   (75, 0.55, 0.42, 0.12, 0), (285, 0.55, 0.42, 0.12, 0), (25, 0.54, 0.43, 0.11, 0),
                                   (335, 0.54, 0.43, 0.11, 0), (150, 0.40, 0.32, 0.12, 1), (210, 0.40, 0.32, 0.12, 1),
                                   (0, 0.44, 0.34, 0.10, 1)):
        back = 110 < ang < 250
        if back:
            wfn = lambda v: _cape_w(p, v)  # noqa: E731
        else:
            wfn = lambda v: {"chest": 1 - smoothstep(0.25 * s, 0.45 * s, -v.co.z + 0.7 * s), "hips": smoothstep(0.25 * s, 0.45 * s, -v.co.z + 0.7 * s)}  # noqa: E731
        mantle_leaf(p, ang, top, L, wd, 0.17 + 0.012 * layer, 0.29 + 0.015 * layer, wfn, dew=2)
    ob = p.to_object([make_mat("pano_folha", image=leaf_texture(), rough=0.6, double=True)], arm, arm)
    ob.modifiers.new("espessura", "SOLIDIFY").thickness = 0.006
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def _cape_w(p, v):
    u = p.u.get(v, 0.0)
    return {"chest": 1 - smoothstep(0.2, 0.5, u), "cape1": smoothstep(0.2, 0.5, u) * (1 - smoothstep(0.6, 0.9, u)),
            "cape2": smoothstep(0.6, 0.9, u)}


def build_vine_and_flowers(arm):
    p = Part("Potira_Cipo")
    s = G.s
    # cipó em espiral amarrando o manto
    pts = []
    for k in range(40):
        t = k / 39
        a = math.radians(-30 + 560 * t)
        z = 0.50 - 0.26 * t
        r = 0.17 + (0.29 - 0.17) * ((0.55 - z) / 0.42) ** 0.8 + 0.006
        pts.append(Vector((r * math.sin(a) * G.w, r * math.cos(a), z)) * s)
    w_fn = lambda v: {"chest": smoothstep(0.30 * s, 0.45 * s, v.co.z), "hips": 1 - smoothstep(0.30 * s, 0.45 * s, v.co.z)}  # noqa: E731
    p.tag(p.tube(pts, lambda u: 0.009 * s, nu=60, nv=6), w_fn)
    # cordão do orbe, do pescoço até o peito
    orb_c = Vector((0, 0.24, 0.40)) * s
    p.tag(p.tube([Vector((-0.09, 0.15, 0.55)) * s, Vector((-0.05, 0.24, 0.48)) * s, orb_c + Vector((0, 0.01, 0.06)) * s,
                  Vector((0.05, 0.24, 0.48)) * s, Vector((0.09, 0.15, 0.55)) * s], lambda u: 0.006 * s, nu=30, nv=6),
          {"chest": 1})
    # florzinhas brancas de cinco pétalas e miolo amarelo
    for k in (3, 8, 13, 17, 22, 27, 31, 36):
        c = pts[k]
        n = Vector((c.x, c.y, 0)).normalized()
        x, y, _ = frame(n)
        sc = 0.9 + 0.3 * rnd.random()
        for i in range(5):
            a = i * math.tau / 5 + rnd.random()
            d = x * math.cos(a) + y * math.sin(a)
            side = n.cross(d)
            rot = Matrix((d, side, n)).transposed().to_4x4()
            p.tag(p.sphere(c + n * 0.006 * s + d * 0.016 * s * sc, 1.0, (0.016 * s * sc, 0.009 * s * sc, 0.004 * s),
                           mat=1, segs=8, rings=4, rot=rot), w_fn)
        p.tag(p.sphere(c + n * 0.009 * s, 0.007 * s * sc, mat=2, segs=8, rings=6), w_fn)
    # gotas de orvalho sobre as folhas
    for pos, w in dew_drops:
        p.tag(p.sphere(pos, 0.008 * s, mat=3, segs=6, rings=4), {"chest": 1})
    return p.to_object([make_mat("pano_cipo", VINE, rough=0.9),
                        make_mat("petala", PETAL, rough=0.6),
                        make_mat("miolo", FLOWER_CORE, rough=0.6),
                        make_mat("orvalho", (0.85, 0.95, 1.0), rough=0.02, alpha=0.45)], arm, arm)


def build_orb(arm):
    """Orbe âmbar: vidro redondo dourado brilhante com um pequeno broto luminoso dentro."""
    p = Part("Potira_Orbe")
    s = G.s
    c = Vector((0, 0.27, 0.40)) * s
    p.tag(p.sphere(c, 0.05 * s, segs=24, rings=16), {"chest": 1})
    p.tag(p.cylinder(c + Vector((0, 0, 0.052)) * s, 0.014 * s, 0.012 * s, 0.014 * s, mat=2, segs=10), {"chest": 1})
    p.tag(p.cylinder_between(c - Vector((0, 0, 0.03)) * s, c + Vector((0, 0, 0.0)) * s, 0.003 * s, 0.002 * s, mat=1, segs=6),
          {"chest": 1})
    for sx in (-1, 1):
        rot = Matrix.Rotation(math.radians(sx * 50), 4, "Y")
        p.tag(p.sphere(c + Vector((sx * 0.012, 0, 0.008)) * s, 1.0, (0.014 * s, 0.006 * s, 0.006 * s), mat=1, rot=rot,
                       segs=10, rings=6), {"chest": 1})
    return p.to_object([make_mat("ambar", AMBER, rough=0.05, emission=AMBER, strength=1.2, alpha=0.55),
                        make_mat("broto", SPROUT, emission=SPROUT, strength=4.0),
                        make_mat("pano_cipo_orbe", VINE, rough=0.9)], arm, arm)


def main():
    arm = G.start()
    parts = [G.build_body(iris=(0.25, 0.12, 0.06)), build_leaves(arm), build_vine_and_flowers(arm), build_orb(arm)]
    G.finalizar(parts)


main()
