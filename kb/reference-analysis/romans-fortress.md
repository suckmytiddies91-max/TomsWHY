# Reference analysis: "How Romans built a new fortress every single night"

Status: analysis complete, awaiting review
Source: third-party YouTube Short supplied by the owner (not ours; used only as a quality benchmark, never reproduced)
File: 720×1280, 30 fps, H.264, 67.1 s, AAC stereo

## Method and its limits

- Frames were sampled once per second (67 stills) plus six full-resolution detail frames and an automatic scene-cut pass (ffmpeg `scene > 0.25`).
- **Audio was not heard.** Narration wording comes from the burned-in captions visible in the stills; pacing is inferred from how often captions change. Music, sound effects and the narrator's voice are not analysed. Someone should listen once and add notes to §10.
- Contact sheets are kept outside Git in the project files at `reference/romans-fortress/` (third-party frames, not for redistribution).

## 1. Story structure (beat map)

The short is a second-person "you are the commander" escalation ladder: each solution creates a new problem, and every answer is shown being built.

| Time | Beat | Function |
|---|---|---|
| 0–3 s | Night. A barbarian raises an axe over a sleeping legionary: "If you fall asleep in enemy land…" | Hook: danger + stakes in the first frame |
| 3–7 s | "So" 5,000 soldiers dig a ditch; "the dirt becomes a wall" | First solution, shown as construction |
| 7–9 s | A Gaul strolls casually up the "pile of dirt" | Comic counter-problem |
| 9–13 s | Sharpened stakes; "but the enemy" pulls them out; tie them together | Second solution → counter → fix |
| 16–19 s | Sunset dolly along the wall: "This is a VALLUM… the word *wall* comes from" | Named-term payoff + etymology aside |
| 20–24 s | Night; aerial of torch-lit camp; enemy "runs" at the gate | Scale reveal, new threat |
| 25–31 s | Top-down: gate gets a curved hook; attackers must turn, shield on the wrong side: "a CLAVICULA" | Spatial explanation from above |
| 32–40 s | Javelins over the wall → tents 200 ft back ("interval") | In-world measurement overlay |
| 41–45 s | Night attack chaos → every camp is laid out "the exact same" → blueprint view | System-level insight |
| 46–50 s | Guard "falls asleep" → "friends beat [him] to death" | Dark-comedy beat (worm's-eye shot) |
| 50–55 s | "Congratulations, you've built a ROMAN CAMP." Tear it down, march all day, again | False ending / loop |
| 56–66 s | Time-lapse: tents → houses → stone → walls → the ditch becomes a street ("Graben") → "You've built VIENNA." | Macro payoff: micro→macro, past→present |

Takeaways:
- About eight problem→solution cycles in 67 s: one every 6–8 s.
- Every new term is earned: problem first, object built, then the name in yellow.
- Two jokes are situational (the stroll up the wall, the beating) rather than verbal puns.
- The ending reframes everything ("you've built Vienna") and rewards rewatching.

## 2. Edit rhythm

- About 35 distinct shots in 67 s, **one cut every ~1.9 s** on average. Hard cuts dominate; an occasional dip to black (at ~2 s) separates time jumps.
- No shot stays static: every shot has a slow push, drift, orbit or tracking move.
- Captions change on almost every 1 fps sample, so 1–3 words are on screen at a time. Measured narration pace from the supplied script: 249 words in 67 s ≈ **3.7 words/s (≈223 wpm)** (see `scripts.md`).

## 3. Characters

- Stylised, slightly caricatured humans about 6.5–7 heads tall. Big noses, wide expressive mouths (screaming, yawning, gaping), simple hair masses.
- Matte "clay/vinyl toy" skin, no pores or subsurface detail, flat-coloured clothes with a single fabric pattern at most (tartan trousers).
- **Factions read by colour at thumbnail size**: Romans = red tunic, silver segmented armour, red shield with yellow emblem; Gauls = orange hair, green tartan, shirtless or green tunic; labourers/support = beige tunics.
- Acting is broad and pose-driven: arms up with axe, hands behind back while strolling, sprinting with shield. Faces read at a distance.
- Crowds are many instances of a few rigs (hundreds to thousands), staggered in animation offset.

## 4. Environments and construction

- Large flat grassland with real grass blades in the foreground, a distant tree line, river and gentle hills. Clean, uncluttered and readable.
- Earthworks are smooth displaced meshes with a noisy brown dirt texture; stakes and tents are simple wood/canvas assets.
- **Progressive construction**: ditch → bank → stake palisade → gate hook → tents → full camp → stone town → modern city. Each stage adds visibly to the previous one, often in the same framing.
- Diagram modes live inside the world: a white "blueprint" render of the camp (45 s) and a thin measurement line labelled "200 ft" (35 s).

## 5. Materials, lighting and atmosphere

- Mostly rough, matte materials; specular only on metal armour, water and torch-lit surfaces.
- **Lighting follows story time**: moonlit night (cool blue, huge stylised moon, dense starfield) → bright day → golden sunset (low sun, long shadows, orange haze) → dusk → night with torches → hazy morning aerial → blue hour city.
- Soft global illumination, long soft shadows, strong bloom on torches and windows, volumetric haze and ground fog that separate depth layers, gentle vignette.
- Lots of depth of field in close shots, motion blur on fast moves.

## 6. Camera

- Ground-level wide lens with dirt or grass filling the lower third. It makes the earthworks feel huge.
- Shoulder-height tracking alongside walls and lines of soldiers (vanishing-point compositions).
- Top-down and steep aerial shots whenever the explanation is spatial (gate hook, tent spacing, camp grid).
- Worm's-eye comedic shot for the punishment beat.
- Final reveal is a pull-back/flyover that keeps climbing; the scale change is the payoff.
- Subjects sit in the upper-middle; the caption band at ~65% height is kept clear of key action.

## 7. Captions

- All caps, geometric sans in a heavy weight (Montserrat ExtraBold/Black look), white with a soft dark drop shadow, centred horizontally, caption centre at ~62–68% of frame height.
- 1–3 words per card, two lines at most. The current word is full size; the next word appears smaller and dimmer, then pops to full size as it is spoken.
- Colour coding: **key term yellow** (sampled ≈ `#F0CC30`: VALLUM, CLAVICULA, ROMAN CAMP, VIENNA), **"SO" green** (story continues), **"BUT" red/pink** (a problem arrives).

## 8. Narration-to-visual sync

- The visual changes on the word that names it ("DIG A DITCH" over digging; "PULL OUT" over stakes coming out).
- Named terms hold on screen while the object is in frame.
- Jokes land on a cut: the setup line ends, the next shot is the punchline.

## 9. What we take and what we leave

Take: escalation ladder, construction as explanation, colour-coded factions, time-of-day lighting arc, in-world diagrams, caption rhythm and colour logic, the macro payoff.
Leave: their characters, their topic, their exact caption styling. TOMSWHY uses its own characters, palette accents and caption treatment (see `kb/style-guide.md`).

## 10. To add after listening

- Narrator voice character, pitch and energy:
- Music style and where it drops out:
- Sound effects density:
- Measured words per second: 3.7 (from the script, not by ear)
