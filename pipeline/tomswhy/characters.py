"""Stylised "toy" people built from primitives with a joint hierarchy (style guide §4).

This is a pipeline placeholder: it proves posing, acting and crowd reuse from code.
The production cast will replace the meshes (MPFB 2 bases restyled, Rigify rigs) while
keeping this joint interface: root, hips, torso, head, shoulder_L/R, hip_L/R.

Proportions: ~6 heads tall, oversized hands, head and feet. Height 1.7 m.
"""
import math

import bpy

from .anim import key
from .geo import capsule, cone, uv_sphere

HEIGHT = 1.7
HEAD_R = 0.145


def _empty(name, collection, parent=None, location=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    collection.objects.link(e)
    e.parent = parent
    e.location = location
    return e


def _attach(obj, parent, location=(0, 0, 0)):
    obj.parent = parent
    obj.location = location
    return obj


class Person:
    """Joint hierarchy plus meshes. Rotate joints to pose; move root to walk."""

    def __init__(self, name, collection, palette, tunic, hair=None, scarf=None,
                 skin=None, scale=1.0):
        c = collection
        self.name = name
        self.root = _empty(f'{name}_root', c)
        self.root.scale = (scale, scale, scale)
        self.hips = _empty(f'{name}_hips', c, self.root, (0, 0, 0.82))
        self.torso = _empty(f'{name}_torso', c, self.hips, (0, 0, 0.0))
        self.head = _empty(f'{name}_head', c, self.torso, (0, 0, 0.6))
        self.shoulder_L = _empty(f'{name}_shoulder_L', c, self.torso, (0.2, 0, 0.52))
        self.shoulder_R = _empty(f'{name}_shoulder_R', c, self.torso, (-0.2, 0, 0.52))
        self.hip_L = _empty(f'{name}_hip_L', c, self.hips, (0.09, 0, 0.0))
        self.hip_R = _empty(f'{name}_hip_R', c, self.hips, (-0.09, 0, 0.0))

        skin = skin or palette.skin
        # torso: flared tunic + belt
        _attach(cone(f'{name}_tunic', 0.25, 0.17, 0.62, c, tunic), self.torso, (0, 0, 0.27))
        _attach(cone(f'{name}_belt', 0.215, 0.215, 0.06, c, palette.leather, 20),
                self.torso, (0, 0, 0.12))
        _attach(uv_sphere(f'{name}_neck', 0.07, c, skin, segments=12), self.torso, (0, 0, 0.6))
        if scarf is not None:
            _attach(uv_sphere(f'{name}_scarf', 0.13, c, scarf, scale=(1.15, 1.0, 0.45),
                              segments=16), self.torso, (0, 0, 0.58))
        # head: big sphere, big nose, simple eyes, hair cap
        _attach(uv_sphere(f'{name}_skull', HEAD_R, c, skin, scale=(1.0, 0.95, 1.1)),
                self.head, (0, 0, 0.17))
        _attach(uv_sphere(f'{name}_nose', 0.042, c, skin, scale=(0.8, 1.2, 1.0), segments=12),
                self.head, (0, -0.15, 0.15))
        for side, x in (('L', 0.055), ('R', -0.055)):
            _attach(uv_sphere(f'{name}_eye_{side}', 0.04, c, palette.eye_white,
                              scale=(1.0, 0.7, 1.15), segments=14), self.head, (x, -0.12, 0.21))
            _attach(uv_sphere(f'{name}_pupil_{side}', 0.019, c, palette.pupil, segments=10),
                    self.head, (x, -0.148, 0.205))
            _attach(uv_sphere(f'{name}_brow_{side}', 0.03, c, hair or palette.hair,
                              scale=(1.6, 0.6, 0.5), segments=8), self.head, (x, -0.13, 0.26))
        self.mouth = _attach(uv_sphere(f'{name}_mouth', 0.045, c, palette.mouth,
                                       scale=(1.0, 0.5, 0.45), segments=12),
                             self.head, (0, -0.128, 0.075))
        _attach(uv_sphere(f'{name}_hair', HEAD_R * 1.04, c, hair or palette.hair,
                          scale=(1.02, 1.0, 0.75)), self.head, (0, 0.02, 0.24))
        # limbs hang from their joints along -Z
        for side, sh in (('L', self.shoulder_L), ('R', self.shoulder_R)):
            _attach(capsule(f'{name}_arm_{side}', 0.055, 0.5, c, tunic), sh)
            _attach(uv_sphere(f'{name}_hand_{side}', 0.068, c, skin, segments=12), sh,
                    (0, 0, -0.55))
        for side, hp in (('L', self.hip_L), ('R', self.hip_R)):
            _attach(capsule(f'{name}_leg_{side}', 0.07, 0.74, c, palette.leather), hp)
            _attach(uv_sphere(f'{name}_foot_{side}', 0.075, c, palette.leather,
                              scale=(0.9, 1.6, 0.6), segments=12), hp, (0, -0.05, -0.79))

    # -- posing -----------------------------------------------------------------------
    def pose(self, frame, interp='BEZIER', **angles):
        """angles in degrees: e.g. arm_L=(x, y, z), torso=(x, y, z), head=..., leg_L=..."""
        joints = {
            'arm_L': self.shoulder_L, 'arm_R': self.shoulder_R,
            'leg_L': self.hip_L, 'leg_R': self.hip_R,
            'torso': self.torso, 'head': self.head, 'hips': self.hips,
        }
        for jname, rot in angles.items():
            j = joints[jname]
            key(j, 'rotation_euler', tuple(math.radians(a) for a in rot), frame, interp)

    def place(self, frame, location, heading_deg=0.0, interp='BEZIER'):
        key(self.root, 'location', tuple(location), frame, interp)
        key(self.root, 'rotation_euler', (0.0, 0.0, math.radians(heading_deg)), frame, interp)

    def walk(self, start, end, f0, f1, heading_deg, stride_frames=8, carry=False):
        """Linear walk with alternating leg swing and a little bounce."""
        self.place(f0, start, heading_deg, 'LINEAR')
        self.place(f1, end, heading_deg, 'LINEAR')
        arms = dict(arm_L=(-70, 0, -8), arm_R=(-70, 0, 8)) if carry else {}
        f, phase = f0, 1
        while f <= f1:
            swing = 28 * phase
            pose = dict(leg_L=(swing, 0, 0), leg_R=(-swing, 0, 0),
                        hips=(0, 0, 4 * phase))
            if not carry:
                pose.update(arm_L=(-swing * 0.8, 0, -4), arm_R=(swing * 0.8, 0, 4))
            else:
                pose.update(arms)
            self.pose(f, **pose)
            key(self.hips, 'location', (0, 0, 0.82 + 0.03 * abs(phase)), f)
            mid = f + stride_frames // 2
            if mid <= f1:
                key(self.hips, 'location', (0, 0, 0.80), mid)
            f += stride_frames
            phase = -phase
