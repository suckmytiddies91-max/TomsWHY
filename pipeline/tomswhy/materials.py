"""Material library: the TOMSWHY "painted vinyl" look (style guide §4 and §6).

Rough, matte surfaces; specular only on metal; emissives are the only things that bloom.
"""
import bpy


def _new(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    return mat, nt, bsdf


def _set(bsdf, name, value):
    sock = bsdf.inputs.get(name)
    if sock is not None:
        sock.default_value = value


def flat(name, color, roughness=0.62, subsurface=0.0, metallic=0.0):
    """Single-colour matte material (characters, cloth, wood)."""
    mat, nt, bsdf = _new(name)
    _set(bsdf, 'Base Color', (*color, 1.0))
    _set(bsdf, 'Roughness', roughness)
    _set(bsdf, 'Metallic', metallic)
    if subsurface:
        _set(bsdf, 'Subsurface Weight', subsurface)
        _set(bsdf, 'Subsurface Radius', (0.4, 0.15, 0.08))
        _set(bsdf, 'Subsurface Scale', 0.02)
    return mat


def noisy(name, color_a, color_b, scale=4.0, roughness=0.8, bump=0.25, detail=6.0,
          per_object=0.0):
    """Two-tone procedural surface (stone, dirt, grass ground).

    per_object > 0 varies brightness per object (e.g. each stone a slightly different tone).
    """
    mat, nt, bsdf = _new(name)
    n, links = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = detail
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*color_a, 1.0)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (*color_b, 1.0)
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    color_out = ramp.outputs['Color']
    if per_object:
        info = n.new('ShaderNodeObjectInfo')
        rng = n.new('ShaderNodeMapRange')
        rng.inputs['To Min'].default_value = 1.0 - per_object
        rng.inputs['To Max'].default_value = 1.0 + per_object
        links.new(info.outputs['Random'], rng.inputs['Value'])
        hsv = n.new('ShaderNodeHueSaturation')
        links.new(color_out, hsv.inputs['Color'])
        links.new(rng.outputs['Result'], hsv.inputs['Value'])
        color_out = hsv.outputs['Color']
    links.new(color_out, bsdf.inputs['Base Color'])
    _set(bsdf, 'Roughness', roughness)
    if bump:
        b = n.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        links.new(noise.outputs['Fac'], b.inputs['Height'])
        links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def emissive(name, color, strength):
    mat, nt, bsdf = _new(name)
    _set(bsdf, 'Base Color', (*color, 1.0))
    _set(bsdf, 'Emission Color', (*color, 1.0))
    _set(bsdf, 'Emission Strength', strength)
    return mat


def grass_blade(name, root=(0.06, 0.12, 0.02), tip=(0.32, 0.45, 0.12)):
    """Blades darken towards the root; translucency-free to stay cheap on iGPUs."""
    mat, nt, bsdf = _new(name)
    n, links = nt.nodes, nt.links
    geo = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    links.new(geo.outputs['Generated'], sep.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*root, 1.0)
    ramp.color_ramp.elements[1].color = (*tip, 1.0)
    links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _set(bsdf, 'Roughness', 0.7)
    return mat


class Palette:
    """Named materials shared by every scene. Created once per .blend."""

    def __init__(self):
        self.skin = flat('skin', (0.80, 0.52, 0.38), roughness=0.55, subsurface=0.15)
        self.hair = flat('hair_brown', (0.18, 0.09, 0.04), roughness=0.7)
        self.eye_white = flat('eye_white', (0.92, 0.92, 0.9), roughness=0.3)
        self.pupil = flat('pupil', (0.02, 0.02, 0.02), roughness=0.2)
        self.mouth = flat('mouth', (0.25, 0.04, 0.04), roughness=0.6)
        self.tunic_oat = flat('tunic_oatmeal', (0.72, 0.62, 0.45), roughness=0.8)
        self.tunic_red = flat('tunic_red', (0.62, 0.06, 0.05), roughness=0.75)
        self.scarf_teal = flat('apprentice_teal', (0.03, 0.45, 0.45), roughness=0.7)
        self.leather = flat('leather', (0.22, 0.12, 0.06), roughness=0.6)
        self.wood = noisy('wood', (0.30, 0.17, 0.08), (0.45, 0.28, 0.14),
                          scale=12.0, roughness=0.75, bump=0.15)
        self.stone = noisy('stone_sandstone', (0.50, 0.40, 0.29), (0.74, 0.63, 0.47),
                           scale=5.0, roughness=0.93, bump=0.6, per_object=0.14)
        self.ground = noisy('ground_grass', (0.10, 0.17, 0.04), (0.20, 0.28, 0.07),
                            scale=0.08, roughness=0.95, bump=0.1, detail=8.0)
        self.grass = grass_blade('grass_blade')
        self.clay = flat('blueprint_clay', (0.95, 0.95, 0.93), roughness=0.9)
        self.blueprint_floor = flat('blueprint_floor', (0.10, 0.22, 0.45), roughness=0.95)
        self.arrow = emissive('arrow_amber', (1.0, 0.62, 0.12), 2.2)
        self.flame = emissive('torch_flame', (1.0, 0.45, 0.12), 40.0)
