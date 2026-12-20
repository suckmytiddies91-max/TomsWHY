# Technical demonstration 01: "The keystone"

Status: **proposal, awaiting approval.** Nothing has been built or installed.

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
