"""Funções comuns para gerar os gatos no Blender (geometria, materiais, rig, animação, export).

Convenções: Z para cima, o gato olha para +Y (vira -Z no Godot), 1 unidade = 1 m do jogo.
Lado ".L" = esquerda DO GATO (-X), ".R" = direita do gato (+X).
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector, noise


# ---------------------------------------------------------------- utilidades
def lin(c):
    """sRGB (0..1) -> linear."""
    return tuple(x ** 2.2 for x in c)


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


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


# ---------------------------------------------------------------- geometria
def xform(center=(0, 0, 0), scale=(1, 1, 1), rot=None):
    R = rot if rot is not None else Matrix.Identity(4)
    return Matrix.Translation(Vector(center)) @ R @ Matrix.Diagonal((*scale, 1.0))


def frame(direction):
    """Base ortonormal (x, y, z) com z = direction."""
    z = Vector(direction).normalized()
    ref = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
    x = ref.cross(z).normalized()
    return x, z.cross(x), z


def spline(points, t):
    """Catmull-Rom pelos pontos, t em [0, 1]."""
    pts = [Vector(p) for p in points]
    n = len(pts) - 1
    s = min(t * n, n - 1e-6)
    i = int(s)
    u = s - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


class Part:
    """Uma malha em construção + pesos de osso e região (para pintar o pelo) por vértice."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = None
        self.weights = {}   # BMVert -> {osso: peso}
        self.region = {}    # BMVert -> nome da região
        self.u = {}         # BMVert -> parâmetro ao longo do tubo/superfície
        self.outward = []   # (vértices, centro): superfícies abertas com normais apontando para fora do centro

    def uv_layer(self):
        if self.uv is None:
            self.uv = self.bm.loops.layers.uv.new("UVMap")
        return self.uv

    def orient_outward(self, verts, center):
        """Superfícies abertas (cone do chapéu etc.): o recálculo automático pode virá-las para dentro."""
        self.outward.append((verts, Vector(center)))
        return verts

    def tag(self, verts, weights, region=None):
        for v in verts:
            self.weights[v] = weights(v) if callable(weights) else weights
            if region:
                self.region[v] = region
        return verts

    @staticmethod
    def _finish(verts, mat, smooth):
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = mat
            f.smooth = smooth

    def sphere(self, center, radius, scale=(1, 1, 1), mat=0, segs=24, rings=14, rot=None, smooth=True):
        v = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=radius)["verts"]
        bmesh.ops.transform(self.bm, matrix=xform(center, scale, rot), verts=v)
        self._finish(v, mat, smooth)
        return v

    def cylinder(self, center, r1, r2, depth, mat=0, segs=16, rot=None, smooth=True, caps=True):
        v = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=segs,
                                  radius1=r1, radius2=r2, depth=depth)["verts"]
        bmesh.ops.transform(self.bm, matrix=xform(center, rot=rot), verts=v)
        self._finish(v, mat, smooth)
        return v

    def box(self, center, size, mat=0, rot=None, smooth=False):
        v = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        bmesh.ops.transform(self.bm, matrix=xform(center, size, rot), verts=v)
        self._finish(v, mat, smooth)
        return v

    def cylinder_between(self, a, b, r1, r2, mat=0, segs=16, caps=True, smooth=True):
        a, b = Vector(a), Vector(b)
        d = b - a
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        return self.cylinder((a + b) / 2, r1, r2, d.length, mat=mat, segs=segs, rot=rot, caps=caps, smooth=smooth)

    def surface(self, f, nu, nv, wrap_u=False, wrap_v=False, mat=0, smooth=True, keep=None, uv=False):
        """Superfície paramétrica f(u, v) -> Vector, u e v em [0, 1]."""
        bm = self.bm
        uvl = self.uv_layer() if uv else None
        pu = nu if wrap_u else nu + 1
        pv = nv if wrap_v else nv + 1
        grid = [[bm.verts.new(f(i / nu, j / nv)) for j in range(pv)] for i in range(pu)]
        for i, row in enumerate(grid):
            for v in row:
                self.u[v] = i / nu
        faces = []
        for i in range(nu):
            for j in range(nv):
                if keep is not None and not keep(i, j):
                    continue
                quad = (grid[i][j], grid[(i + 1) % pu][j], grid[(i + 1) % pu][(j + 1) % pv], grid[i][(j + 1) % pv])
                fc = bm.faces.new(quad)
                fc.material_index = mat
                fc.smooth = smooth
                faces.append(fc)
                if uvl is not None:
                    for loop, (a, b) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                        loop[uvl].uv = (a / nu, b / nv)
        used = {v for fc in faces for v in fc.verts}
        for row in grid:
            for v in row:
                if v not in used:
                    bm.verts.remove(v)
                    self.u.pop(v, None)
        return list(used)

    def torus(self, center, axis, R, r, mat=0, nu=32, nv=10, scale_r=(1, 1), lumpy=0.0, uv=False, smooth=True):
        x, y, z = frame(axis)
        c = Vector(center)

        def f(u, v):
            a, b = u * math.tau, v * math.tau
            radial = x * math.cos(a) * scale_r[0] + y * math.sin(a) * scale_r[1]
            rr = r * (1 + lumpy * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, v * 4))))
            return c + radial * R + radial.normalized() * math.cos(b) * rr + z * math.sin(b) * rr

        return self.surface(f, nu, nv, wrap_u=True, wrap_v=True, mat=mat, uv=uv, smooth=smooth)

    def band(self, center, axis, rx, ry, width, mat=0, nu=40, offset=(0, 0, 0)):
        """Correia/cinto: faixa em volta de um eixo."""
        x, y, z = frame(axis)
        c = Vector(center)

        def f(u, v):
            a = u * math.tau
            return c + x * math.cos(a) * rx + y * math.sin(a) * ry + z * (v - 0.5) * width

        return self.surface(f, nu, 1, wrap_u=True, mat=mat)

    def tube(self, points, radius_fn, mat=0, nu=24, nv=12, uv=False):
        """Tubo ao longo de uma spline, com referenciais por transporte paralelo (não torce)."""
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

        return self.surface(f, nu, nv, wrap_v=True, mat=mat, uv=uv)

    def to_object(self, mats, parent, armature=None, rest_uv=False, fur_mask=None):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for verts, center in self.outward:
            for f in {f for v in verts if v.is_valid for f in v.link_faces}:
                if (f.calc_center_median() - center).dot(f.normal) < 0:
                    f.normal_flip()
        bm.verts.index_update()
        weights = {v.index: w for v, w in self.weights.items() if v.is_valid}
        mask = {v.index: (fur_mask(v.co, self.region.get(v, "")) if fur_mask else 1.0) for v in bm.verts}
        me = bpy.data.meshes.new(self.name)
        self.on_mesh(bm)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        if rest_uv:
            # Posição de repouso em UVs (os fios não "nadam" com a animação) e, no V da 2ª UV,
            # a máscara de comprimento do pelo (0 = sem pelo: olhos, nariz...).
            uv_xy, uv_z = me.uv_layers.new(name="RestXY"), me.uv_layers.new(name="RestZ_PeloMascara")
            for loop in me.loops:
                co = me.vertices[loop.vertex_index].co
                uv_xy.data[loop.index].uv = (co.x, co.y)
                uv_z.data[loop.index].uv = (co.z, mask[loop.vertex_index])
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent
        if armature is not None:
            groups = {}
            for idx, wd in weights.items():
                for bone, w in wd.items():
                    if w <= 0.0:
                        continue
                    if bone not in groups:
                        groups[bone] = ob.vertex_groups.new(name=bone)
                    groups[bone].add([idx], w, "REPLACE")
            mod = ob.modifiers.new("Armature", "ARMATURE")
            mod.object = armature
        return ob

    def on_mesh(self, bm):
        """Gancho antes de virar malha (ex.: pintar cores de vértice)."""


def paint_vertex_colors(part, color_fn):
    layer = part.bm.loops.layers.color.new("Col")
    for f in part.bm.faces:
        for loop in f.loops:
            c = color_fn(loop.vert.co, part.region.get(loop.vert, ""))
            loop[layer] = (*lin(c), 1.0)


# ---------------------------------------------------------------- rig
def make_armature(name, bones, parent=None):
    """bones: lista de (nome, cabeça, cauda, pai)."""
    data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(arm)
    arm.parent = parent
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, head, tail, bparent in bones:
        eb = data.edit_bones.new(bname)
        eb.head, eb.tail = Vector(head), Vector(tail)
        eb.roll = 0.0
        if bparent:
            eb.parent = data.edit_bones[bparent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


class Animator:
    """Cria ações com rotações em eixos DO MUNDO (independe do 'roll' de cada osso)."""

    def __init__(self, arm, fps=24):
        self.arm = arm
        bpy.context.scene.render.fps = fps
        arm.animation_data_create()

    def action(self, name, frames, pose_fn, step=1):
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        self.arm.animation_data.action = act
        for f in list(range(0, frames, step)) + [frames]:
            for pb in self.arm.pose.bones:
                pb.rotation_quaternion = Quaternion()
                pb.location = Vector()
            pose_fn(self, f / frames)
            for pb in self.arm.pose.bones:
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
        act.frame_range = (0, frames)
        try:
            act.use_cyclic = True
        except Exception:
            pass
        return act

    def rot(self, bone, axis, degrees):
        """Gira o osso em torno de um eixo do mundo (compondo com o que já tem)."""
        pb = self.arm.pose.bones[bone]
        R = pb.bone.matrix_local.to_3x3()
        local_axis = R.transposed() @ Vector(axis)
        pb.rotation_quaternion = Quaternion(local_axis, math.radians(degrees)) @ pb.rotation_quaternion

    def move(self, bone, offset):
        pb = self.arm.pose.bones[bone]
        R = pb.bone.matrix_local.to_3x3()
        pb.location = R.transposed() @ Vector(offset)


# ---------------------------------------------------------------- export e render
def export_glb(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=False, export_yup=True,
                              export_animations=True, export_animation_mode="ACTIONS", export_skins=True)
    print("exportado:", path)


def count_tris(objects):
    dg = bpy.context.evaluated_depsgraph_get()
    total = 0
    for ob in objects:
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        total += len(me.loop_triangles)
        print(f"  {ob.name:18s} {len(me.loop_triangles):6d} tris")
        ob.evaluated_get(dg).to_mesh_clear()
    print(f"  TOTAL              {total:6d} tris (orçamento de herói: 15-25k)")


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = 900
    world = bpy.data.worlds.new("mundo")
    scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*lin((0.32, 0.27, 0.27)), 1)
    bg.inputs["Strength"].default_value = 1.3
    scene.view_settings.view_transform = "AgX"

    def light(name, rot, energy, color):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        ld.color = color
        ob = bpy.data.objects.new(name, ld)
        ob.rotation_euler = [math.radians(a) for a in rot]
        scene.collection.objects.link(ob)

    light("sol_contraluz", (55, 0, 150), 4.0, (1.0, 0.78, 0.5))   # pôr do sol atrás, à direita
    light("principal", (50, 0, -25), 3.0, (1.0, 0.96, 0.9))
    light("preenchimento", (70, 0, 40), 1.0, (0.85, 0.85, 1.0))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render(cam, path, pos, target, lens=70):
    cam.location = Vector(pos)
    cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
