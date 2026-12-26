# AI Video Factory

Start new jobs with [the unified operator guide](docs/unified-factory.md) and the project skill `$video-factory`. Use `.\scripts\video.ps1 list` for local job status. The examples below still work for legacy projects.

# AI Video Short Factory

**What if the basketball hoop could dodge?** In the [sample script](workflows/shorts-factory/briefs/shorts-hoop.json), the hoop dodges two shots, falls for a pump fake, and finally lets the ball through. Then the scoreboard dodges the point.

The script doubles as a shot list. Seven beats specify dialogue, action and duration. The factory turns those 26 seconds into a vertical animation, timed captions, a thumbnail and draft post copy for human review.

| Follow a beat through the code | What happens |
| --- | --- |
| [Validate](workflows/shorts-factory/shorts/production.py) | Check the sport, actions, timing and visual styles before creating a render job. |
| [Time the dialogue](workflows/shorts-factory/shorts/sound.py) | Collect word boundaries from speech. The optional [talking presenter](workflows/core/talking_explainer/) uses the same timing for mouth movement and pauses. |
| [Animate](workflows/shorts-factory/shorts/arena.js) | Three.js draws the arena at a given timestamp. Remotion can render a single frame for the cover or the entire sequence. |
| [Review](workflows/shorts-factory/shorts/orchestrator.py) | Check the encoded video and file hashes before copying the package to a local review folder. Rendering stops there. |

## Try the sample

Use Python 3.12 with NumPy installed. Run these commands from the repository root. No account, API key or video assets are needed to validate the script.

~~~powershell
python -m pip install numpy
python scripts/factory.py new short dodge-demo
python scripts/factory.py validate short dodge-demo
~~~

Edit `assets/projects/shorts/dodge-demo/brief.json` and validate again. Try changing the first action to `teleport` to see the validator reject it. Restore `dodge` before rendering. Use a fresh name for each new project.

For a full render on Windows, install Node.js, PowerShell 7, an English (US) system voice, FFmpeg and FFprobe. Set `HYPERFRAMES_BROWSER_PATH` to a local Chrome Headless Shell executable. Run `npm ci`, then `python scripts/factory.py render short dodge-demo`. Review the files under `Final Output/shorts/dodge-demo/`. The optional Codex CLI can draft scripts from a custom pitch. The sample uses a supplied script and local speech.

The public source includes the directed explainer workflow for reference. Its private artwork, recordings, voice adapters and workstation configuration stay local. Use the Shorts sample above for a standalone run.

## Run the offline tests

With NumPy, Pillow, FFmpeg and FFprobe installed, run `python -m unittest discover -s tests`. The suite uses temporary files and simulated external services. It checks cases such as missing recordings, a changed video after review and a failed upload with an uncertain outcome.

## Which factory do I use?

| Request | Start here | Local delivery |
|---|---|---|
| Directed explainer, G-Edge, FVG or market structure, including vertical edits | [AI Video Factory](workflows/video-factory/README.md) | `Final Output/video/<slug>/` |
| Trend-driven, automated 9:16 content | [AI Shorts Factory](workflows/shorts-factory/SHORTS_FACTORY.md) | `Final Output/shorts/<slug>/` |
| Common tools, review and art direction | [Core contracts](workflows/core/contracts-base.md) · [Animation styles](workflows/core/animation-styles.md) | [Shared assets](assets/shared/README.md) |

From Windows PowerShell in the project root, use a fresh lowercase slug. Edit the generated `brief.json` before validating. The starter examples use existing local materials.

~~~powershell
.\scripts\factory.ps1 new video lesson-demo
.\scripts\factory.ps1 validate video lesson-demo
.\scripts\factory.ps1 render video lesson-demo

.\scripts\factory.ps1 new short comedy-demo
.\scripts\factory.ps1 validate short comedy-demo
.\scripts\factory.ps1 render short comedy-demo
~~~

Both render commands stop at private files. A successful Short still requires operator review, a named destination and separate release authorization. No background job starts here.

For [faceless US lifestyle comedy](workflows/shorts-factory/SHORTS_FACTORY.md#faceless-us-lifestyle-and-everyday-comedy), use `tools/shorts.ps1 ideas --niche lifestyle` and `tools/shorts.ps1 draft <slug> --niche lifestyle --rank 1`. Validate and render the Short as above. Use `tools/shorts.ps1 eligibility` for local Studio Earn progress.

## Stickman Animation

Use [$stickman-animation](.agents/skills/stickman-animation/SKILL.md) for round-headed characters with expressive faces, illustrated outfits and thin jointed limbs. Style 39 uses a [shared drawing routine](workflows/core/stickman.js).

Start a [vertical skit](workflows/shorts-factory/SHORTS_FACTORY.md#stickman-animation) with `scripts/factory.ps1 new short my-stick-story --stickman`. For [directed lessons](workflows/video-factory/guide.md#write-the-brief), add 39 to the existing style IDs and set `"stickman": "point"` on a scene with an empty illustration panel.

## Talking Explainer

Both lines use [the same presenter timing engine](workflows/core/talking_explainer/README.md). Video uses it by default with the private G-Edge teacher. For a Shorts host, create a project with `scripts/factory.ps1 new short my-demo --talking-explainer`. The host is the original Night League player. Edit the project's brief, then validate and render as above.

HyperFrames draws the directed lesson with HTML, CSS and GSAP. Remotion renders React frames with a Three.js scene. Both use the shared speech, caption and gesture timing. Only the owning line selects the speaker and artwork.

The local workstation also keeps a migration plan and audit evidence alongside the [review queue](_review/README.md).
