"""Mesh helpers: bevelled boxes, arch voussoirs, simple primitives built with bmesh.

Everything here is deterministic given its arguments, so scenes rebuild identically.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def _bevel(bm, width, segments=2):
    if width <= 0:
        return
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=width,
        offset_type='OFFSET',
        segments=segments,
        profile=0.5,
        affect='EDGES',
        clamp_overlap=True,
    )


def _hexahedron(bm, corners):
    """Add a closed 8-corner solid. corners: bottom 4 (ccw) then top 4 (ccw)."""
    v = [bm.verts.new(c) for c in corners]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    for f in faces:
        bm.faces.new([v[i] for i in f])
    bm.normal_update()


def mesh_object(name, bm, collection, material=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    if material is not None:
        me.materials.append(material)
    return obj


def box(name, size, collection, material=None, bevel=0.03, origin=(0, 0, 0)):
    """Bevelled box centred on its origin. size = (x, y, z)."""
    sx, sy, sz = (s / 2 for s in size)
    bm = bmesh.new()
    _hexahedron(bm, [
        (-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
        (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz),
    ])
    _bevel(bm, min(bevel, min(size) * 0.3))
    obj = mesh_object(name, bm, collection, material, smooth=False)
    obj.location = origin
    return obj


def voussoir(name, r_in, r_out, a0, a1, depth, collection, material=None,
             bevel=0.025, gap=0.012):
    """Wedge-shaped arch stone in the XZ plane between angles a0..a1 (radians).

    The object origin sits at the stone's centre so it can be animated into place.
    """
    a0 += gap / r_in
    a1 -= gap / r_in
    am = (a0 + a1) / 2
    rm = (r_in + r_out) / 2
    centre = Vector((math.cos(am) * rm, 0, math.sin(am) * rm))
    hy = depth / 2

    def p(r, a, y):
        return Vector((math.cos(a) * r, y, math.sin(a) * r)) - centre

    corners = [
        p(r_in, a0, -hy), p(r_out, a0, -hy), p(r_out, a1, -hy), p(r_in, a1, -hy),
        p(r_in, a0, hy), p(r_out, a0, hy), p(r_out, a1, hy), p(r_in, a1, hy),
    ]
    bm = bmesh.new()
    _hexahedron(bm, corners)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _bevel(bm, bevel)
    obj = mesh_object(name, bm, collection, material, smooth=False)
    obj.location = centre
    return obj


def uv_sphere(name, radius, collection, material=None, scale=(1, 1, 1), segments=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments // 2,
                              radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    return mesh_object(name, bm, collection, material)


def capsule(name, radius, length, collection, material=None, segments=16):
    """Capsule hanging down from its origin along -Z (good for limbs)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments,
                              radius=radius)
    # stretch the lower hemisphere downwards to make a capsule
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z -= length - 2 * radius
    bmesh.ops.translate(bm, vec=Vector((0, 0, -radius)), verts=bm.verts)
    return mesh_object(name, bm, collection, material)


def cone(name, r_bottom, r_top, height, collection, material=None, segments=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=r_bottom, radius2=r_top, depth=height)
    return mesh_object(name, bm, collection, material)


def cylinder(name, radius, height, collection, material=None, segments=24):
    return cone(name, radius, radius, height, collection, material, segments)


def arc_ribbon(name, radius, width, depth, a0, a1, collection, material=None, steps=24):
    """Curved plank (used for the wooden centring under the arch)."""
    bm = bmesh.new()
    rings = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        c, s = math.cos(a), math.sin(a)
        ring = [
            bm.verts.new((c * (radius - width), -depth / 2, s * (radius - width))),
            bm.verts.new((c * radius, -depth / 2, s * radius)),
            bm.verts.new((c * radius, depth / 2, s * radius)),
            bm.verts.new((c * (radius - width), depth / 2, s * (radius - width))),
        ]
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm, collection, material, smooth=False)


def grass_tuft(name, collection, material=None, blades=7, height=0.22, seed=3):
    """A small clump of tapered blades, instanced thousands of times."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(blades):
        ang = rnd.uniform(0, math.tau)
        lean = rnd.uniform(0.15, 0.45)
        h = height * rnd.uniform(0.6, 1.2)
        w = 0.012
        ox, oy = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        side = Vector((-d.y, d.x, 0)) * w
        base = Vector((ox, oy, 0))
        mid = base + d * lean * h * 0.4 + Vector((0, 0, h * 0.55))
        tip = base + d * lean * h + Vector((0, 0, h))
        vs = [bm.verts.new(base - side), bm.verts.new(base + side),
              bm.verts.new(mid + side * 0.6), bm.verts.new(mid - side * 0.6),
              bm.verts.new(tip)]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm.faces.new((vs[3], vs[2], vs[4]))
    return mesh_object(name, bm, collection, material)


def path_curve(name, points, collection, material=None, bevel_depth=0.05):
    """Poly curve through points with a round bevel; animate bevel_factor_end to draw it."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel_depth
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (co[0], co[1], co[2], 1.0)
    obj = bpy.data.objects.new(name, cu)
    collection.objects.link(obj)
    if material is not None:
        cu.materials.append(material)
    return obj


def look_at_matrix(eye, target):
    d = (Vector(target) - Vector(eye)).normalized()
    return d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()


__all__ = [
    'box', 'voussoir', 'uv_sphere', 'capsule', 'cone', 'cylinder', 'arc_ribbon',
    'grass_tuft', 'path_curve', 'mesh_object', 'look_at_matrix', 'Matrix',
]
