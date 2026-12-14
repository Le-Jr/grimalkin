"""Base comum dos quatro gatos antropomórficos (de pé, bípedes).

Cada gato (lumi.py, potira.py, yaguara.py, kage.py) cria um `Gato` com suas proporções,
cores e tipo de olho, constrói os acessórios e chama `finalizar()`.

Medidas de referência = Lumi (s = 1). `s` escala a altura, `w` a largura do corpo,
`hs` o tamanho da cabeça. Coordenadas "de Lumi" passam por `P()` (corpo) e `H()` (cabeça).
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(__file__))
from lib_gatos import (Animator, Part, count_tris, export_glb, make_armature, make_mat, mix,  # noqa: E402
                       paint_vertex_colors, render, setup_render, smoothstep)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RENDER_DIR = os.path.join(ROOT, "art", "renders")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
HEAD_R = 0.20                       # raio da cabeça da Lumi
HEAD_C = Vector((0, 0.04, 0.70))    # centro da cabeça da Lumi
RABO_ALTO = [(0, -0.08, 0.21), (0, -0.26, 0.14), (0, -0.40, 0.22), (0.04, -0.46, 0.42), (0.10, -0.42, 0.58)]
RABO_BAIXO = [(0, -0.08, 0.21), (0, -0.22, 0.13), (0, -0.33, 0.09), (0.04, -0.42, 0.08), (0.10, -0.48, 0.11)]


def blend3(u, a, b, c, e1=(0.2, 0.4), e2=(0.55, 0.75)):
    wa = 1 - smoothstep(*e1, u)
    wc = smoothstep(*e2, u)
    return {a: wa, b: max(0.0, 1 - wa - wc), c: wc}


def image_from_array(name, rgb):
    """Array numpy (h, w, 3) em sRGB 0..1 -> imagem empacotada no .blend/.glb."""
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    img.pack()
    return img


class Gato:
    def __init__(self, name, s=1.0, w=1.0, hs=1.0, limb=1.0, cores=None, olhos="redondos",
                 orelhas=False, tufos=0, juba=0, smoking=False, listras=0.55, rabo=None, seed=7):
        self.name, self.s, self.w, self.hs, self.limb = name, s, w, hs, limb
        self.cores = cores
        self.olhos = olhos
        self.orelhas = orelhas
        self.tufos = tufos            # pelo espetado nas bochechas (Yaguara)
        self.juba = juba              # pelo arrepiado no alto da cabeça (Yaguara)
        self.smoking = smoking        # pelagem frajola (Kage)
        self.listras = listras
        self.rabo = rabo or RABO_ALTO
        self.head_c = Vector((0, 0.04 * s, s * (0.53 + 0.17 * hs)))
        self.head_r = HEAD_R * s * hs
        self.eye_centers = []
        random.seed(seed)

    # ---------------------------------------------------------------- coordenadas
    def P(self, x, y, z):
        return Vector((x * self.w * self.s, y * self.s, z * self.s))

    def H(self, dx, dy, dz):
        return self.head_c + Vector((dx, dy, dz)) * self.s * self.hs

    def face(self, dx, dz, lift=0.0):
        """Ponto na frente da cabeça (offsets em unidades da Lumi)."""
        dy = math.sqrt(max(HEAD_R ** 2 - dx * dx - dz * dz, 0.0))
        return self.H(dx, dy + lift, dz)

    def to_lumi(self, p, region):
        """Leva um ponto para o espaço de referência da Lumi (para pintar com os mesmos limites)."""
        if region in ("head", "cheek", "muzzle", "eye", "ear", "ear_inner", "brow", "tuft"):
            return (p - self.head_c) / (self.s * self.hs) + HEAD_C
        return Vector((p.x / (self.s * self.w), p.y / self.s, p.z / self.s))

    # ---------------------------------------------------------------- esqueleto
    def bones(self, capa_longa=False):
        P, s = self.P, self.s
        b = [
            ("root", (0, 0, 0), (0, 0.12 * s, 0), None),
            ("hips", P(0, 0, 0.18), P(0, 0, 0.32), "root"),
            ("chest", P(0, 0, 0.32), P(0, 0.01, 0.53), "hips"),
            ("head", P(0, 0.02, 0.53), self.head_c + Vector((0, 0, 0.18 * s * self.hs)), "chest"),
            ("tail1", P(*self.rabo[0]), P(*self.rabo[1]), "hips"),
            ("tail2", P(*self.rabo[1]), P(*self.rabo[3]), "tail1"),
            ("tail3", P(*self.rabo[3]), P(*self.rabo[4]), "tail2"),
            ("cape1", P(0, -0.17, 0.52), P(0, -0.21, 0.38), "chest"),
            ("cape2", P(0, -0.21, 0.38), P(0, -0.26, 0.20) if capa_longa else P(0, -0.24, 0.24), "cape1"),
        ]
        for side, sx in ((".R", 1), (".L", -1)):
            b += [
                ("thigh" + side, P(sx * 0.095, 0, 0.20), P(sx * 0.095, 0, 0.11), "hips"),
                ("shin" + side, P(sx * 0.095, 0, 0.11), P(sx * 0.095, 0.05, 0.02), "thigh" + side),
                ("upperarm" + side, P(sx * 0.14, 0.03, 0.50), P(sx * 0.165, 0.07, 0.42), "chest"),
                ("forearm" + side, P(sx * 0.165, 0.07, 0.42), P(sx * 0.15, 0.15, 0.31), "upperarm" + side),
            ]
        return b

    def start(self, capa_longa=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.arm = make_armature(self.name + "_Rig", self.bones(capa_longa), self.root)
        return self.arm

    # ---------------------------------------------------------------- pelagem
    def fur_color(self, p, region):
        c = self.cores
        q = self.to_lumi(p, region)
        if region == "ear_inner":
            return c.get("orelha", (0.85, 0.6, 0.62))
        if region == "paw":
            return c["pata"]
        if self.smoking:
            return self._tuxedo(q, region)
        if region == "muzzle":
            return c["claro"]
        base = c["base"]
        if region == "torso":
            base = mix(base, c["claro"], smoothstep(0.03, 0.12, q.y))
            stripe = smoothstep(0.35, 0.9, math.sin(q.z * 42 + math.sin(q.x * 10) * 1.5))
            base = mix(base, c["listra"], stripe * self.listras * smoothstep(0.0, -0.08, q.y))
        elif region in ("head", "brow", "tuft", "ear"):
            base = mix(base, c["claro"], smoothstep(0.66, 0.58, q.z) * smoothstep(0.08, 0.18, q.y))
            stripe = smoothstep(0.4, 0.9, math.sin(q.x * 70))
            base = mix(base, c["listra"], stripe * self.listras * smoothstep(0.74, 0.80, q.z) * smoothstep(0.10, 0.18, q.y))
        elif region == "cheek":
            base = mix(base, c["claro"], 0.35)
        elif region == "tail":
            base = mix(base, c["listra"], smoothstep(0.2, 0.8, math.sin((q.y - q.z) * 45)) * self.listras * 1.1)
        elif region == "limb":
            base = mix(base, c["listra"], smoothstep(0.5, 0.95, math.sin(q.z * 60)) * self.listras * 0.5)
        return base

    def _tuxedo(self, q, region):
        dark, white = self.cores["base"], self.cores["claro"]
        if region == "muzzle":
            return white
        if region == "torso":                                   # peito branco
            bib = smoothstep(0.02, 0.09, q.y) * smoothstep(0.24, 0.32, q.z)
            return mix(dark, white, bib)
        if region == "cheek":                                   # parte de baixo da bochecha clara
            return mix(dark, white, smoothstep(0.66, 0.60, q.z) * smoothstep(0.10, 0.16, q.y))
        if region == "head":                                    # focinho e queixo brancos
            return mix(dark, white, smoothstep(0.665, 0.62, q.z) * smoothstep(0.12, 0.19, q.y))
        return dark

    def fur_mask(self, co, region):
        if region in ("", "eye"):
            return 0.0
        m = {"muzzle": 0.3, "paw": 0.6, "ear": 0.5, "ear_inner": 0.0}.get(region, 1.0)
        if region == "tuft":
            m = 1.6
        if self.eye_centers:
            d = min((co - e).length for e in self.eye_centers) / (self.s * self.hs)
            m *= smoothstep(0.075, 0.11, d)
        return m

    # ---------------------------------------------------------------- corpo
    def build_body(self, iris=(0.05, 0.035, 0.03)):
        P, H, s, w, L = self.P, self.H, self.s, self.w, self.limb
        b = Part(self.name + "_Corpo")
        # materiais: 0 pelo, 1 olho/íris, 2 brilho do olho, 3 nariz, 4 bigode, 5 pupila/linha dos olhos
        torso_w = lambda v: {"hips": 1 - smoothstep(0.28 * s, 0.45 * s, v.co.z),  # noqa: E731
                             "chest": smoothstep(0.28 * s, 0.45 * s, v.co.z)}
        b.tag(b.sphere(P(0, 0, 0.25), 1.0, (0.165 * w * s, 0.15 * s, 0.16 * s)), torso_w, "torso")
        b.tag(b.sphere(P(0, 0.015, 0.42), 1.0, (0.145 * w * s, 0.13 * s, 0.165 * s)), torso_w, "torso")
        b.tag(b.sphere(self.head_c, self.head_r, segs=32, rings=20), {"head": 1}, "head")
        hsz = s * self.hs
        for sx in (-1, 1):
            b.tag(b.sphere(H(sx * 0.12, 0.08, -0.07), 1.0, (0.08 * hsz, 0.07 * hsz, 0.065 * hsz)), {"head": 1}, "cheek")
            b.tag(b.sphere(H(sx * 0.042, 0.165, -0.055), 1.0, (0.062 * hsz, 0.05 * hsz, 0.05 * hsz)), {"head": 1}, "muzzle")
        b.tag(b.sphere(H(0, 0.155, -0.102), 0.04 * hsz), {"head": 1}, "muzzle")

        for side, sx in ((".R", 1), (".L", -1)):
            b.tag(b.sphere(P(sx * 0.095, -0.005, 0.16), 1.0, (0.08 * L * s, 0.10 * L * s, 0.10 * s)), {"thigh" + side: 1}, "limb")
            b.tag(b.cylinder_between(P(sx * 0.095, 0.0, 0.13), P(sx * 0.095, 0.03, 0.04), 0.045 * L * s, 0.04 * L * s,
                                     caps=False), {"shin" + side: 1}, "limb")
            b.tag(b.sphere(P(sx * 0.095, 0.06, 0.03), 1.0, (0.06 * L * s, 0.095 * L * s, 0.04 * s)), {"shin" + side: 1}, "paw")
            arm_v = b.tube([P(sx * 0.14, 0.03, 0.51), P(sx * 0.165, 0.07, 0.42), P(sx * 0.15, 0.13, 0.33)],
                           lambda u: (0.046 - 0.01 * u) * L * s, nu=12, nv=10)
            b.tag(arm_v, lambda v, sd=side: {"upperarm" + sd: 1 - smoothstep(0.35, 0.6, b.u[v]),
                                             "forearm" + sd: smoothstep(0.35, 0.6, b.u[v])}, "limb")
            b.tag(b.sphere(P(sx * 0.15, 0.155, 0.31), 1.0, (0.05 * L * s, 0.06 * L * s, 0.045 * s)), {"forearm" + side: 1}, "paw")

        tail_pts = [P(*q) for q in self.rabo]
        tail = b.tube(tail_pts, lambda u: 0.045 * L * s * (1 - 0.35 * u) * math.sqrt(max(0.0, min(1.0, (1 - u) * 10))),
                      nu=24, nv=10)
        b.tag(tail, lambda v: blend3(b.u[v], "tail1", "tail2", "tail3"), "tail")

        self._eyes(b, hsz)
        b.tag(b.sphere(self.face(0, -0.028, 0.02), 1.0, (0.022 * hsz, 0.015 * hsz, 0.015 * hsz), mat=3, segs=12, rings=8),
              {"head": 1})
        for sx in (-1, 1):                                     # bigodes brancos longos
            for dz, ang in ((0.012, 8), (0.0, 0), (-0.012, -9)):
                a = math.radians(ang)
                d = Vector((sx * math.cos(a) * 0.95, 0.25, math.sin(a))).normalized()
                start = self.face(sx * 0.065, -0.06 + dz, 0.016)
                b.tag(b.cylinder_between(start, start + d * 0.24 * hsz, 0.0035 * hsz, 0.0008, mat=4, segs=5, caps=False),
                      {"head": 1})
        if self.orelhas:
            self._ears(b, hsz)
        if self.tufos or self.juba:
            self._tufts(b, hsz)

        b.on_mesh = lambda bm: paint_vertex_colors(b, self.fur_color)
        return b.to_object([
            make_mat("pelo", vcol=True, rough=0.85),
            make_mat("olho", iris, rough=0.04),
            make_mat("brilho_olho", (1, 1, 1), emission=(1, 1, 1), strength=2.0),
            make_mat("nariz", self.cores.get("nariz", (0.93, 0.58, 0.60)), rough=0.5),
            make_mat("bigode", (1, 1, 1), rough=0.4),
            make_mat("pupila", (0.04, 0.03, 0.03), rough=0.1),
        ], self.arm, self.arm, rest_uv=True, fur_mask=self.fur_mask)

    def _eyes(self, b, hsz):
        for sx in (-1, 1):
            if self.olhos == "redondos":                       # Lumi: enormes, redondos e escuros
                c = self.face(sx * 0.085, 0.035, -0.021)
                b.tag(b.sphere(c, 1.0, (0.066 * hsz, 0.045 * hsz, 0.068 * hsz), mat=1, segs=24, rings=16), {"head": 1}, "eye")
                b.tag(b.sphere(c + Vector((sx * 0.02, 0.04, 0.027)) * hsz, 0.016 * hsz, mat=2, segs=10, rings=6), {"head": 1}, "eye")
                b.tag(b.sphere(c + Vector((-sx * 0.02, 0.042, -0.023)) * hsz, 0.007 * hsz, mat=2, segs=8, rings=4), {"head": 1}, "eye")
            elif self.olhos == "fechados":                     # Potira: linha curva serena
                pts = [self.face(sx * 0.085 + dx, 0.03 - 0.014 * (1 - (dx / 0.04) ** 2), 0.003)
                       for dx in (-0.04, -0.02, 0.0, 0.02, 0.04)]
                c = self.face(sx * 0.085, 0.02, 0.0)
                b.tag(b.tube(pts, lambda u: 0.0065 * hsz * (0.55 + 0.45 * math.sin(math.pi * u)), mat=5, nu=12, nv=6),
                      {"head": 1}, "eye")
            else:                                              # amendoados (Yaguara) ou altivos (Kage), com pupila
                narrow = self.olhos == "estreitos"
                sz = (0.05, 0.035, 0.028) if narrow else (0.052, 0.036, 0.044)
                c = self.face(sx * 0.085, 0.03, -0.018)
                rot = Matrix.Rotation(math.radians(-sx * (12 if narrow else 6)), 4, "Y")
                b.tag(b.sphere(c, 1.0, tuple(v * hsz for v in sz), mat=1, rot=rot, segs=20, rings=12), {"head": 1}, "eye")
                b.tag(b.sphere(c + Vector((0, 0.03, 0)) * hsz, 1.0, (0.011 * hsz, 0.012 * hsz, sz[2] * 0.85 * hsz),
                               mat=5, segs=12, rings=8), {"head": 1}, "eye")
                b.tag(b.sphere(c + Vector((sx * 0.015, 0.036, 0.012)) * hsz, 0.009 * hsz, mat=2, segs=8, rings=4),
                      {"head": 1}, "eye")
                if not narrow:                                 # pálpebra caída: olhar distante e altivo
                    lid = Matrix.Rotation(math.radians(-sx * 6), 4, "Y") @ Matrix.Rotation(math.radians(-18), 4, "X")
                    b.tag(b.sphere(c + Vector((0, 0.004, 0.02)) * hsz, 1.0, (0.058 * hsz, 0.04 * hsz, 0.03 * hsz), rot=lid,
                                   segs=16, rings=8), {"head": 1}, "head")
                if narrow:                                     # sobrancelhas franzidas: "não me testa"
                    brow = Matrix.Rotation(math.radians(-sx * 22), 4, "Y")  # ponta de dentro para baixo
                    b.tag(b.sphere(self.face(sx * 0.08, 0.075, -0.005), 1.0, (0.07 * hsz, 0.035 * hsz, 0.022 * hsz), rot=brow),
                          {"head": 1}, "brow")
            self.eye_centers.append(self.face(sx * 0.085, 0.03, -0.02))

    def _ears(self, b, hsz):
        for sx in (-1, 1):
            d = Vector((sx * 0.55, 0.12, 0.83)).normalized()
            base = self.head_c + d * self.head_r * 0.92
            tip = base + (d + Vector((0, 0, 0.35))).normalized() * 0.15 * hsz
            b.tag(b.cylinder_between(base, tip, 0.075 * hsz, 0.004, segs=14), {"head": 1}, "ear")
            fwd = Vector((0, 0.022, 0)) * hsz
            b.tag(b.cylinder_between(base + fwd + d * 0.01, tip + fwd * 0.6 - d * 0.02, 0.05 * hsz, 0.003, segs=12),
                  {"head": 1}, "ear_inner")

    def _tufts(self, b, hsz):
        """Pelo longo e espetado nas bochechas e na nuca (Yaguara)."""
        rnd = random.Random(11)
        for _ in range(self.tufos):
            sx = rnd.choice((-1, 1))
            a = math.radians(rnd.uniform(10, 80))
            el = math.radians(rnd.uniform(-45, 10))
            d = Vector((sx * math.sin(a) * math.cos(el), math.cos(a) * math.cos(el) * 0.6 - 0.15, math.sin(el)))
            base = self.head_c + d.normalized() * self.head_r * 0.92
            tip = base + (d.normalized() + Vector((0, -0.2, -0.1))).normalized() * rnd.uniform(0.06, 0.1) * hsz
            b.tag(b.cylinder_between(base, tip, 0.035 * hsz, 0.003, segs=8), {"head": 1}, "tuft")
        for _ in range(self.juba):
            az = math.radians(rnd.uniform(-180, 180))
            el = math.radians(rnd.uniform(30, 88))
            if el < math.radians(55) and abs(az) < math.radians(45):
                continue                                       # testa livre para os olhos
            d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
            base = self.head_c + d * self.head_r * 0.9
            tip = base + (d + Vector((0, -0.25, 0.5))).normalized() * rnd.uniform(0.07, 0.13) * hsz
            b.tag(b.cylinder_between(base, tip, 0.04 * hsz, 0.003, segs=6), {"head": 1}, "tuft")

    # ---------------------------------------------------------------- capas e panos
    def cape(self, p, th0=62, th1=298, top=0.55, length=0.29, jag=0.09, r0=0.165, r1=0.10, back=0.03,
             nu=14, nv=30, holes=0.3, strips=0.0, seed=1.0, wave=0.02):
        """Capa caindo dos ombros pelas costas (ângulos medidos a partir da frente, +Y)."""
        s, w = self.s, self.w

        def jagf(x, k=0.0):
            return noise.noise(Vector((x * 7.0, seed + k, 0.3))) * 0.5 + 0.5

        def f(u, v):
            th = math.radians(th0 + (th1 - th0) * v)
            L = length + jag * jagf(v)
            if strips:                                          # tiras rasgadas (manto do Kage)
                L += strips * max(0.0, math.sin(v * 37 + seed * 3)) ** 3
            z = top - u * L
            r = r0 + r1 * min(u * length / max(L, 1e-3) * 1.6, 1.0)
            wv = noise.noise(Vector((u * 4, v * 6, 1.7 + seed))) * wave * u
            return Vector(((r * math.sin(th) + wv) * w * s, (-0.01 + r * math.cos(th) - back * u) * s, z * s))

        def keep(i, j):
            if i >= nu - 2 and random.random() < holes:
                return False
            return not ((j == 0 or j == nv - 1) and i > nu / 2 and random.random() < holes)

        wfn = lambda v: blend3(p.u.get(v, 0.0), "chest", "cape1", "cape2", (0.15, 0.45), (0.6, 0.9))  # noqa: E731
        return p.tag(p.surface(f, nu, nv, keep=keep, uv=True), wfn)

    def shawl(self, p, R=0.155, r=0.06, z=0.555, lumpy=0.35):
        return p.tag(p.torus(self.P(0, 0.02, z), (0, 0.12, 1), R * self.s * self.w, r * self.s, nu=36, nv=12,
                             lumpy=lumpy, uv=True), {"chest": 1})

    # ---------------------------------------------------------------- animações e saída
    def animations(self):
        s = self.s

        def tail_sway(a, t, amp=1.0, speed=1.0):
            for i, bone in enumerate(("tail1", "tail2", "tail3")):
                a.rot(bone, Z, amp * (10 + 6 * i) * math.sin(math.tau * t * speed - 0.6 * i))

        def idle(a, t):
            sn = math.sin(math.tau * t)
            a.rot("chest", X, -1.2 * sn)
            a.move("hips", (0, 0, 0.004 * s * sn))
            a.rot("head", Y, 3 * math.sin(math.tau * t + 0.8))
            a.rot("head", X, 1.5 * math.sin(math.tau * t * 2))
            for side in (".R", ".L"):
                a.rot("upperarm" + side, X, 3 * sn)
            tail_sway(a, t)
            a.rot("cape1", X, -2 - 2 * math.sin(math.tau * t + 0.5))

        def walk(a, t):
            p = math.tau * t
            sn = math.sin(p)
            a.rot("thigh.R", X, 35 * sn)
            a.rot("thigh.L", X, -35 * sn)
            a.rot("shin.R", X, -30 * max(0.0, math.cos(p)))
            a.rot("shin.L", X, -30 * max(0.0, -math.cos(p)))
            a.rot("upperarm.R", X, -30 * sn)
            a.rot("upperarm.L", X, 30 * sn)
            for side in (".R", ".L"):
                a.rot("forearm" + side, X, 25)
            a.move("hips", (0, 0, 0.018 * s * math.cos(2 * p)))
            a.rot("hips", Y, 4 * sn)
            a.rot("chest", Z, 6 * sn)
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

        anim = Animator(self.arm)
        return {"idle": anim.action("idle", 48, idle, step=2),
                "walk": anim.action("walk", 12, walk),
                "dash": anim.action("dash", 12, dash)}

    def finalizar(self, parts):
        count_tris(parts)
        acts = self.animations()
        self.arm.animation_data.action = acts["idle"]
        bpy.context.scene.frame_set(0)
        key = self.name.lower()
        export_glb(os.path.join(ROOT, "assets", "characters", key, key + ".glb"))
        if "--render" not in ARGS:
            return
        os.makedirs(RENDER_DIR, exist_ok=True)
        cam = setup_render()
        s = self.s
        target = (0, 0, 0.55 * s)
        views = {
            "frente_3q": ((1.5 * s, 2.6 * s, 1.1 * s), 70),
            "lado": ((3.2 * s, 0.1, 0.7 * s), 70),
            "costas_3q": ((-1.6 * s, -2.6 * s, 1.3 * s), 70),
            "topdown_jogo": ((0, -2.6 * s, 3.3 * s), 50),
        }
        for name, (pos, lens) in views.items():
            render(cam, os.path.join(RENDER_DIR, f"{key}_{name}.png"), pos, target, lens)
        for act, frame in (("walk", 3), ("dash", 3)):
            self.arm.animation_data.action = acts[act]
            bpy.context.scene.frame_set(frame)
            render(cam, os.path.join(RENDER_DIR, f"{key}_anim_{act}.png"), (2.2 * s, 2.2 * s, 1.0 * s), target, 60)
