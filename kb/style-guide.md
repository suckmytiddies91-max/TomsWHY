# TOMSWHY visual style guide

Version 0.1, **draft for approval**. Derived from `kb/reference-analysis/romans-fortress.md`.
Once approved, every short is reviewed against the checklist in §12. Change this file only through the decision log (`kb/decisions.md`).

## 1. Identity in one paragraph

TOMSWHY shows how things were built and why they work: stylised, toy-like 3D people in big, atmospheric, cinematic worlds, where **the explanation is constructed on screen** one problem at a time. It looks like a premium animated film shot by a documentary crew: warm, readable and a little cheeky. It is never flat 2D, never motion graphics, never stock footage, and never the TOMSFIN look.

## 2. Format

| Item | Standard |
|---|---|
| Aspect / resolution | 9:16, 1080×1920 master (render at 1080×1920, never upscale from 720) |
| Frame rate | 30 fps |
| Length | 45–75 s (story decides) |
| Colour management | Blender AgX view transform, sRGB output; grade in-render, not in post |
| Safe areas | Keep faces and key action between 12% and 58% of frame height; captions own 60–72%; bottom 18% and right 12% are covered by platform UI |

## 3. Story grammar (how a TOMSWHY short is built)

1. **Hook (0–3 s)**: a visible danger, absurdity or question in the very first frame. No titles, no logo.
2. **Escalation ladder**: problem → build the solution → a new problem caused by the solution or the enemy → build the fix. One rung every 5–8 s, six to nine rungs per short.
3. **Earn the term**: show the object first, then name it (key-term colour), optionally with a one-line aside (etymology, number).
4. **Comic beats**: at least two, situational, landing on a cut (a character ignoring the "impressive" defence, a disproportionate consequence). Humour never mocks real victims.
5. **System reveal**: zoom out to show how the pieces fit (top-down / blueprint mode).
6. **Payoff (last 8–12 s)**: a scale or time jump that reframes everything (micro → macro, then → now). End on the reveal line, not on a call to action.
7. Point of view: second person ("you") where it fits; the viewer is the engineer.

## 4. Characters

- **Proportions**: 6–6.5 heads tall (a touch chunkier than the reference), large hands and feet, big readable heads.
- **Faces**: simple, caricatured, expressive mouths and brows; eyes visible at medium distance. No realistic skin detail.
- **Shading**: matte "painted vinyl" look: Principled BSDF, roughness 0.55–0.7, subtle subsurface on skin only, no pores.
- **Clothing**: flat colours, one pattern maximum, slight edge bevels so silhouettes catch light.
- **Faction colour rule**: every group in a story gets one dominant, saturated colour that reads at 20 px tall. Neutral labourers wear beige/oatmeal. Maximum three faction colours per short.
- **Acting**: pose-to-pose, broad, readable in silhouette. Hold key poses 6–10 frames. Crowds use offset cycles and 3–5 variants per rig so no two neighbours move identically.
- **Recurring character (proposal, not decided)**: "the Apprentice", one everyman who appears in every short, tries the obvious solution and gets it wrong first. It gives the channel a recognisable face.

## 5. Environments and construction

- Readable, uncluttered worlds: a strong ground plane, one or two landmark features (river, hill, tree line), haze for depth.
- Foreground texture (grass blades, dirt clods, stones) in ground-level shots, always.
- **Construction is the explanation**: every build stage is a procedural parameter (`build_progress 0→1`) so stages can grow on cue in the same framing. Standard reveal types: rise from the ground, place piece by piece, wipe-on along a path, time-lapse.
- Diagram modes live inside the 3D world: clay/blueprint mode (white matte override plus dark linework), in-world measurement lines and labels, ghosted "future" geometry. No flat 2D overlays except captions.

## 6. Materials

- Default to rough, matte surfaces; specular highlights reserved for metal, water and wet ground.
- Procedural or CC0 PBR textures (Poly Haven) at moderate scale: texture should read as "dirt" or "stone" without photographic noise.
- Emissives (torches, windows, lava, sparks) are the only things allowed to bloom.

## 7. Lighting and time of day

Lighting follows story time and changes at least twice per short. Presets live in the asset library:

| Preset | Key | Fill/sky | Atmosphere |
|---|---|---|---|
| `day_clear` | warm sun 45°, soft shadows | blue sky HDRI | light haze |
| `golden_hour` | low orange sun, long shadows | pink/orange sky | orange haze, sun glow |
| `blue_hour` | none | deep blue sky | cool fog, emissives on |
| `moon_night` | cool moonlight | dark blue, dense stars, oversized moon | ground fog, torch bloom |
| `blueprint` | flat even light | white | none |

Always: volumetric haze for depth separation, gentle vignette, bloom only on emissives.

## 8. Camera

- Lenses: 18–24 mm for ground-level scale shots, 35–50 mm for character beats, 85 mm+ for compressed crowd lines.
- **Every shot moves** (push, drift, orbit, track or crane); speed eased in and out; no static frames longer than 1 s.
- Shot vocabulary:
  - *Ground hero*: camera 30–60 cm above ground, foreground texture filling the lower third.
  - *Wall track*: shoulder height alongside a line, vanishing point on the upper third.
  - *Top-down*: straight down or 70°+ for every spatial explanation.
  - *Worm's-eye*: comedic or dramatic emphasis, used once per short at most.
  - *Pull-back reveal*: final payoff, continuous climb with no cut.
- Average shot length 1.5–2.5 s. Hard cuts by default; a dip to black only for a time jump.
- Depth of field on close shots (f/2.8–4 equivalent); motion blur always on.

## 9. Captions

- Font: **Rubik Black** (SIL OFL), all caps. Our own choice, deliberately different from the reference's.
- Size: main word cap height ≈ 4.2% of frame height (≈ 80 px at 1920). White `#FFFFFF`, 6 px dark outline `#1A1410` at 85% opacity plus a soft drop shadow.
- Position: centred, baseline at 66% of frame height; move up to 40% only if action occupies the caption band.
- 1–3 words per card, maximum 16 characters per line, two lines maximum.
- Word pop: each word enters at 70% scale and 60% opacity and eases to 100% in 4 frames, timed to the word's start from the narration timestamps.
- Colour roles:
  - Key term: **TOMSWHY amber `#FFB534`**, held while the object is on screen.
  - Turn/continuation ("SO", "THEN", "NOW"): mint `#5BE3B4`.
  - Problem ("BUT", "EXCEPT", "PROBLEM"): coral `#FF5E5B`.
  - Numbers: amber, always shown as numerals ("5,000", "200 FT").
- No emoji, no full-sentence subtitles.

## 10. Narration and sync

Script rules come from `kb/reference-analysis/scripts.md`.

- Target pace 3.4–3.8 words/s (≈205–230 wpm, the reference measures 3.7). Scripts of 200–260 words for 55–70 s.
- Sentences average 10–14 words; one verb per visual action, because each verb is a shot.
- Structure: naive-action hook, then a So/But ladder (4–6 rungs), show then name, a late twist, the real-world name withheld until the end, then a dry present-day button.
- Science topics may use the mystery variant: odd fact, why, how it was built, result, reframing line.
- Two to six physical numbers per short, at least one with a scale analogy.
- Humour: at most one affectionate British insult per short, aimed at the viewer-engineer, never at real groups; deadpan on dark outcomes.
- Closing line is our own formula, not the reference's "Congratulations, you've built…".
- The visual change happens **on the word** that names it (±3 frames).
- Punchlines land on a cut; leave 6–10 frames of silence before the final reveal line.
- Narrator persona: see `kb/narrator.md`.

## 11. Sound (to be finalised after listening to the reference)

- Music bed under the whole short, ducked under narration; a lift for the payoff.
- Sound effects for every physical action (digging, impacts, crowd), kept subtle.

## 12. Quality checklist (applied at review gate 5)

- [ ] Hook visible in frame 1; first problem stated by 3 s
- [ ] A rung of the ladder every 5–8 s; at least two comic beats
- [ ] Every named term is shown before it is named
- [ ] Average shot length ≤ 2.5 s; every shot moves
- [ ] At least two lighting presets; haze and bloom present
- [ ] Factions readable at thumbnail size
- [ ] Captions in the safe band, colour roles correct, synced within ±3 frames
- [ ] No flat 2D graphics except captions
- [ ] Payoff is a scale or time reveal in the final 12 s
- [ ] Every factual claim has a source in the episode's research file
