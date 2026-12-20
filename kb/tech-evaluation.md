# Production technology evaluation

Status: **findings for review. No pipeline is selected yet.** Nothing has been installed.
Researched 20 December 2026. Licence and price facts are linked in `kb/tools-inventory.md`.

## 1. What the reference demands of the renderer

From `kb/reference-analysis/romans-fortress.md`: soft global illumination, volumetric haze, emissive bloom, dense grass, crowds of hundreds to thousands of animated people, progressive construction, top-down diagram modes, depth of field and motion blur, all at 1080×1920 with a cut every ~2 s (≈35 shots per short).

The reference's look (Lumen-style soft GI, foliage, crowds) is most likely Unreal Engine 5. That is a guess from the stills, not a known fact. We can reach the same look with either engine below.

## 2. Options compared

Scores are 1 (poor) to 5 (excellent) for our use: automated, scripted, small team, vertical shorts.

| Criterion | Blender 5.2 LTS (EEVEE, Cycles for hero shots) | Unreal Engine 5 (Lumen + Movie Render Queue) | Godot 4 / three.js |
|---|---|---|---|
| Visual quality for this style | 4: EEVEE ray tracing, volumetrics and bloom get close; Cycles matches or beats UE for stills | 5: Lumen GI, foliage and crowds out of the box | 2–3 |
| Animation and rigging | 5: full DCC, NLA, drivers, Rigify | 4: Sequencer, Control Rig; character import still goes through a DCC | 2 |
| Procedural construction and crowds | 5: Geometry Nodes (build-progress attributes, instancing thousands, node physics in 5.2) | 4: PCG framework, Mass crowds; heavier setup | 2 |
| Automation | 5: whole app headless from Python (`blender -b -P`), on Windows or Linux, no GPU needed for previews | 3: Python is editor-only; headless rendering works but is fragile and Windows-centric | 4 |
| Render speed (1080×1920, estimates to verify) | EEVEE ~1–5 s/frame on a mid-range NVIDIA GPU, so ~0.5–2.5 h per short; Cycles ~30–120 s/frame (hero shots only) | ~2–8 s/frame with MRQ anti-aliasing, similar per short | fast, lower quality |
| Asset reuse and versioning | 4: assets are files plus Python; text-diffable scene specs; asset libraries ship as extensions (5.3) | 2: binary `.uasset` files need Git LFS; projects are 50–150 GB | 4 |
| Hardware | Any GPU with 8 GB+ VRAM; CPU fallback works | NVIDIA RTX class with 8–12 GB+, ~150 GB disk, Windows | low |
| Licence and cost | GPL; renders are ours with no restriction; free | Free for linear content; no seat licence below $10M company revenue (UE 5.9 EULA) | MIT, free |
| Long-term maintainability | 5: LTS releases with 2-year support, stable Python API, one-person maintainable | 3: large engine upgrades break projects; Epic controls terms | 3 |

Not considered further: AI video generators (inconsistent characters and geometry, no control over construction, per-second credit costs) and Unity (no advantage over the two leaders for linear content).

## 3. Recommendation, to confirm with the technical demo

**Blender 5.2 LTS driven entirely by Python**, EEVEE as the default renderer and Cycles for a few hero frames, with these supporting tools:

- **Scene specs as text**: each episode is a YAML file of shots (camera move, lighting preset, assets, build cues, caption words). A Python builder turns it into Blender scenes, so a whole short can be rebuilt with one command and reviewed in Git.
- **Geometry Nodes asset library**: earthworks, walls, palisades, tents, stone courses, crowds, measurement lines, blueprint mode. Each exposes `build_progress` and a seed.
- **Characters**: MPFB 2 bases (CC0 output) restyled into our proportions, Rigify rigs, motion from Mixamo (free, royalty-free; needs an Adobe ID) and the Quaternius CC0 library, and hand-keyed comedy poses.
- **Captions**: generated from ElevenLabs character timestamps into an ASS subtitle file, burned in with ffmpeg/libass (word pop via ASS transforms), in Rubik Black.
- **Assembly**: ffmpeg for encode and mix.

Why Blender over Unreal: Unreal still wins on out-of-the-box lighting. Blender wins on everything that decides whether the studio scales: full headless automation, text-based reproducible scenes, small footprint, stable LTS, and no binary-asset Git problems. The demo must show that EEVEE closes the visual gap. If it does not, the fallback is Blender for assets and animation with Unreal as the renderer, which keeps all the automation work reusable.

## 4. Risks and limitations

1. **Character quality is the hardest part to automate.** The reference's characters are likely hand-modelled or bought. Free tools give us bases and motion; a consistent cast of 4–6 stylised characters will need manual sculpt and design time once, then reuse. Paid alternative: Reallusion Character Creator + ActorCore (one-off licences, faster, more polished). Decide after the demo.
2. **Grass and crowds cost render time.** Thousands of instanced animated characters plus volumetrics can push EEVEE past VRAM. Mitigation: low-poly crowd LODs and baked animation textures for distant crowds.
3. **Hardware (measured 2026-12-20): the render PC is an HP EliteBook 840 G10 laptop with integrated Intel Iris Xe graphics (~2 GB shared memory), i7-1355U, 32 GB RAM.** EEVEE runs headless without errors (default cube at 1080×1920: ~2 s per frame after a one-off ~24 s shader compile). Estimated real scenes: 15–60 s per frame, so roughly 1.5–6 h for the 12 s demo and far longer for a full short. **Measured on Keystone frames at final quality** (1080×1920, 64 samples, ray tracing, motion blur, ~19k grass tufts): about 9 s per warm frame (range 5.6–13.9 s), plus ~70 s of one-off shader compiling. Extrapolated: ~1 h for the 12 s demo, ~4.5 h for a 60 s short of similar complexity, 8–15 h for richer shorts; laptops also throttle under long loads. Workable for a few shorts a week; a bottleneck beyond that.
4. **Rendering runs on your PC.** The cloud container here has no GPU. I can build and test scenes here, but final renders need your machine (or a paid GPU cloud, not recommended yet).
5. **Mixamo depends on Adobe** keeping a free service running. Mitigation: archive every animation we download inside the asset library with its licence note.
6. **The reference was only seen as stills;** narration, music and sound notes are still missing.
