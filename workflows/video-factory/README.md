# AI Video Factory

The [shared Talking Explainer](../core/talking_explainer/README.md) supplies timing, captions, blinks, gestures and speech checks by default. Only the local [sprite adapter](explainer/mascot.py) fits the G-Edge artwork. Its drawings, profile, takes and generated overlays stay within the private project. Use fresh slugs after an engine change to preserve earlier render locks.

For an on-demand explainer, start with the audience, teaching goal, length, script, storyboard, references and CTA. Use the [brief template](briefs/turns-15.json) and [explainer guide](guide.md). The [entry point](explainer/entry.py) controls validation, private job creation, preview and verified export.

1. Run `scripts/factory.ps1 new video <slug>` or `scripts/new-project.ps1 <slug>` from the repository. Edit `assets/projects/video/<slug>/brief.json`. Keep private presenter art, recordings, profile and working revisions under `assets/projects/video/g-edge/`.
2. Choose accepted [styles](../core/animation-styles.md) per brief. The current directed HyperFrames treatment supports 2, 4, 30 and optional 5 and 39. See the [guide](guide.md#write-the-brief) for stickman scenes. Other accepted styles need an appropriate composition. Blender remains on hold.
3. Run `scripts/factory.ps1 validate video <slug>`, then `scripts/factory.ps1 render video <slug>`. Local recordings are matched to the script. A missing recording stops production. Use `tools/explainer.ps1 attach <slug> <scene> <audio>` for an existing job, then rerun the factory render. A new cut after delivery needs a fresh slug.
4. Check the [review list](../core/qa/README.md) for both layouts. The local destination is `Final Output/video/<slug>/`. This is the end of the workflow.

Use `tools/explainer.ps1 status <job-id>` to inspect a historical job. Earlier locks belong to their original paths. Preserve those previews and use a fresh slug to render from a migrated brief. The 75-second lesson and its vertical edit remain private projects. The old Facebook worker is retired.
