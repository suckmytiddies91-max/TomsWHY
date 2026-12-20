# TOMSWHY: working rules for Claude

TOMSWHY is a YouTube Shorts studio for stylised cinematic 3D explanations of history, engineering, science and architecture. It is fully independent of TOMSFIN: never modify TOMSFIN files and never share mutable dependencies with it.

## Read first
- `kb/style-guide.md`: the visual quality benchmark (approved version only binds work)
- `kb/decisions.md`: what is approved and what is still pending
- `kb/tools-inventory.md`: tools, licences, costs
- `kb/feedback-log.md`: accumulated owner feedback

## Approval gates (never skip one without explicit written approval)
1. Topic selection and research
2. Script
3. Storyboard and visual plan
4. Production and animation
5. Quality review and iterations (checklist in style guide §12)
6. Final approval
7. Thumbnail, metadata and publication-ready export

## Hard rules
- Narration uses ElevenLabs only; never another text-to-speech tool.
- No ElevenLabs generation, credit use, subscription or paid API call without explicit approval of that batch and its credit estimate.
- Ask before installing major software, configuring external services, using credentials or adding any paid dependency.
- Credentials live only in `.env` (git-ignored) or the OS credential store. Never commit them.
- Every factual claim needs a source recorded in the episode's research file.
- Record every approved decision in `kb/decisions.md` and every piece of owner feedback in `kb/feedback-log.md`.
- Third-party reference media stays out of Git.
