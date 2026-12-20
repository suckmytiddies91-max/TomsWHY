"""Tech demo 01 "The keystone": build the whole scene from demos/keystone/spec.json.

Run inside Blender (headless):
    blender -b --factory-startup -P pipeline/build_keystone.py -- --quality preview [--render] [--stills 45,135,225,330]

Outputs under renders/keystone/<quality>/: keystone.blend, frames/####.png, timings.json
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from tomswhy import geo  # noqa: E402
from tomswhy.anim import finalize, key, keys, step, visible_between  # noqa: E402
from tomswhy.characters import Person  # noqa: E402
from tomswhy.lighting import Rig, torch  # noqa: E402
from tomswhy.materials import Palette  # noqa: E402

# Arch dimensions (metres)
R_IN = 2.0          # intrados radius
DEPTH = 0.55        # radial thickness of the voussoirs
THICK = 0.9         # arch thickness front to back (Y)
N_STONES = 13       # odd, so there is a single keystone
KEY_INDEX = N_STONES // 2
PIER_H = 1.6        # springing height
PIER_W = 0.7
PITCH = 2 * (R_IN + DEPTH / 2)   # arch-to-arch spacing in the aqueduct (shared piers)
DECK_Z = PIER_H + R_IN + DEPTH   # top of the extrados
BLUEPRINT_X = 1000.0


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', default=os.path.join(REPO, 'demos', 'keystone', 'spec.json'))
    ap.add_argument('--quality', default='preview', choices=['preview', 'final'])
    ap.add_argument('--render', action='store_true', help='render the full animation')
    ap.add_argument('--stills', default='', help='comma-separated frames to render as stills')
    ap.add_argument('--out', default=os.path.join(REPO, 'renders', 'keystone'))
    return ap.parse_args(argv)


def reset_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    scene.name = 'keystone'
    return scene


def new_collection(scene, name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


# --------------------------------------------------------------------------- render setup
def setup_render(scene, spec, q):
    r = scene.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y = spec['resolution']
    r.resolution_percentage = int(q['scale'] * 100)
    r.fps = spec['fps']
    scene.frame_start = 1
    scene.frame_end = spec['frame_end']
    r.use_motion_blur = q['motion_blur']
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    ee = scene.eevee
    ee.taa_render_samples = q['samples']
    for attr, val in (('use_raytracing', q['raytracing']),
                      ('volumetric_tile_size', q['volume_tile']),
                      ('volumetric_samples', 32),
                      ('volumetric_end', 250.0),
                      ('use_shadows', True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except (TypeError, ValueError) as exc:
                print(f'[tomswhy] eevee.{attr} not set: {exc}')
    vs = scene.view_settings
    try:
        vs.view_transform = 'AgX'
        for look in ('AgX - Punchy', 'Punchy'):
            try:
                vs.look = look
                break
            except TypeError:
                continue
    except TypeError as exc:
        print(f'[tomswhy] view transform not set: {exc}')
    setup_bloom(scene)


def setup_bloom(scene):
    """Bloom on emissives through the compositor Glare node (EEVEE has no built-in bloom)."""
    try:
        ng = bpy.data.node_groups.new('tomswhy_comp', 'CompositorNodeTree')
        if hasattr(scene, 'compositing_node_group'):          # Blender 5.x
            ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
            scene.compositing_node_group = ng
            out = ng.nodes.new('NodeGroupOutput')
        else:                                                 # Blender 4.x fallback
            scene.use_nodes = True
            ng = scene.node_tree
            ng.nodes.clear()
            out = ng.nodes.new('CompositorNodeComposite')
        rl = ng.nodes.new('CompositorNodeRLayers')
        glare = ng.nodes.new('CompositorNodeGlare')
        for setter in (lambda: setattr(glare, 'glare_type', 'BLOOM'),
                       lambda: setattr(glare.inputs['Type'], 'default_value', 'Bloom')):
            try:
                setter()
            except (AttributeError, KeyError, TypeError):
                pass
        for name, val in (('Threshold', 1.0), ('Strength', 0.7), ('Size', 0.6)):
            if name in glare.inputs:
                try:
                    glare.inputs[name].default_value = val
                except TypeError:
                    pass
        ng.links.new(rl.outputs['Image'], glare.inputs['Image'])
        ng.links.new(glare.outputs['Image'], out.inputs[0])
    except Exception as exc:  # bloom is cosmetic: never fail the build over it
        print(f'[tomswhy] bloom compositor skipped: {exc!r}')


# --------------------------------------------------------------------------- environment
def build_ground(col, pal):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=400)
    ground = bpy.context.active_object
    ground.name = 'ground'
    for c in ground.users_collection:
        c.objects.unlink(ground)
    col.objects.link(ground)
    ground.location.z = -0.08
    tex = bpy.data.textures.new('ground_clouds', 'CLOUDS')
    tex.noise_scale = 18.0
    disp = ground.modifiers.new('undulate', 'DISPLACE')
    disp.texture = tex
    disp.strength = 0.25
    ground.data.materials.append(pal.ground)
    ground.data.shade_smooth()
    return ground


def build_grass(col, pal, density, area=((-12.0, 12.0), (-10.5, 4.0)), seed=11):
    """Thousands of tapered blades baked into one mesh (deterministic, iGPU friendly)."""
    rnd = random.Random(seed)
    (x0, x1), (y0, y1) = area
    count = int((x1 - x0) * (y1 - y0) * density)
    verts, faces = [], []
    for _ in range(count):
        cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if abs(abs(cx) - PITCH / 2) < PIER_W / 2 and abs(cy) < THICK / 2:
            continue  # inside a pier
        for _b in range(5):
            ang = rnd.uniform(0, math.tau)
            h = rnd.uniform(0.12, 0.3)
            lean = rnd.uniform(0.15, 0.5)
            dx, dy = math.cos(ang), math.sin(ang)
            sx, sy = -dy * 0.011, dx * 0.011
            bx, by = cx + rnd.uniform(-0.05, 0.05), cy + rnd.uniform(-0.05, 0.05)
            mx, my, mz = bx + dx * lean * h * 0.4, by + dy * lean * h * 0.4, h * 0.55
            tx, ty, tz = bx + dx * lean * h, by + dy * lean * h, h
            i = len(verts)
            verts += [(bx - sx, by - sy, 0), (bx + sx, by + sy, 0),
                      (mx + sx * .6, my + sy * .6, mz), (mx - sx * .6, my - sy * .6, mz),
                      (tx, ty, tz)]
            faces += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    me = bpy.data.meshes.new('grass')
    me.from_pydata(verts, [], faces)
    me.materials.append(pal.grass)
    obj = bpy.data.objects.new('grass', me)
    col.objects.link(obj)
    print(f'[tomswhy] grass: {count} tufts, {len(faces)} faces')
    return obj


# --------------------------------------------------------------------------- arch assets
def arch_stones(col, mat, x_offset=0.0, prefix='arch', piers=('L', 'R'), keystone=True):
    """Voussoirs and pier courses of one arch centred at x_offset. Returns (stones, piers)."""
    stones = []
    step_a = math.pi / N_STONES
    for i in range(N_STONES):
        if i == KEY_INDEX and not keystone:
            continue
        a0 = i * step_a
        s = geo.voussoir(f'{prefix}_v{i:02d}', R_IN, R_IN + DEPTH, a0, a0 + step_a, THICK, col, mat)
        s.location += Vector((x_offset, 0, PIER_H))
        stones.append(s)
    blocks = []
    courses = 4
    ch = PIER_H / courses
    for side in piers:
        sx = x_offset + (PITCH / 2 if side == 'R' else -PITCH / 2)
        for k in range(courses):
            b = geo.box(f'{prefix}_pier{side}{k}', (PIER_W, THICK + 0.05, ch - 0.01), col, mat,
                        origin=(sx, 0, ch * (k + 0.5)))
            blocks.append(b)
    return stones, blocks


def build_centring(col, pal):
    root = bpy.data.objects.new('centring_root', None)
    col.objects.link(root)
    rib = geo.arc_ribbon('centring_rib', R_IN, 0.16, THICK * 0.85, 0.0, math.pi, col, pal.wood)
    rib.parent = root
    rib.location = (0, 0, PIER_H)
    for x in (-1.3, 0.0, 1.3):
        top = PIER_H + math.sqrt(R_IN ** 2 - x ** 2) - 0.16
        post = geo.cylinder(f'centring_post_{x:+.1f}', 0.07, top, col, pal.wood, segments=10)
        post.parent = root
        post.location = (x, 0, top / 2)
    return root


def build_scaffold(col, pal, top_z):
    parts = [geo.box('scaffold_deck', (1.7, 0.95, 0.12), col, pal.wood, bevel=0.02,
                     origin=(0, 1.05, top_z - 0.06))]
    for x in (-0.75, 0.75):
        for y in (0.65, 1.45):
            p = geo.cylinder(f'scaffold_post_{x:+.2f}_{y:.2f}', 0.06, top_z, col, pal.wood, 10)
            p.location = (x, y, top_z / 2)
            parts.append(p)
    return parts


def build_blueprint(col, pal):
    """Clay copy of the finished arch with load arrows (shot 3)."""
    stones, blocks = arch_stones(col, pal.clay, x_offset=BLUEPRINT_X, prefix='bp')
    floor = geo.box('bp_floor', (40, 40, 0.1), col, pal.blueprint_floor, bevel=0,
                    origin=(BLUEPRINT_X, 0, -0.05))
    rm = R_IN + DEPTH / 2
    y = -THICK / 2 - 0.12
    arrows = []
    for side, sgn in (('L', -1), ('R', 1)):
        pts = []
        for deg in range(90, -1, -5):
            a = math.radians(deg)
            pts.append((BLUEPRINT_X + sgn * math.cos(a) * rm, y, PIER_H + math.sin(a) * rm))
        pts.append((BLUEPRINT_X + sgn * rm, y, 0.35))
        line = geo.path_curve(f'bp_thrust_{side}', pts, col, pal.arrow, bevel_depth=0.06)
        head = geo.cone(f'bp_head_{side}', 0.17, 0.0, 0.3, col, pal.arrow, 16)
        head.location = (BLUEPRINT_X + sgn * rm, y, 0.3)
        head.rotation_euler = (math.pi, 0, 0)
        arrows.append((line, head))
    load = geo.path_curve('bp_load', [(BLUEPRINT_X, y, 6.4), (BLUEPRINT_X, y, DECK_Z + 0.55)],
                          col, pal.arrow, bevel_depth=0.07)
    load_head = geo.cone('bp_load_head', 0.2, 0.0, 0.35, col, pal.arrow, 16)
    load_head.location = (BLUEPRINT_X, y, DECK_Z + 0.4)
    load_head.rotation_euler = (math.pi, 0, 0)
    return arrows, (load, load_head), floor


def build_aqueduct_extras(col, pal, n_side=6):
    """Neighbouring arches, deck and torches for the reveal (shot 4)."""
    objs = []
    for k in range(1, n_side + 1):
        for sgn in (-1, 1):
            xo = sgn * k * PITCH
            stones, blocks = arch_stones(col, pal.stone, x_offset=xo, prefix=f'aq{sgn * k:+d}',
                                         piers=('R',) if sgn > 0 else ('L',))
            objs += stones + blocks
    for k in range(-n_side, n_side + 1):
        xp = k * PITCH + PITCH / 2
        if k < n_side:
            objs.append(geo.box(f'aq_spandrel{k:+d}', (0.9, THICK, DECK_Z - PIER_H - 0.9), col,
                                pal.stone, origin=(xp, 0, (DECK_Z + PIER_H + 0.9) / 2)))
    length = (2 * n_side + 1) * PITCH
    objs.append(geo.box('aq_deck', (length, THICK + 0.1, 0.45), col, pal.stone,
                        origin=(0, 0, DECK_Z + 0.225)))
    for k in range(-n_side, n_side + 1):
        objs += torch(f'aq_torch{k:+d}', (k * PITCH, -THICK / 2 - 0.05, DECK_Z + 0.45), col, pal)
    # ground torches at alternate piers light the lower half of the reveal
    for k in range(-n_side, n_side, 2):
        xp = k * PITCH + PITCH / 2
        objs += torch(f'aq_gtorch{k:+d}', (xp, -THICK / 2 - 0.9, 0.0), col, pal,
                      light_power=150.0)
    return objs


# --------------------------------------------------------------------------- cameras
def build_camera(scene, col, shot):
    c = shot['camera']
    data = bpy.data.cameras.new(f'cam_{shot["id"]}')
    data.sensor_fit = 'AUTO'
    cam = bpy.data.objects.new(f'cam_{shot["id"]}', data)
    col.objects.link(cam)
    if c.get('ortho'):
        data.type = 'ORTHO'
        keys(data, 'ortho_scale', [(f, v) for f, v in c['ortho_scale']])
        cam.rotation_euler = tuple(math.radians(a) for a in c['rotation_deg'])
    else:
        data.lens = c['lens']
        tgt = bpy.data.objects.new(f'tgt_{shot["id"]}', None)
        col.objects.link(tgt)
        keys(tgt, 'location', [(f, tuple(v)) for f, v in c['target']])
        con = cam.constraints.new('TRACK_TO')
        con.target = tgt
        con.track_axis = 'TRACK_NEGATIVE_Z'
        con.up_axis = 'UP_Y'
        data.dof.use_dof = True
        data.dof.focus_object = tgt
        data.dof.aperture_fstop = c['fstop']
    keys(cam, 'location', [(f, tuple(v)) for f, v in c['path']])
    m = scene.timeline_markers.new(shot['id'], frame=shot['frames'][0])
    m.camera = cam
    return cam


# --------------------------------------------------------------------------- animation
def animate_construction(stones, blocks, keystone):
    # pier courses rise from the ground in the first 20 frames
    for k, b in enumerate(sorted(blocks, key=lambda o: o.location.z)):
        f = 1 + (k // 2) * 4
        if f > 1:
            key(b, 'scale', (1, 1, 0.0), 1, 'CONSTANT')
        key(b, 'scale', (1, 1, 0.0), f)
        key(b, 'scale', (1, 1, 1), f + 5)
    # voussoirs arrive in pairs from both springings toward the crown
    pairs = []
    for i in range(KEY_INDEX):
        pairs.append((stones[i], stones[N_STONES - 1 - i]))
    for k, pair in enumerate(pairs):
        f = 14 + k * 11
        for s in pair:
            home = s.location.copy()
            key(s, 'scale', (0, 0, 0), 1, 'CONSTANT')
            key(s, 'scale', (0, 0, 0), f - 1, 'CONSTANT')
            key(s, 'scale', (1, 1, 1), f + 3)
            key(s, 'location', tuple(home + Vector((0, 0, 1.1))), f)
            key(s, 'location', tuple(home - Vector((0, 0, 0.03))), f + 9)
            key(s, 'location', tuple(home), f + 12)
    # keystone: held above its slot, lowered in shot 2
    home = keystone.location.copy()
    held = home + Vector((0, 0.08, 0.42))
    key(keystone, 'location', tuple(held), 1)
    key(keystone, 'location', tuple(held), 100)
    key(keystone, 'location', tuple(home - Vector((0, 0, 0.04))), 122)
    key(keystone, 'location', tuple(home), 126)


def animate_apprentice(app, platform_z):
    app.place(1, (0, 0.95, platform_z), 0.0)
    hold = dict(arm_L=(-72, 0, -12), arm_R=(-72, 0, 12), torso=(0, 0, 0), head=(-8, 0, 0))
    app.pose(1, **hold)
    app.pose(100, **hold)
    # lower the keystone: lean in, arms down
    app.pose(124, arm_L=(-40, 0, -14), arm_R=(-40, 0, 14), torso=(12, 0, 0), head=(-18, 0, 0))
    # proud beat
    app.pose(138, arm_L=(-10, 0, -8), arm_R=(-10, 0, 8), torso=(0, 0, 0), head=(5, 0, 0))
    # the centring drops at 150: flinch hard
    app.pose(148, arm_L=(-10, 0, -8), arm_R=(-10, 0, 8), torso=(0, 0, 0), head=(5, 0, 0))
    app.pose(154, arm_L=(-165, 0, -35), arm_R=(-165, 0, 35), torso=(-14, 0, 0), head=(20, 0, 0))
    # mouth: closed, gasp on the drop, small relieved "o" at the peek
    key(app.mouth, 'scale', (1.0, 0.5, 0.45), 148)
    key(app.mouth, 'scale', (1.2, 0.6, 1.5), 154)
    key(app.mouth, 'scale', (1.2, 0.6, 1.5), 168)
    key(app.mouth, 'scale', (0.7, 0.5, 0.8), 176)
    app.pose(166, arm_L=(-165, 0, -35), arm_R=(-165, 0, 35), torso=(-14, 0, 0), head=(20, 0, 0))
    # peek: it holds
    app.pose(176, arm_L=(-60, 0, -20), arm_R=(-25, 0, 10), torso=(6, 0, 0), head=(-25, 0, 0))
    key(app.root, 'scale', (1, 1, 1), 150)
    key(app.root, 'scale', (1.04, 1.04, 0.9), 154)
    key(app.root, 'scale', (1, 1, 1), 160)


def animate_centring(root):
    key(root, 'location', (0, 0, 0), 149)
    key(root, 'rotation_euler', (0, 0, 0), 149)
    key(root, 'location', (0.15, 0, -0.25), 153)
    key(root, 'location', (0.4, 0, -4.2), 162)
    key(root, 'rotation_euler', (0, math.radians(-8), 0), 162)


def animate_workers(workers):
    routes = [
        ((7.5, -3.5, 0), (2.9, -1.3, 0), 1, 70),
        ((-8.0, -2.5, 0), (-3.1, -1.2, 0), 6, 78),
        ((9.0, -1.0, 0), (3.4, -0.4, 0), 12, 88),
        ((-9.5, -4.5, 0), (-3.6, -1.9, 0), 18, 90),
    ]
    for w, (a, b, f0, f1) in zip(workers, routes):
        d = Vector(b) - Vector(a)
        heading = math.degrees(math.atan2(d.x, -d.y))
        w.walk(a, b, f0, f1, heading, carry=True)


# --------------------------------------------------------------------------- main
def objects_of(prefix):
    return [o for o in bpy.data.objects if o.name.startswith(prefix)]


def build(spec, q):
    scene = reset_scene()
    setup_render(scene, spec, q)
    end = spec['frame_end']
    pal = Palette()
    env = new_collection(scene, 'environment')
    hero = new_collection(scene, 'hero_arch')
    chars = new_collection(scene, 'characters')
    bp = new_collection(scene, 'blueprint')
    aq = new_collection(scene, 'aqueduct')
    cams = new_collection(scene, 'cameras')

    rig = Rig(scene)
    for shot in spec['shots']:
        rig.apply(shot['lighting'], shot['frames'][0])
        cam = build_camera(scene, cams, shot)
        if shot['frames'][0] == 1:
            scene.camera = cam

    build_ground(env, pal)
    build_grass(env, pal, q['grass_density'])

    stones, blocks = arch_stones(hero, pal.stone)
    keystone = stones[KEY_INDEX]
    animate_construction(stones, blocks, keystone)
    centring = build_centring(hero, pal)
    animate_centring(centring)
    platform_z = 3.33
    scaffold = build_scaffold(hero, pal, platform_z)

    app = Person('apprentice', chars, pal, pal.tunic_oat, scarf=pal.scarf_teal)
    animate_apprentice(app, platform_z)
    workers = []
    for i in range(4):
        w = Person(f'worker{i}', chars, pal, pal.tunic_oat if i % 2 else pal.tunic_red,
                   scale=0.96 + 0.03 * i)
        block = geo.box(f'worker{i}_carried', (0.36, 0.3, 0.26), chars, pal.stone,
                        origin=(0, -0.42, 0.32))
        block.parent = w.torso
        block.location = (0, -0.42, 0.32)
        workers.append(w)
    animate_workers(workers)

    arrows, (load, load_head), _floor = build_blueprint(bp, pal)
    for line, head in arrows:
        line.data.bevel_factor_mapping_end = 'SPLINE'
        keys(line.data, 'bevel_factor_end', [(1, 0.0), (200, 0.0), (240, 1.0)])
        keys(head, 'scale', [(1, (0, 0, 0)), (238, (0, 0, 0)), (244, (1, 1, 1))])
    load.data.bevel_factor_mapping_end = 'SPLINE'
    keys(load.data, 'bevel_factor_end', [(1, 0.0), (184, 0.0), (196, 1.0)])
    keys(load_head, 'scale', [(1, (0, 0, 0)), (194, (0, 0, 0)), (198, (1, 1, 1))])

    extras = build_aqueduct_extras(aq, pal)

    # visibility per shot
    for o in extras:
        visible_between(o, 271, end, end)
    for o in objects_of('worker'):
        visible_between(o, 1, 90, end)
    for o in objects_of('centring') + scaffold + objects_of('apprentice'):
        visible_between(o, 1, 270, end)
    finalize()
    scene.frame_set(1)
    return scene


def install_timer(out_dir):
    times, state = [], {}

    def pre(scene, *_):
        state['t'] = time.perf_counter()

    def post(scene, *_):
        times.append({'frame': scene.frame_current,
                      'seconds': round(time.perf_counter() - state['t'], 2)})
        with open(os.path.join(out_dir, 'timings.json'), 'w') as fh:
            secs = [t['seconds'] for t in times]
            json.dump({'frames': times, 'count': len(secs),
                       'mean_s': round(sum(secs) / len(secs), 2)}, fh, indent=1)

    bpy.app.handlers.render_pre.append(pre)
    bpy.app.handlers.render_post.append(post)


def main():
    args = parse_args()
    with open(args.spec, encoding='utf-8') as fh:
        spec = json.load(fh)
    q = spec['quality'][args.quality]
    out_dir = os.path.join(args.out, args.quality)
    os.makedirs(os.path.join(out_dir, 'frames'), exist_ok=True)
    t0 = time.perf_counter()
    scene = build(spec, q)
    print(f'[tomswhy] scene built in {time.perf_counter() - t0:.1f}s')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, 'keystone.blend'))
    install_timer(out_dir)
    if args.stills:
        for f in [int(x) for x in args.stills.split(',') if x.strip()]:
            scene.frame_set(f)
            scene.render.filepath = os.path.join(out_dir, 'stills', f'still_{f:04d}.png')
            bpy.ops.render.render(write_still=True)
            print(f'[tomswhy] still {f} done')
    if args.render:
        scene.render.filepath = os.path.join(out_dir, 'frames', '')
        bpy.ops.render.render(animation=True)
    print('[tomswhy] done')


if __name__ == '__main__':
    main()
