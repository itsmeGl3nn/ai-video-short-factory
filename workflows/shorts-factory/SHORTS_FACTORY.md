# AI Shorts Factory

The [shorts-orchestrator](shorts/orchestrator.py) owns private production. Read the [nine role definitions](agents/), [contracts](contracts.md), [style guide](style-guide.md), [settings](config.json) and [90-day audience plan](audience-plan.md). The roles use local functions. An optional signed-in Codex CLI can draft a script. Planning and setup do not submit a job.

## Local commands

Start new sports curiosity Shorts in the unified factory with [Sports mysteries with Milo](../../docs/sports-mysteries.md). Keep these legacy commands for their original jobs.

### Stickman Animation

Start with the [watch skit](briefs/stickman.json) and [local settings](stickman.json). Use a fresh slug and edit `assets/projects/shorts/my-stick-story/brief.json` before validation.

~~~powershell
.\scripts\factory.ps1 new short my-stick-story --stickman
.\tools\shorts.ps1 validate-brief my-stick-story
.\scripts\factory.ps1 render short my-stick-story
~~~

Use the [action guide](style-guide.md#stickman-animation) for poses. Review `Final Output/shorts/my-stick-story/` privately. This template includes a single character, local narration, timed captions and a caption-free cover.

### Automatic thumbnail and post

Every new `scripts/factory.ps1 render short <slug>` produces a private posting package alongside the MP4 and captions in `Final Output/shorts/<slug>/`. There is no separate generation command, network request or subscription requirement.

| File | Use |
|---|---|
| `thumbnail.jpg` | Preview the portrait artwork. Arena and lifestyle renders omit dialogue captions on the cover. The car series uses the vertical artwork. Free Checking v2 uses the reveal at 31 seconds. |
| `publishing.md` | Review the recommended title, description with hashtags, comma-separated tags, alternative titles and any suggested pinned comment. |
| `post.json` | Check the exact title, description, tags, language and category used for a later delivery plan. The thumbnail hash ties the artwork to this post. |

The [post generator](shorts/post.py) uses the validated brief, spoken hook and topic. QA checks the image dimensions, thumbnail hash, tags and agreement between the two copies. Review everything before release. Use a fresh slug to change a cut or its copy. Earlier completed renders keep their existing files and metadata. The thumbnail and suggested comment are local files only. The publisher does not upload the image or post a comment.

### Why Messi feels faster than Ronaldo

The [sourced football episode](briefs/football-speed.json) uses a stickman coach and tactical diagrams. The 54-second script distinguishes FIFA's tournament sprint measurement from qualitative observations about dribbling. Both paths on the board are illustrations. The [episode validator](shorts/football_speed.py) accepts only the supplied brief and local settings. Use `tools/shorts.ps1 validate-brief messi-ronaldo-speed` to check the project. Private review includes a timed table and source links in `script.md`.

The second cut, `messi-ronaldo-pitch`, uses the same narration and claims. The [pitch storyboard](shorts/football_speed.py) opens with `kickoff`, which selects the [football animation](shorts/football-play.js). The orange and blue players are fictional. Their drills illustrate the narration. Review the specific cut and its own release plan before approval.

The [drills cut](briefs/football-drills.json) adds a standing header, a slow-motion contact replay and a scoring drill. Its sources distinguish the reported contact height from the jump itself. Run `tools/shorts.ps1 validate-brief messi-ronaldo-drills` to check this separate 54-second episode. It uses the local pitch cast and voice.

The `football-speed-tunnel` cut adapts the supplied number seven illustrations. Its opening action selects [the illustrated tunnel and stadium](shorts/football-tunnel.js). It keeps the drills narration and sources with different shots, player movement and contact sounds. Validate this cut with `tools/shorts.ps1 validate-brief football-speed-tunnel`. The earlier pitch and coach cuts retain their own casts.

### Free Checking · US banking skit

The [episode script](briefs/free-checking.json) and [local cast](free-checking.json) define a separate 45-second educational episode. Only this sourced story can use the [Free Checking validator](shorts/checking/pipeline.py). The lifestyle and sports profiles keep their original fiction rules. Re-check the sources before revising any financial claim.

Use `tools/shorts.ps1 validate-brief free-checking-v2` and `scripts/factory.ps1 render short free-checking-v2` for the revised ending. The original `free-checking` remains available separately. Rendering requires Microsoft Mark, Microsoft Zira Desktop and Microsoft David Desktop. The private review folder includes reference sheets, captions, scenes, the script, publishing copy, a fact-check table and technical QA. The external related video is a suggestion for editorial review. No publication step runs here.

### Faceless US lifestyle and everyday comedy

Use the [Pocket Drama settings](lifestyle.json) for animated US English phone skits. These commands work offline and the renderer uses local narration. Sports remains the default.

~~~powershell
.\tools\shorts.ps1 ideas --niche lifestyle
.\tools\shorts.ps1 draft my-phone-skit --niche lifestyle --rank 2
.\tools\shorts.ps1 validate-brief my-phone-skit
.\scripts\factory.ps1 render short my-phone-skit
.\tools\shorts.ps1 eligibility
~~~

Choose an unused slug. Ranks select five [authored skits](lifestyle-stories.json), each with a different premise. The initial weights are editorial. Repeating a rank can repeat a script. Check the selected story and edit the brief before rendering. Keep the phone screen label within 14 characters. The renderer uses the topic for its headline and palette. Closed captions and the animated words follow the local speech timing.

For a fresh script, edit the local draft or explicitly use the optional Codex CLI with `draft <slug> --niche lifestyle --topic group-chat --pitch "The group chat appoints a meeting moderator"`. This sends the premise and recent angles to the CLI and may use account quota. Topics are snooze, free-shipping, group-chat, focus-mode and free-trial. Validate every new brief. Each private render stops at human review.

Use `learn --niche lifestyle` for US first-week feedback. This profile keeps its rankings and weights in `analytics/lifestyle/`. See the [monetization plan](audience-plan.md#us-faceless-comedy-and-monetization) for the separate Studio Earn tracker.

### Sports

From the repository root, use an unused slug. Edit the sample before production. Reusing an example is only suitable for technical verification.

~~~powershell
.\tools\shorts.ps1 doctor
.\tools\shorts.ps1 ideas --region US --format what-if
.\scripts\factory.ps1 new short hoop-demo
.\tools\shorts.ps1 validate-brief hoop-demo
.\scripts\factory.ps1 render short hoop-demo
~~~

Alternatively, after research use `tools/shorts.ps1 draft <fresh-slug> --rank 1` instead of new. This sends the pitch and recent angles to the Codex CLI and can consume account usage. Review the saved brief. The orchestrator validates on every render, including when validation is skipped at the prompt. It stops at human review. Reuse the slug to resume unchanged work.

The output is a private 1080×1920 review copy with captions and a thumbnail. Remotion drives the procedural Three.js arena at 30 fps. FFmpeg normalizes the picture and audio. Preserve earlier runs. Use a new slug for changed inputs. Admin commands below use the dated run ID from the project's run.json with the tools/shorts.ps1 launcher.

## Prime Debate basketball episode

`prime-debate` is a 25-second fictional matchup commissioned for Legends in Motion. Its local reference-based character designs, court animation and score changes are specific to this episode. The [profile](prime-debate.json) permits style 34 alongside 3, 4 and 5 for this storyboard only. Regular Night League projects keep their existing style set. See the local project research notes for the supplied references and intended audience.

Use `tools/shorts.ps1 validate-brief prime-debate` followed by `scripts/factory.ps1 render short prime-debate` to verify the project. Where the bundled encoder fails on Windows, set `$env:FACTORY_BINARIES_DIR=(Resolve-Path '.factory/bin').Path` in the rendering shell to select the local FFmpeg tools. The local review includes a suggested comment asking viewers to pick the game-winning move. Review rights, synthetic disclosure, the cut and copy before any release.

## Talking presenter

For a researched pitch, use `tools/shorts.ps1 draft my-demo --rank 1 --talking-explainer` after the ideas step. This uses the optional Codex CLI. It creates a reviewable draft only.

Run `scripts/factory.ps1 new short my-demo --talking-explainer` for a [worked example](briefs/talking-explainer.json). Edit the project brief before rendering. For an existing unrendered skit or what-if, set `"presenter": "night-league"`. The same option works in a reviewed agent draft. Follow the usual validation, render and review steps.

Use a close-up to introduce a question, show the action, return to the host for an explanation, then demonstrate the payoff. The mint player speaks. The second player stays silent. The [shared engine](../core/talking_explainer/README.md) analyzes clean speech before effects and provides six mouth states, blink timing, gesture accents and caption groups. The local renderer draws the character. Keep the presenter field absent for the original sports animation. External actor paths and additional presenter IDs are rejected.

Review the speaking frames and silences against `assets/audio/presenter.json` inside the run. The technical report includes a presenter check. No release rule changes.

## Creative range

Use 20–35 seconds, a 2–3 second first beat, then 2–5 seconds per beat. Each beat has seconds, line, action and label. The action vocabulary describes the motions actually available in [the scene](shorts/arena.js).

| Sport | Additional actions |
| --- | --- |
| basketball | dodge, miss, fake, score, reset, jump |
| soccer and american-football | pass, wave, water, jump |
| hockey | pass, wave, water |
| racing | race |

All sets support close and run. The sets are stylized. New stunts, props or characters need new choreography in arena.js and validation in production.py. The title treatment and palette are coded in the scene. Changing brand_style alone only changes the manifest. Keep claims empty for this fictional route. The validator rejects declared factual claims. A human must still catch undeclared assertions and check rights, safety and originality. The made_for_kids and synthetic fields require review for each release.

## Research and feedback

Use `tools/shorts.ps1 niche-rpm --faceless` for a comparison that assumes no music rights income. Each pair gives the low and high reported Shorts RPM in USD for the same channel size tier. The study groups channels by niche and size, so the faceless recommendation is an editorial judgment. The command also suggests a story for the existing sports renderer.

Run `tools/shorts.ps1 niche-rpm` to see the highest reported niche in the [saved Shorts RPM study](niche-rpm.json). This offline snapshot includes the study date, channel sizes, rights assumptions and sources. It leaves the production niche and pitch rankings unchanged. For your own Shorts, [YouTube defines RPM](https://support.google.com/youtube/answer/9314357?hl=en) as revenue per 1,000 engaged views.

ideas returns five editable starting pitches, ranked using the sport settings and comparable analytics. Offline results are editorial seeds. Add --trends with a Google Trends comparison CSV exported for the chosen region with English Day, Week, Month or Time and sport columns. Use a common date range and scale. Add --online only to request a YouTube Data API comparison using SHORTS_YOUTUBE_DATA_API_KEY in the process environment. It caches recent short video examples by market and date. Search results are not proof of Shorts classification or viewer location. The scoring uses starting weight multiplied by the feedback factor plus capped bonuses for the change in Trends interest and recent sample views. Pass --rank 1 through 5 to draft to bind a selection to a matching brief.

Once YouTube confirms a public video, analytics <id> retrieves available per-video counts, country, traffic sources and retention. Add --monetary only with monetary access. The estimated revenue per thousand engaged views is for that video. Unavailable financial and stayed-to-watch metrics remain null. Use around 24 hours, 72 hours, day 7 and day 28. Run learn to update analytics/learnings.md and topic_weights.json. Only one 168–192 hour sample per published job contributes. At least eight videos per sport are needed for a boost or penalty. Missing or delayed country data can bias comparisons.

## Checkpoints and voice

Runs live under runs/<YYYYMMDD>-<slug>. The local cache, quota ledger and analytics folders are also ignored by Git. Keep session files private.

| Stage | Saved evidence |
| --- | --- |
| Research, script | 01_topic_brief.json, 02_script.json and Markdown |
| Art, voice | 03_visual_manifest.json, 04_audio_manifest.json, assets/visual, assets/audio/words.json |
| Encode | out/final.mp4, out/captions.srt, 05_render_report.json |
| Post preparation | out/thumbnail.jpg, out/publishing.md, out/post.json |
| Review | 06_qa_report.json and Markdown, inputs.json, outputs.json |
| Human release | delivery.json, operator-created approval.json |
| Delivery and learning | upload.json, 07_publish_receipt.json, analytics snapshots |

Resume uses state.json and skips completed stages. After two failed attempts inspect the cause before using a corrected new slug. This never resubmits an uncertain paid request. A voice mix that misses the loudness window gets one measured remix from the original WAV. QA decodes the cut and checks streams, duration, loudness, transcript and similarity to recent scripts. Human review remains mandatory even after technical success.

Paid speech is disabled by default. For ElevenLabs use a private configuration with voice set to elevenlabs, a licensed voice_id, voice_model and a positive max_cost_per_short. Set ELEVENLABS_API_KEY privately in the process. Run voice-quote <id>. Obtain a reliable upper bound from the provider and explicit user consent for those exact lines and settings before voice-confirm <id> <script-hash> <settings-hash> <total-usd>. The amount is an operator-supplied reservation, not a metered invoice. No reliable price means no paid call. Cached takes are keyed by text, voice and settings. Reconcile any .pending result with the provider before taking further action.

## Optional YouTube delivery

The local workflow needs no YouTube account. Only use the following after a separate request. Google OAuth setup and token renewal are manual. Keep SHORTS_YOUTUBE_CHANNEL_ID and SHORTS_YOUTUBE_ACCESS_TOKEN in the process environment. Use upload and read access for the intended channel, Analytics read access for reporting and monetary read access for optional revenue. No account is preselected. No credentials belong in a brief or chat.

1. plan <id> <channel-id> <future-ISO-time-with-offset> writes a local plan only. Read the complete metadata and timestamp. The approved upload will start private with a future YouTube publishAt. This can make it public automatically at that time.
2. The human watches the exact MP4, checks the QA checklist, confirms rights including voice and fonts, reviews audience and synthetic disclosures and the schedule. Only the human can supply approval.json in the run directory. Required fields are approved (true), review ("pass"), reviewer (name), at (ISO timestamp with offset), destination ("youtube-shorts"), channel (exact ID), video_sha256 (reviewed MP4 digest) and plan_sha256 (the displayed plan digest). The technical verdict plus the human review determine release. This is a local trust boundary, not a cryptographic signature.
3. Only after explicit authorization, publish <id> checks both hashes and connected channel, reserves quota, begins or reconciles the resumable upload, and saves the receipt. Use the same command to reconcile a submitted job. An uncertain initialization requires manual investigation. Never start a second job to retry delivery. Processing, restricted, scheduled and published are distinct. Only a confirmed public video receives a public link. Never treat a restricted upload as a successful release.

See [YouTube video status fields](https://developers.google.com/youtube/v3/docs/videos), [quota limits](https://developers.google.com/youtube/v3/determine_quota_cost), [channel reports](https://developers.google.com/youtube/analytics/channel_reports) and [ElevenLabs alignment](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps).

Run the complete offline suite with the project Python and python -m unittest discover -s tests. No test requires a live channel.

