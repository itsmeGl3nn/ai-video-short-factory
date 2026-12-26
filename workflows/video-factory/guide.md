# G-Edge talking explainer in Codex

For a private narrated mascot video, follow the [Talking Explainer guide](../core/talking_explainer/README.md) and [private job policy](README.md). Keep a single job ID and one approved take per line. Planning or reviewing an idea never starts a job. Use BO App Explainer for app walkthroughs.

## Write the brief

Use [the 15-second brief](briefs/turns-15.json) as a starting point. Select `renderer` = `hyperframes` for the private word-caption route. Specify the approved final CTA as the final heading. The spoken CTA belongs in the exact script. Optional `exactLength` enforces the requested duration rounded to 30 fps. Set pauses between 0 and 5 seconds. Allow a pause of at least 0.3 seconds to measure the resting mouth.

- Choose from the [animation styles](../core/animation-styles.md) before storyboarding. The default `"styleIds": [2, 4, 30]` describes the teacher image, pose changes and kinetic captions. ID 5 covers motion graphics such as chart reveals. Check the selected visual criteria in both layouts.
- For Stickman Animation add 39 to the style IDs and set `"stickman": "think"` on at least one scene. Choose wave, walk, run, jump, think, point, shrug or celebrate. The character uses the illustration panel alongside the teacher. Omit points, image and takeaway on that scene. The teacher's pose is independent.
- Each scene needs an ID, short title, exact English text and optionally a project pose, a local image, illustrative points or a takeaway. For turning points use `focus` = `peak` or `dip`. Avoid unsupported classic candle overlays in this route. Use the classic workflow for those.
- Catalog text matches and attached recordings remain private. Missing audio stops preview. Use the existing attach or voice-quote flow. Only explicitly confirmed quotes may invoke the paid SDK. Do not run onboarding or post a video as part of a preview.
- Keep the G-Edge teacher. Mouth changes are based on measured audio, with fitted overlays and deterministic blinks. They approximate speech. Word times come from local English faster-whisper. Review any script mismatch before changing the take. For other languages select and validate an appropriate local model first.

## Accept or repair

Both outputs must pass the same frame count, exact word highlight and visible presenter at each tested word, deterministic seeking, slide layout, contrast, audio, transcript and caption checks. Inspect the rendered files for clarity and listen to the narration. The HTML is a silent picture track. FFmpeg copies that picture and adds AAC once. The Studio structure advisory reflects the single GSAP timeline. Edit the source and re-render after changes.

Under each revision, keep `scene-sheet.json`, `vo-words.json`, `captions.srt`, both editable layouts, per-layout check logs, `presenter-check.json`, `checks.json` and `sync-check.json`. SRT is scene-level. The burned-in caption highlights follow individual words. Report a failing scene, time and check. Preserve earlier jobs. Private approval and publication are separate.

## Local runtime

The original package and license remain in Obsidian. `tools/setup_explainer_skills.py` checks its import hashes and builds a project copy under `.factory/kit/skills` using the current helper paths. It also installs the local HyperFrames references under `.agents/skills`. In a dedicated PowerShell session, dot-source `tools/explainer-env.ps1` before running the adapted helpers. The project environment avoids network fallback and uses the model in `.factory/models/faster-whisper-base.en`. Use `tools/setup_explainer_skills.py --check` with the launcher interpreter for offline verification. Keep changes to helper paths in the setup script. Unrelated plugin caches and user settings stay untouched.

Dependency versions live in `requirements-explainer.txt`, `.factory/js/package-lock.json` and each job's runtime manifest. The local PyAV compatibility directory takes precedence over the original wheel because the newer decoder rejects a faster-whisper argument. HyperFrames background removal loads its own versioned runtime under `.factory/cache/optional`. Never assume an installation on another machine has passed these checks.
