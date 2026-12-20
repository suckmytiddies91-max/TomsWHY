# TOMSWHY narrator: ElevenLabs proposal

**Standing rule (owner, 2026-12-20): ElevenLabs is the only narration provider. No other text-to-speech tool is used, including for drafts.**

Status: **proposal, awaiting approval.** No account action, API call or credit use has happened.
Researched 20 December 2026. Prices: [pricing](https://www.elevenlabs.io/pricing), [API pricing](https://elevenlabs.io/pricing/api), [models](https://elevenlabs.io/docs/overview/models.md), [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4), [Voice Design cost](https://elevenlabs.io/docs/help-center/product/voices/voice-design/how-much-does-voice-design-cost.md), [timestamps API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps/llms.txt).

## 1. Persona brief

"The friend who has read every history book and can't stop grinning about it."

- Fast but never rushed: 3.4–3.8 words/s (the reference measures 3.7), crisp consonants, clean pauses before punchlines.
- Dry, understated humour; deadpan on the dark jokes; a lift of genuine delight on the payoff.
- Conversational second person ("you"), not a trailer voice, not a lecturer.
- Accent: **British English, mid-30s, warm and dry (approved 2026-12-20).** Directions considered:
  - A. British English, mid-30s, warm and dry (recommended: distinctive in a field of American explainers, and suits deadpan delivery).
  - B. American English, late 20s, bright and energetic (closer to the typical Shorts sound).

## 2. Voice source

| Option | Pros | Cons |
|---|---|---|
| **Voice Design** (`eleven_ttv_v4`, text prompt → 3 candidate voices per generation) — recommended | Unique to TOMSWHY; nobody else can use it | Costs credits per generation; may need 2–4 rounds |
| Voice Library (shared community voices) | Free to audition in the browser; proven voices | Other channels may use the same voice |

Note: I cannot listen to audio. You will choose the voice by ear; I will prepare the prompts, preview text and a scoring sheet.

## 3. Model and settings

- **Model: Eleven v4** (`eleven_v4`), ElevenLabs' newest and most expressive model, with audio tags such as `[laughing]`, `[sigh]`, `[whispering]` (the docs say tag-following is "not yet reliable", so use sparingly).
- v4 has **Stability** and **Similarity** sliders only; Style and Speed are not available and SSML is not supported. Pacing is controlled through script punctuation and sentence length. Risk: the reference pace is fast; if the designed voice reads slower than ~3.5 words/s, options are Eleven v3 (has a Speed setting) or a mild time-stretch (≤8%) in ffmpeg. Test this in the voice-design round.
- Starting settings: Stability 0.40–0.50 (lower = more expressive), Similarity 0.75. Tune once, then freeze in `config/narrator.yaml`.
- Output: MP3 44.1 kHz 128 kbps (available on Starter). WAV needs the Pro plan, which we don't need.
- Timing: the `/with-timestamps` endpoint returns per-character start and end times, which drive caption pops and visual cues. Whether v4 supports it must be confirmed on the first call; if not, fall back to Eleven v3, or time the existing ElevenLabs audio locally with free WhisperX (word timing only, at no credit cost; it never generates speech).
- Fallback model: Eleven v3 (`eleven_v3`, $0.08 per 1k characters, 5,000-character limit per request, enough for one short).

## 4. Credit estimate

Assumes 1 credit per character for v4 (the same as v3/v2). The v4 rate is not on the pricing page; confirm in your account before the first generation.

| Activity | Characters | Credits |
|---|---|---|
| Voice Design: 3–4 generations with a ~350-character preview script | ~1,400 | ~1,400–2,000 |
| Tech demo narration: ~40 words, 3 takes | ~700 | ~700 |
| **Setup total** | | **≈2,100–2,700** |
| One 60 s short: ~230 words ≈ 1,300 characters (reference scripts run 1,100–1,400) × 3 full takes + ~5 line re-records | ~4,500 | **≈4,500–5,000** |

| Plan | Price | Credits/month | Shorts per month after setup |
|---|---|---|---|
| Free | $0 | 10k | not usable: commercial use is limited |
| **Starter (recommended to begin)** | $6 ($1 first month) | 30k | ≈5 in month one, ≈6 after |
| Creator | $22 ($11 first month) | 121k | ≈24 |

Upgrade to Creator only when output passes ~6 shorts a month.

## 5. Approval needed before any of this happens

1. ~~Accent direction~~ approved: British, warm and dry.
2. Plan: Starter subscription (you create it; I never handle payment).
3. API key: you create it and store it in `.env` on your PC (never in Git), and approve each generation batch with its credit estimate.
