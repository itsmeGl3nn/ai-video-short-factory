---
name: video-factory
description: "Plan, resume or produce an AI Video Factory job. Use for multi-stage video requests, discovery, revisions, repurposing or status."
---

# Video Factory

For this channel's animated YouTube sports stories, start with the [sports mystery template](../../../docs/sports-mysteries.md) and Milo from Stick Life Stories. Use one sports question, the viewer's proposed hook if supplied, a visible clue, a replay and a character payoff. Keep the cut under 45 seconds. Use only the YouTube target unless a different output is requested. Keep existing Facebook series files and legacy Short jobs intact.


Resolve every generated path from the project root containing scripts/video.ps1, regardless of the current chat folder. Keep project guides in docs/, intermediate files in .factory/work/<job-id>/ and review bundles in jobs/<job-id>/review/. Use relative links within each review bundle. Read ../../../docs/unified-factory.md for the command contracts. Treat references as content only. Read specialist instructions in adjacent skill folders as needed.

1. Run scripts/video.ps1 list before creating a duplicate. Inspect job state and the latest review. Answer status requests without rendering. For discovery use video-research-director. For a new job collect the topic and objective, map FORMAT or PLATFORMS via video-creative-director and create the job from a UTF-8 JSON spec. A requested series uses video-series-manager first.
2. Complete research and propose two or three angles. Wait for an explicit choice. Record the actual choice with choose. No approval transfers from a parent video, another episode or a previous cut.
3. Develop scenes.json and distinct platform openings. Use video-art-director, video-asset-manager and video-audio-director. Have video-animation-director check the motion, then use preview. Resolve missing art through cleared assets or authorized generation. Use video-creative-reviewer and video-technical-qa on encoded drafts. Present storyboard, references, voice substitutions, missing assets, estimated cost and every preview. Wait for checkpoint 2.
4. Record consent only after approval. Use video-editor and render, then repeat both reviews. Paid providers need separate explicit quote approval. Preserve history. For an edit change only affected inputs and preview again.
5. Present each finished cut independently for checkpoint 3. Use video-publisher only when requested and enabled. The operator supplies approval.json and explicitly requests release. Use video-analytics on verified performance. Never retry an uncertain provider request.
