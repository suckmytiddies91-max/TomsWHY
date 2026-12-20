"""Lighting presets from style guide §7, switchable per shot inside one scene.

The world holds three skies mixed by two factors, plus a volumetric haze; a single sun is
re-aimed and recoloured per preset. apply(preset, frame) keys everything with constant
interpolation, so a cut changes the light instantly.
"""
import math

import bpy

from .anim import step

PRESETS = {
    'golden_hour': dict(
        mix_white=0.0, mix_night=0.0,
        sun_energy=8.0, sun_color=(1.0, 0.62, 0.34), sun_elev=12.0, sun_az=150.0,
        haze_density=0.0025, haze_color=(1.0, 0.72, 0.5),
    ),
    'day_clear': dict(
        mix_white=0.0, mix_night=0.0,
        sun_energy=5.0, sun_color=(1.0, 0.93, 0.85), sun_elev=45.0, sun_az=200.0,
        haze_density=0.003, haze_color=(0.8, 0.88, 1.0),
    ),
    'blueprint': dict(
        mix_white=1.0, mix_night=0.0,
        sun_energy=3.0, sun_color=(1.0, 1.0, 1.0), sun_elev=50.0, sun_az=200.0,
        haze_density=0.0, haze_color=(1.0, 1.0, 1.0),
    ),
    'blue_hour': dict(
        mix_white=0.0, mix_night=1.0,
        sun_energy=0.9, sun_color=(0.55, 0.65, 1.0), sun_elev=22.0, sun_az=120.0,
        haze_density=0.003, haze_color=(0.45, 0.55, 0.9),
    ),
}


def _sky(nt, horizon, zenith, strength, x):
    n, links = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    coord.location = (x - 800, 0)
    sep = n.new('ShaderNodeSeparateXYZ')
    sep.location = (x - 600, 0)
    links.new(coord.outputs['Generated'], sep.inputs['Vector'])
    rng = n.new('ShaderNodeMapRange')
    rng.location = (x - 400, 0)
    rng.inputs['From Min'].default_value = -0.02
    rng.inputs['From Max'].default_value = 0.55
    links.new(sep.outputs['Z'], rng.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.location = (x - 200, 0)
    ramp.color_ramp.elements[0].color = (*horizon, 1.0)
    ramp.color_ramp.elements[1].color = (*zenith, 1.0)
    links.new(rng.outputs['Result'], ramp.inputs['Fac'])
    bg = n.new('ShaderNodeBackground')
    bg.location = (x, 0)
    bg.inputs['Strength'].default_value = strength
    links.new(ramp.outputs['Color'], bg.inputs['Color'])
    return bg


class Rig:
    def __init__(self, scene):
        self.scene = scene
        world = bpy.data.worlds.new('tomswhy_world')
        world.use_nodes = True
        scene.world = world
        nt = world.node_tree
        nt.nodes.clear()
        n, links = nt.nodes, nt.links
        golden = _sky(nt, (1.0, 0.52, 0.28), (0.22, 0.32, 0.62), 0.65, 0)
        white = n.new('ShaderNodeBackground')
        white.inputs['Color'].default_value = (0.16, 0.30, 0.55, 1.0)  # blueprint blue
        white.inputs['Strength'].default_value = 1.0
        night = _sky(nt, (0.16, 0.19, 0.36), (0.015, 0.025, 0.08), 2.2, 0)
        self.mix_white = n.new('ShaderNodeMixShader')
        links.new(golden.outputs[0], self.mix_white.inputs[1])
        links.new(white.outputs[0], self.mix_white.inputs[2])
        self.mix_night = n.new('ShaderNodeMixShader')
        links.new(self.mix_white.outputs[0], self.mix_night.inputs[1])
        links.new(night.outputs[0], self.mix_night.inputs[2])
        out = n.new('ShaderNodeOutputWorld')
        links.new(self.mix_night.outputs[0], out.inputs['Surface'])
        self.haze = self._haze_volume(scene)

        sun_data = bpy.data.lights.new('sun', 'SUN')
        sun_data.angle = math.radians(2.5)
        self.sun = bpy.data.objects.new('sun', sun_data)
        scene.collection.objects.link(self.sun)

    @staticmethod
    def _haze_volume(scene, size=(260.0, 260.0, 70.0)):
        """Haze lives in a big box around the set, never on the world: since 4.2 EEVEE
        treats a world volume as infinitely deep, so any density blacks out sky and sun."""
        mat = bpy.data.materials.new('haze')
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        node_type = ('ShaderNodeVolumePrincipled'
                     if hasattr(bpy.types, 'ShaderNodeVolumePrincipled')
                     else 'ShaderNodePrincipledVolume')
        vol = nt.nodes.new(node_type)
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(vol.outputs[0], out.inputs['Volume'])
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, size[2] / 2 - 1.0))
        box = bpy.context.active_object
        box.name = 'haze_volume'
        box.scale = size
        box.data.materials.append(mat)
        box.visible_shadow = False
        return vol

    def apply(self, preset, frame):
        p = PRESETS[preset]
        step(self.mix_white.inputs[0], 'default_value', [(frame, p['mix_white'])])
        step(self.mix_night.inputs[0], 'default_value', [(frame, p['mix_night'])])
        step(self.haze.inputs['Density'], 'default_value', [(frame, p['haze_density'])])
        step(self.haze.inputs['Color'], 'default_value', [(frame, (*p['haze_color'], 1.0))])
        step(self.sun.data, 'energy', [(frame, p['sun_energy'])])
        step(self.sun.data, 'color', [(frame, p['sun_color'])])
        rot = (math.radians(90 - p['sun_elev']), 0.0, math.radians(p['sun_az']))
        step(self.sun, 'rotation_euler', [(frame, rot)])


def torch(name, location, collection, palette, light_power=60.0):
    """Wooden post with an emissive flame and a shadowless point light."""
    from .geo import cylinder, uv_sphere
    post = cylinder(f'{name}_post', 0.04, 1.0, collection, palette.wood, segments=8)
    post.location = (location[0], location[1], location[2] + 0.5)
    flame = uv_sphere(f'{name}_flame', 0.09, collection, palette.flame,
                      scale=(1, 1, 1.6), segments=12)
    flame.location = (location[0], location[1], location[2] + 1.12)
    ld = bpy.data.lights.new(f'{name}_light', 'POINT')
    ld.energy = light_power
    ld.color = (1.0, 0.55, 0.22)
    ld.shadow_soft_size = 0.15
    if hasattr(ld, 'use_shadow'):
        ld.use_shadow = False
    light = bpy.data.objects.new(f'{name}_light', ld)
    light.location = (location[0], location[1], location[2] + 1.3)
    collection.objects.link(light)
    return [post, flame, light]
