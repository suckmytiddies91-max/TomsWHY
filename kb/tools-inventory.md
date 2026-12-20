# Tools, dependencies, licences and costs

Status legend: **proposed** (not installed), **approved**, **installed**, **rejected**.
Nothing below is installed or subscribed yet. Update this file whenever a tool is added, upgraded or dropped.

## Core production

| Tool | Role | Licence (commercial use) | Cost | Runs | Status | Source |
|---|---|---|---|---|---|---|
| Blender 5.2.6 LTS | Modelling, animation, Geometry Nodes, EEVEE/Cycles rendering, Python automation | GPL; rendered output is ours without restriction | Free | Local: `Desktop\Tomswhy\tools\blender-5.2` (portable zip, SHA-256 verified) | **installed 2026-12-20** | [Blender 5.2 LTS](https://www.phoronix.com/news/Blender-5.2-Released), [5.3 features](https://80.lv/articles/blender-5-3-has-finally-arrived) |
| Python 3.12 + uv | Pipeline scripts, episode builder | PSF / MIT-Apache | Free | Local + cloud | proposed | — |
| ffmpeg (with libass) | Caption burn-in, audio mix, encode | LGPL/GPL build | Free | Local (ffmpeg 9.1, already on PC) + cloud | installed | — |
| Git + GitHub (private repo) | Versioning, review | — | Free tier | Cloud | in use | — |

## Characters and animation

| Tool | Role | Licence | Cost | Status | Source |
|---|---|---|---|---|---|
| MPFB 2 (MakeHuman for Blender) | Base human meshes and rigs | Plugin GPL; models and assets CC0 | Free | proposed | [MakeHuman licence](https://static.makehumancommunity.org/about/license.html), [Blender extension](https://extensions.blender.org/add-ons/mpfb/) |
| Rigify (bundled with Blender) | Character rigs | GPL (ships with Blender) | Free | proposed | — |
| Mixamo | Auto-rig and motion library | Royalty-free in commercial projects; needs Adobe ID; Adobe-controlled service | Free | proposed | [Mixamo FAQ](https://helpx.adobe.com/au/creative-cloud/faq/mixamo-faq.html), [overview](https://app.cinevva.com/guides/free-character-animations-rigging) |
| Quaternius animation library | Extra motions | CC0 (free tier) | Free | proposed | [overview](https://app.cinevva.com/guides/free-character-animations-rigging) |
| *Paid alternative:* Reallusion Character Creator + ActorCore | Faster polished characters and mocap | Commercial licence | One-off, several hundred USD (to price if needed) | not proposed yet | — |

## Assets, fonts, audio

| Tool | Role | Licence | Cost | Status |
|---|---|---|---|---|
| Poly Haven | HDRIs, PBR textures, models | CC0 | Free | proposed |
| Kenney | Simple props | CC0 | Free | proposed |
| Rubik (Google Fonts) | Caption font | SIL OFL | Free | proposed |
| Freesound (CC0 filter only) | Sound effects | CC0 when filtered | Free | proposed |
| YouTube Audio Library | Music beds | Free for YouTube use | Free | proposed |

## External services

| Service | Role | Plan / cost | Usage limits | Status | Source |
|---|---|---|---|---|---|
| ElevenLabs | Narration (TTS with character timestamps) | Starter $6/mo (30k credits, commercial licence) or Creator $22/mo (121k credits). Free plan has only limited commercial use, so it is unsuitable. | ≈1,000 credits per minute of narration on standard models; Flash/Turbo half price | **awaiting approval, no account action taken** | [pricing](https://www.elevenlabs.io/pricing), [API pricing](https://elevenlabs.io/pricing/api), [models](https://elevenlabs.io/docs/overview/models.md), [timestamps API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps/llms.txt) |
| Unreal Engine 5 (fallback only) | Renderer if Blender falls short | Free for linear content; no seat licence below $10M revenue | — | not proposed unless the demo fails | [UE 5.9 EULA news](https://www.gamingonlinux.com/2026/12/epic-games-get-more-generous-with-the-new-unreal-engine-5-9-eula/), [EULA](https://www.unrealengine.com/eula/unrealengine) |

## Recurring cost summary (proposed)

| Item | Monthly |
|---|---|
| ElevenLabs Starter (≈6 shorts/month) or Creator (≈24 shorts/month) | $6 or $22 |
| Everything else | $0 |
| Electricity for local GPU rendering | not tracked |

## Credentials

- All keys live in a `.env` file outside Git (see `.env.example`) or in the Windows Credential Manager. `.env` is in `.gitignore`.
- No credential has been requested, stored or used yet.

## Render hardware

| Machine | GPU | CPU | RAM | Notes |
|---|---|---|---|---|
| HP EliteBook 840 G10 (owner's PC) | Intel Iris Xe integrated, ~2 GB shared | i7-1355U 10C/12T | 32 GB | EEVEE works headless; expected bottleneck for full shorts |
