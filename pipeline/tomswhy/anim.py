"""Keyframe helpers that work with Blender 5's layered actions.

Keys are inserted with the default (Bezier) interpolation. Keys that must switch
instantly are recorded by step() and converted to CONSTANT by finalize(), which reaches
the F-curves through the action's channelbag (Action.fcurves was removed in Blender 5.0,
and keys inserted from Python ignore the interpolation preference in 5.2).
"""
import contextlib

import bpy


@contextlib.contextmanager
def interpolation(kind):
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = kind
    try:
        yield
    finally:
        prefs.keyframe_new_interpolation_type = old


def key(owner, path, value, frame, interp='BEZIER', index=-1):
    """Set owner.<path> = value and keyframe it at frame."""
    target = owner
    attr = path
    if '.' in path:
        head, attr = path.rsplit('.', 1)
        for part in head.split('.'):
            target = getattr(target, part)
    setattr(target, attr, value)
    with interpolation(interp):
        target.keyframe_insert(attr, frame=frame, index=index)


def keys(owner, path, frames_values, interp='BEZIER'):
    for frame, value in frames_values:
        key(owner, path, value, frame, interp)


_CONSTANT = []  # (id_data, data_path) to convert in finalize()


def step(owner, path, frames_values):
    """Keys that switch instantly (lighting presets, visibility)."""
    keys(owner, path, frames_values, interp='CONSTANT')
    target, attr = owner, path
    if '.' in path:
        head, attr = path.rsplit('.', 1)
        for part in head.split('.'):
            target = getattr(target, part)
    _CONSTANT.append((target.id_data, target.path_from_id(attr)))


def _fcurves(id_data):
    ad = getattr(id_data, 'animation_data', None)
    if ad is None or ad.action is None:
        return []
    action = ad.action
    if hasattr(action, 'fcurves') and not hasattr(ad, 'action_slot'):
        return list(action.fcurves)          # Blender 4.x
    try:
        from bpy_extras import anim_utils
        bag = anim_utils.action_get_channelbag_for_slot(action, ad.action_slot)
        return list(bag.fcurves) if bag else []
    except (ImportError, AttributeError):
        curves = []
        for layer in action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(ad.action_slot)
                if bag:
                    curves += list(bag.fcurves)
        return curves


def finalize():
    """Make every step() key constant. Call once after all animation is built."""
    wanted = {}
    for id_data, path in _CONSTANT:
        wanted.setdefault(id_data, set()).add(path)
    changed = 0
    for id_data, paths in wanted.items():
        for fc in _fcurves(id_data):
            if fc.data_path in paths:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
                    changed += 1
    missing = sum(len(p) for p in wanted.values())
    print(f'[tomswhy] constant keys: {changed} keyframes on {missing} channels')
    _CONSTANT.clear()
    return changed


def visible_between(obj, first, last, scene_end):
    """Render obj only for frames first..last (inclusive)."""
    pairs = []
    if first > 1:
        pairs.append((1, True))
    pairs.append((first, False))
    if last < scene_end:
        pairs.append((last + 1, True))
    for frame, hidden in pairs:
        obj.hide_render = hidden
        obj.keyframe_insert('hide_render', frame=frame)
        obj.hide_viewport = hidden
        obj.keyframe_insert('hide_viewport', frame=frame)
    obj.hide_render = False
    obj.hide_viewport = False
