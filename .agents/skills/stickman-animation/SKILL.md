---
name: stickman-animation
description: Use for Stickman Animation, stick figure skits, Lumenstick-style bean characters, or stick story illustrations in this project's Shorts and directed lesson workflows. Use for scripting, storyboarding, rendering and revising those scenes.
---

# Stickman Animation

For the channel's YouTube sports curiosity stories, use the [Milo sports profile](../../../docs/sports-mysteries.md) through scripts/video.ps1. It uses the same character rig as the Facebook Reels. The park skit below remains available separately.

Use the [factory CLI](../../../README.md) from the repository root. Keep a request for a plan or a script at that stage.

## Look and motion

Follow the user's [visual reference](https://www.youtube.com/watch?v=g0r0DVDn3j0) and [Stick Story reference kit](https://drive.google.com/drive/folders/1Vh4YLmjL0r9AwmcAp4FF9rs7BTgZENue) through original artwork. The local [rig](../../../workflows/core/stickman.js) draws a round face, small expressive eyes, knit cap, glasses, orange hoodie, watch and thin jointed limbs. Use a dark outline and one shadow tone. Keep the same outfit and proportions across cuts. The references require no download, third-party plugin or account to render here.

Give each short sentence one visual change. Establish the want, show the failed attempt, then hold the reaction through the payoff. Use a two or three word label for a visible consequence. Let the narration add context. For example, a runner who says “I sprinted around the block” can still have “STILL ZERO” on the counter.

Choose an action that reads on mute. Use `walk` or `run` for travel, `jump` for a takeoff and landing, `wave` or `point` for attention, `think` or `shrug` for doubt and `celebrate` for a win. Derive motion from scene time. When extending the rig, keep feet planted during contact and move the ground with `stickMotion`. Check silhouettes at the start, extreme pose and recovery.

## Vertical skit

Use the [Shorts orchestrator](../../../workflows/shorts-factory/SHORTS_FACTORY.md) and its nine roles. Start with a fresh slug and edit the [template](../../../workflows/shorts-factory/briefs/stickman.json) in the generated project at `assets/projects/shorts/<slug>/brief.json`.

~~~powershell
.\scripts\factory.ps1 new short my-stick-story --stickman
# Edit the generated brief, then validate before any visual work.
.\tools\shorts.ps1 validate-brief my-stick-story
.\scripts\factory.ps1 render short my-stick-story
~~~

Keep `niche` set to `stickman`, `format` to `skit` and `styleIds` to `[2,4,39]`. Write original fiction with empty claims. Use 20–35 seconds total, a 2–3 second hook and 2–5 second beats, each with seconds, action, label and line. Keep labels within 26 characters and lines within 14 words. Check the audience and disclosure flags. This profile uses a single original character, a sunset park, local narration and timed captions. For another cast, set or prop, plan the renderer change explicitly. Keep all private presenter assets out of Shorts.

## Directed explainer

Follow the [Video guide](../../../workflows/video-factory/guide.md). Add 39 to the existing style IDs. Set `"stickman": "think"` or another supported action in a scene without points, image or takeaway. This fills the illustration panel alongside the teacher. Keep private assets with the owning project. Validate with `scripts/factory.ps1 validate video <slug>` before rendering via the same CLI. Review both layouts. A full-screen long-form story needs its own composition.

## Review

Check the actual encoded cut for eye direction, hands crossing the face, labels touching the cap at the jump apex, sliding feet, caption timing and a readable final pose. Check the thumbnail without captions. Use a new slug for changed cuts and preserve prior evidence. Stop at private review in `Final Output/shorts/<slug>/` or `Final Output/video/<slug>/`. Keep external providers offline unless authorized. Never create approval files, schedule or publish through this skill.
