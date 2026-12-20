# Technical demonstration 01: "The keystone"

Status: **built and rendered 2026-12-20; awaiting owner review.** Approved by the owner (decision card, 2026-12-20).

## Purpose

Prove, in about 12 seconds of finished vertical video, that a script-driven Blender pipeline reaches the reference's level of quality before we build a complete short. It is a test of the pipeline, not an episode.

## Content (original, not from the reference)

A Roman-era stone arch being built, then the aqueduct it belongs to. Four shots, about 3 s each:

| # | Shot | What it proves |
|---|---|---|
| 1 | *Ground hero*, golden hour: workers carry stones; the arch rises course by course on wooden centring | Procedural construction (`build_progress`), crowd instancing, grass foreground, haze |
| 2 | *Character close*: the Apprentice slots in the keystone, knocks out the wooden support and flinches. The arch holds. | Stylised character design, rig, readable comic acting |
| 3 | *Top-down blueprint mode*: in-world arrows show the load flowing round the arch into the piers | Diagram mode inside the 3D world |
| 4 | *Pull-back reveal*, blue hour: a line of torch-lit arches across a valley | Lighting preset change, emissive bloom, scale reveal |

Captions (Rubik Black, word pops, colour roles) are synced to a hand-written timing file. No narration audio is needed for the demo. Optionally, after a separate approval, one ElevenLabs take of about 600 credits tests voice and timestamp sync.

## Success criteria

1. Side-by-side with reference stills, judged by you: lighting, materials, characters and camera feel "same league".
2. The whole clip rebuilds from one command and one YAML scene spec, with no manual Blender steps.
3. EEVEE render time ≤ 5 s per frame at 1080×1920 on your PC (≈360 frames ≈ 30 min). Measure and record it.
4. Caption pops land within ±3 frames of their cue.
5. All assets are CC0 or our own, logged in `kb/tools-inventory.md`.

## What it needs from you

1. **Approval to install Blender 5.2 LTS** (free, about 400 MB) on your Windows PC, plus the free MPFB 2 extension.
2. **Your GPU model and VRAM** (Windows: Task Manager → Performance → GPU).
3. How I run it on your PC. Recommended: a Remote Control session in a TOMSWHY folder you choose, so I can render and measure directly. Alternative: I prepare everything and you run one command.
4. Optional: approval to install Blender in the cloud container too, for scene building and CPU test frames.

The demo uses only CC0 motion (Quaternius) and no Adobe account. Mixamo is left for the real pipeline.

## Effort

About two working sessions to build: lighting presets, the arch and aqueduct Geometry Nodes assets, one character, the caption tool and the scene spec. Render time on top.

## Results (2026-12-20)

Output on the owner's PC: `TomsWHY\renders\keystone\final\keystone_final.mp4` (1080×1920, 30 fps, 12.0 s) and `...\preview\keystone_preview.mp4`.
One command: `run_demo.ps1 -Quality final` builds the scene from `demos/keystone/spec.json`, renders, captions and encodes.

| Criterion | Result |
|---|---|
| 2. One command, no manual steps | **Met** |
| 3. EEVEE ≤ 5 s/frame at 1080×1920 | **Nearly met**: mean 5.95 s (min 4.05, max 13.5 incl. warm-up); 360 frames in 35.9 min on the Iris Xe laptop; no thermal slowdown |
| 4. Caption pops within ±3 frames of cue | Met against the timing file; narration sync untested (no ElevenLabs audio yet) |
| 5. Assets CC0 or our own | **Met** (all procedural; Rubik font OFL) |
| 1. "Same league" as the reference | **Owner to judge** |

Bugs found and fixed: world volume blacks out EEVEE renders (haze moved to a volume box); Python-inserted keys ignore the interpolation preference in 5.2 (constant keys set via the action channelbag); `ShaderNodePrincipledVolume` renamed `ShaderNodeVolumePrincipled` in 5.x.

Known weaknesses (checked against style guide §12):
- Golden-hour foreground goes murky and the arch casts no clear hard shadow.
- The Apprentice is tiny in the opening shot; only one clear comic beat (the flinch); a carrier is half cut off at the frame edge.
- The problem line lands at 3.05 s, just after the 3 s target.
- Primitive "toy" characters prove posing and acting but are well below the reference's character quality. The production cast needs real character design (see `kb/tech-evaluation.md` risk 1).
- "A hundred carry a river" is unsourced demo copy, not for use in a real short.
