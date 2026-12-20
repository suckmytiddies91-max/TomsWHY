"""One command for tech demo 01: build the scene, render, caption and encode.

    python pipeline/make_demo.py --quality preview            # full low-res video
    python pipeline/make_demo.py --quality preview --stills 45,135,225,330
    python pipeline/make_demo.py --quality final

Any Python 3.10+ works, including Blender's bundled one:
    tools\\blender-5.2\\5.2\\python\\bin\\python.exe TomsWHY\\pipeline\\make_demo.py ...

Blender is found via --blender, $TOMSWHY_BLENDER, or ../tools/blender-5.2/blender(.exe)
next to the repository. ffmpeg must be on PATH (or pass --ffmpeg).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import captions  # noqa: E402


def find_blender(explicit):
    cands = [explicit, os.environ.get('TOMSWHY_BLENDER')]
    tools = os.path.join(os.path.dirname(REPO), 'tools', 'blender-5.2')
    cands += [os.path.join(tools, 'blender.exe'), os.path.join(tools, 'blender'),
              shutil.which('blender')]
    for c in cands:
        if c and os.path.exists(c):
            return c
    sys.exit('Blender not found: pass --blender or set TOMSWHY_BLENDER')


def run(cmd, **kw):
    print('>', ' '.join(f'"{c}"' if ' ' in c else c for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quality', default='preview', choices=['preview', 'final'])
    ap.add_argument('--stills', default='')
    ap.add_argument('--skip-render', action='store_true', help='reuse existing frames')
    ap.add_argument('--blender')
    ap.add_argument('--ffmpeg', default=shutil.which('ffmpeg') or 'ffmpeg')
    args = ap.parse_args()

    spec_path = os.path.join(REPO, 'demos', 'keystone', 'spec.json')
    with open(spec_path, encoding='utf-8') as fh:
        spec = json.load(fh)
    out_dir = os.path.join(REPO, 'renders', 'keystone', args.quality)
    os.makedirs(out_dir, exist_ok=True)
    blender = find_blender(args.blender)

    t0 = time.perf_counter()
    if not args.skip_render:
        cmd = [blender, '-b', '--factory-startup', '--python-exit-code', '1',
               '-P', os.path.join(HERE, 'build_keystone.py'), '--',
               '--quality', args.quality]
        cmd += ['--stills', args.stills] if args.stills else ['--render']
        run(cmd)
    render_s = time.perf_counter() - t0
    if args.stills:
        print(f'stills done in {render_s:.0f}s -> {os.path.join(out_dir, "stills")}')
        return

    # captions + encode, run inside out_dir so the filter graph needs no Windows paths
    fonts = os.path.join(out_dir, 'fonts')
    os.makedirs(fonts, exist_ok=True)
    shutil.copy(os.path.join(REPO, 'assets', 'fonts', 'Rubik-Black.ttf'), fonts)
    captions.main(spec_path, os.path.join(out_dir, 'captions.ass'))
    w, h = spec['resolution']
    vf = (f'scale={w}:{h}:flags=lanczos,vignette=angle=PI/5,'
          'subtitles=captions.ass:fontsdir=fonts')
    video = f'keystone_{args.quality}.mp4'
    run([args.ffmpeg, '-y', '-framerate', str(spec['fps']), '-i', os.path.join('frames', '%04d.png'),
         '-vf', vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
         '-preset', 'slow', '-movflags', '+faststart', video], cwd=out_dir)
    print(f'done: {os.path.join(out_dir, video)} (render {render_s / 60:.1f} min)')


if __name__ == '__main__':
    main()
