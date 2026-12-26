# Shorts contracts

Stickman skits use [stickman.json](stickman.json) and the [stickman brief](briefs/stickman.json). Set `niche` to `stickman` and omit sport, topic and presenter. Both the park scene and the shared character drawing code are hashed in the visual manifest.

US lifestyle projects use `niche: lifestyle` and a configured `topic` instead of sport. Their skits have no presenter. The orchestrator selects [lifestyle.json](lifestyle.json) from the brief and binds that configuration to the run. The remaining shared review, output and release requirements apply to both profiles.

Use the [base format](../core/contracts-base.md), [config](config.json), [agent definitions](agents/) and [style guide](style-guide.md). The [basketball](briefs/shorts-hoop.json) and [soccer](briefs/shorts-skit.json) files are validation samples.

- Project input lives in `assets/projects/shorts/<slug>/brief.json`. Fields are title, description, format, sport, angle, claims, made_for_kids, synthetic, styleIds and beats. Each beat has seconds, line, label and action. The validator computes IDs and start/end times. External media fields are rejected.
- The project run pointer binds the brief and config hashes to `runs/YYYYMMDD-<slug>/` using the Philippine calendar. The agent contracts, research, normalized script, locks, QA and private working media stay there. No plans or approvals are created by rendering.
- Final review copies and their hash manifest live under `Final Output/shorts/<slug>/`. The publisher reads the matching original run file only. An operator must verify the exact MP4 digest, metadata, identity and release time. An approved scheduled upload can become public automatically.
- Compare recorded public video IDs and matching channel IDs before learning. Store snapshots under each run. Keep aggregate feedback in `analytics/`.
- A new render includes a portrait JPEG, `publishing.md` for human review and `post.json` for the planner. The delivery snippet comes from the hashed run copy of `post.json`. Alternative titles, cover art and pinned comment suggestions stay local.
