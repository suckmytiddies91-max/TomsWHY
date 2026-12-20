"""Keyframe helpers that work with Blender 5's layered actions.

Interpolation is chosen at insert time through the user preference, so we never touch
Action.fcurves (removed from the public API in Blender 5.0).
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


def step(owner, path, frames_values):
    """Keys that switch instantly (lighting presets, visibility)."""
    keys(owner, path, frames_values, interp='CONSTANT')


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
