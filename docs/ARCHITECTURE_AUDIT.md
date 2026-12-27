# AI Video Factory architecture audit

**Scope** — Local working tree at `D:\ChatGPT\AI Video Project`. Paths are relative to that root. Bare filenames refer to the workflow or job discussed in the same passage. Includes ignored local tools and selected private job evidence. No job, render, test, installer, provider, publisher or archived script ran. No media was created or exported.

**Status, 26 December 2026** — Step 1 is complete in local commit `8deb748`. Step 2 has a [local hand-cut workflow](unified-factory.md#edit-one-local-file-by-hand). [Real-file verification](superpowers/plans/2026-12-26-hand-cut.md#real-file-acceptance-pending) is blocked by a missing source. The [revised plan](#10-revised-plan) leaves Steps 3–5 unimplemented. Sections 1–9 describe the original audit and preservation checks.

**Recommendation** — Keep the unified workflow responsible for approvals, revisions and delivery. First prove one hand-cut vertical clip using the existing DevDay editor. Introduce automatic planning only after that clip passes review.

**Evidence labels** — **VERIFIED** means a read-only check ran against this folder. **UNVERIFIED** applies to every runtime behavior described from source or documentation, including every arrow in the diagram. Existing files show prior output. They cannot establish that today's code can reproduce it.

## 1. What exists and what works

**VERIFIED** — Recomputed SHA-256 for all 312 file entries in 55 package manifests. All matched. This checks agreement with local manifests, without establishing who approved them or whether a manifest was independently trusted.

| Manifest location | Manifests | Matching files | Listed MP4s |
|---|---:|---:|---:|
| `jobs/*/previews/*/*/manifest.json` | 29 | 174 | 29 |
| `Final Output/factory/*/*/*/manifest.json` | 6 | 36 | 6 |
| `Final Output/video/*/manifest.json` | 2 | 10 | 4 |
| `Final Output/shorts/*/manifest.json` | 18 | 92 | 18 |

**VERIFIED** — FFprobe reported H.264 video at 30 fps and AAC audio for all five existing files below. FFmpeg decoded both streams to a null sink without errors. No output file was produced. Visual quality, intelligibility, lip sync and creative acceptance remain **UNVERIFIED**.

| Existing file | Resolution | Seconds |
|---|---:|---:|
| `Final Output/factory/gym-bros-stick-s01e02/*/master/video.mp4` | 1080 × 1920 | 75 |
| `Final Output/shorts/audit1213-hoop/final.mp4` | 1080 × 1920 | 26 |
| `Final Output/video/split-turns/video.mp4` | 1080 × 1920 | 15 |
| `Final Output/video/split-turns/widescreen.mp4` | 1920 × 1080 | 15 |
| `jobs/devday-exchange/review/DevDay Exchange - November 6.mp4` | 1080 × 1920 | 20.8 |

**VERIFIED** — `jobs/devday-exchange/timeline.json` contains 624 frames, eight contiguous picture shots, 13 non-overlapping captions and 16 audio events. The seven clips described in the job README correspond to voice events. The other audio events are four ambience, four effects and one music event. All referenced media files exist. All intervals fit the timeline. The 13 cue boundaries in `jobs/devday-exchange/review/DevDay Exchange - November 6.srt` match their timeline positions within 0.34 ms. This comparison does not measure alignment to speech.

**VERIFIED** — 73 Python files under `scripts/`, `tools/`, `workflows/` and `tests/` parsed as syntax trees without importing them. Found 15 `tests/test_*.py` files. Test results are **UNVERIFIED**.

## 2. Folder map and ownership

| Area | What lives there |
|---|---|
| `AGENTS.md`, `README.md`, `docs/` | Routing rules, legacy walkthroughs and the new operator guide in `docs/unified-factory.md`. Much of the root README still describes the older Shorts sample. |
| `scripts/`, `tools/` | Separate unified and legacy launchers, specialist CLIs, local environment setup, caption, audio and render helpers. The root `package.json` script named `factory` invokes the legacy launcher. |
| `workflows/factory/` | Unified job validation, revisions, stage drawing, audio, series and sports profiles, QA and release. |
| `workflows/video-factory/` | Directed lessons and explainers, including vertical versions. HyperFrames, private G-Edge presenter and recording adapters. |
| `workflows/shorts-factory/` | Dated Shorts runs, agent contracts, templates, niche settings, Remotion scenes, voice, publishing and metrics. |
| `workflows/core/` | Shared locks, hashes, project delivery, media utilities, QA, style catalog, Stickman, Talking Explainer and Remotion helper. `workflows/core/voice/README.md` sets guidance. Speech implementations still live elsewhere. |
| `.agents/skills/`, `tests/` | Local creative and technical instructions, helper programs and test sources. |
| `node_modules/`, `.factory/` | Root JS install plus a separate toolchain, models, caches, vendor kit, work and history. `_review/README.md` marks quarantined material as inert. |
| `assets/`, `jobs/`, `runs/`, `series/`, `analytics/`, `Final Output/` | Media, several incompatible forms of production state, analytics and local deliveries. |

### Where the factories mix

- The two legacy lines share `scripts/factory.py`, `workflows/core/projects.py` and the root dependencies. The dispatcher imports only the chosen line. `workflows/core/talking_explainer/__init__.py` supplies shared timing. The directed teacher and the Shorts presenter belong to distinct asset scopes. Aspect ratio alone cannot determine ownership.
- The unified path has direct dependencies on Shorts. `workflows/factory/media.py:38` runs `workflows/shorts-factory/shorts/local-voice.ps1`. `workflows/factory/sports_mystery.py:16` reads `workflows/shorts-factory/briefs/sports-mystery.json`. Removing the legacy folder would break these paths. These references establish code and template coupling. No private media transfer was established.
- `tests/test_boundaries.py:18–28` checks core and the two legacy trees. Its rules omit `workflows/factory/` and `.cjs`. Meanwhile the unified renderer implements its own FFmpeg lookup, QA and shot assembly in `workflows/factory/media.py` alongside `workflows/core/media.py` and `workflows/core/qa/__init__.py`.
- DevDay places reusable editing code under an ignored job. Its `state.json` says `storyboard` while the draft exists in `review/`. A unified status listing alone misses that progress.

## 3. Input to video

**UNVERIFIED · static call trace and Mermaid display** — The paths below are alternatives. Choosing a platform in the new CLI does not automatically dispatch to either legacy renderer.

```mermaid
flowchart TD
    A["Topic, script or recorded footage"] --> U["scripts/video.ps1 → video.py"]
    A --> L["scripts/factory.ps1 → factory.py"]
    A --> D["DevDay job-local editor or draft command"]
    U --> B["new → brief.json → operator chooses angle"]
    B --> C["scenes.json + target changes + scoped assets"]
    C --> P["preview → timed takes or local speech → frames + mix + SRT"]
    P --> Q["FFmpeg + QA → revisioned previews"]
    Q --> G{"Operator approves this review?"}
    G -->|Revise| C
    G -->|Yes| F["render → rebuild at final quality → verify manifest"]
    F --> O["Final Output/factory → cut acceptance"]
    L -->|video| V["Explainer brief + recordings → Whisper alignment"]
    V --> H["HTML + GSAP → HyperFrames → FFmpeg + sync QA"]
    H --> VO["Final Output/video → private review"]
    L -->|short| S["Validate beats → dated run → voice + word marks"]
    S --> R["Remotion + scene JS → FFmpeg + QA"]
    R --> SO["Final Output/shorts → human review"]
    D --> T["timeline.json + local media → trim source frames"]
    T --> M["Remotion frames → mix.mjs + FFmpeg"]
    M --> J["jobs/devday-exchange/review → MP4 + SRT"]
```

### Unified jobs

1. `scripts/video.ps1` selects Python. `scripts/video.py` handles commands and activates profiles from `walk_back.py`, `sports_mystery.py` and `ballpark.py`. `new` reads JSON or the sports template. `workflows/factory/model.py:create` sets defaults, including publishing off. Research and angles come from a person or creative workflow.
2. `pipeline.py:choose` records the chosen angle against the brief hash. The operator or Codex authors `scenes.json`. The CLI's `validate-brief` dispatches to Brooklyn or sports-mystery checks and `outline` is sports-specific. Generic scenes go through `model.py:assemble`, which applies per-target overrides, validates scenes, resolves assets and calculates a revision.
3. `pipeline.py:preview` builds a master and target packages. The base `media.py` obtains WAVs and word marks, fits speech, mixes audio, groups captions, draws frames via `studio.py`, caches H.264 shots, concatenates with FFmpeg and muxes AAC. `inspect` probes streams, checks size, frames, audio duration and peak, then decodes. Gym Ink uses Node Canvas via `gym_ink.py` and `gym-render.cjs`. Special profiles can replace drawing, timing, audio or the render function itself.
4. `pipeline.py:approved` checks the revision, review digest, signoff fields and permission for local voices. `produce` rebuilds standard-quality packages and records `approval_3`. A single-target render can reach this stage. Check the actual `rendered` list before assuming every cut exists. `resume` can start work.
5. Release is separate. `workflows/factory/release.py` checks publishing eligibility, plan, target, destination, timing, hashes, human `approval.json` and explicit release hash. It journals an attempt before upload. Test jobs stay private. A production signoff never authorizes publishing.

### Legacy and job-specific routes

- **Directed Video** — `scripts/new-project.ps1` wraps `new video`. `workflows/video-factory/explainer/entry.py` validates a HyperFrames brief, then `personal.py` creates a locked revision or waits for narration. `explainer.py:render` uses local faster-whisper, `compose.py`, presenter assets, seek checks, HyperFrames lint/check/render, FFmpeg mux and encoded speech QA. `personal_qa.py` checks the revision. `workflows/core/projects.py:deliver` can copy vertical and wide files while awaiting acceptance. `tools/explainer.ps1` also exposes the personal workflow, which retains a classic renderer option.
- **Shorts** — `scripts/new-short.ps1` wraps `new short`. `tools/shorts.ps1` exposes `workflows/shorts-factory/shorts/__main__.py` for ideas, drafting, `validate-brief`, voice quotes, plans and metrics. Validate before visual work. Under `workflows/shorts-factory/shorts/`, `orchestrator.py` checks the brief and config, then binds a dated run. `production.py:preview` checkpoints visual, voice, render and QA. The default path uses `sound.py`, `render.mjs`, `composition.jsx`, scene JS such as `arena.js`, and the shared Remotion renderer. Checking, street and duel have specialized render paths. FFmpeg finishes audio and picture. Delivery checks the QA hash and stops at `needs_human`. `delivery.py` and `transport.py` handle separately authorized publishing.
- **DevDay** — `jobs/devday-exchange/Edit video.cmd` launches `jobs/devday-exchange/remotion/editor.mjs`. `Render draft.cmd` calls `jobs/devday-exchange/remotion/render.mjs`. The editor checks source in-points and adjusts linked audio. The renderer validates contiguous shots, extracts selected frames to PNG, uses `Vlog.jsx` and Remotion to composite JPEG frames, then `mix.mjs` finishes audio, MP4 and SRT. `prepare_nov6.py` contains hand-selected recording intervals. The current file names, script choices and recording logic are job-specific.

## 4. Agents, skills and prompts

**VERIFIED inventory · execution UNVERIFIED**

- The 13 `.agents/skills/video-*/SKILL.md` folders each have an `agents/openai.yaml` default prompt. With the `video-` prefix, they are `factory`, `research-director`, `creative-director`, `series-manager`, `art-director`, `asset-manager`, `animation-director`, `audio-director`, `editor`, `creative-reviewer`, `technical-qa`, `publisher` and `analytics`. These guide Codex and operator handoffs. No worker pool is launched by `scripts/video.py`.
- Six other local skills are `g-edge-elevenlabs`, `hyperframes`, `hyperframes-cli`, `media-use`, `stickman-animation` and `talking-explainer`. The separate `.factory/kit/skills/` contains `explainer-kit`, `spatial-film` and `talking-explainer`. Presence does not imply invocation.
- `workflows/shorts-factory/agents/*.json` defines nine ordered contracts. `workflows/shorts-factory/shorts/agents.py` reads them as data. The sequence is shorts-orchestrator → trend-research → scriptwriter → visual → voice → render → QA → publisher → analytics. The orchestrator checks production evidence for roles 2–7. The last two require separate actions.
- Prompt sources include the intake example in `docs/unified-factory.md`, `.agents/skills/video-creative-director/references/format-profiles.md` and `.agents/skills/video-asset-manager/references/asset-specs.md` under the skills folder. `model.py:assemble` drafts missing-art instructions. `jobs/strike-three-still-safe/review/image-prompts.json` is job evidence.
- Structured starters include `workflows/video-factory/briefs/turns-15.json` and nine JSON files under `workflows/shorts-factory/briefs/`, including hoop, skit, talking, stickman, sports-mystery and football examples. `workflows/shorts-factory/shorts/writer.py:draft` builds a prompt and schema from the scriptwriter role, pitch and constraints. Its optional `codex exec` branch is separate from supplied JSON. `workflows/shorts-factory/shorts/insights.py` has offline ranking and optional network paths.

## 5. Toolchain on this machine

| Tool | Read-only finding | Evidence and limit |
|---|---|---|
| Node.js | **VERIFIED** v22.22.2 | PATH selected `C:\nvm4w\nodejs\node.exe`. A second Node installation is visible in the Codex runtime. |
| PowerShell / Python | **VERIFIED** 7.6.9 / 3.12.14 | Current PowerShell and bundled Python version. `scripts/video.ps1` and `scripts/factory.ps1` allow `REEL_PYTHON`. Third-party imports **UNVERIFIED**. |
| FFmpeg / FFprobe | **VERIFIED** 6.1.1 essentials / 4.0.2 | `.factory/bin/ffmpeg.exe` and `ffprobe.exe`. Different releases. Probing and decoding worked on the samples. Encoding **UNVERIFIED**. |
| Remotion | **VERIFIED metadata** 4.0.549 for Remotion, bundler and renderer | Root `package.json` and installed `node_modules/*/package.json`. React 19.2.3 and Three.js 0.187.0. Chromium rendering **UNVERIFIED**. |
| HyperFrames | **VERIFIED metadata** 0.9.23 with GSAP 3.15.0. Legacy 0.8.117 | `.factory/js/node_modules/` versus `.factory/legacy/node_modules/`. `tools/explainer-env.ps1` selects the former. Its Chrome Headless Shell 152.0.7977.30 path exists. Launch **UNVERIFIED**. |
| Whisper | **VERIFIED files** faster-whisper 1.2.1, CTranslate2 4.9.2, local `base.en` | `requirements-explainer.txt`, `.factory/python/*dist-info`, `.factory/models/faster-whisper-base.en/model.bin`. PyAV 19.1.0 also exists alongside the 16.1.0 compatibility install. Import order matters. Inference **UNVERIFIED**. |
| ElevenLabs | **VERIFIED metadata** JS SDK 2.79.0 and CLI 1.12.2 | `node_modules/@elevenlabs/elevenlabs-js/package.json`, `.factory/js/node_modules/@elevenlabs/cli/package.json`. Shorts also uses HTTP directly. Account, pricing and synthesis **UNVERIFIED**. |
| Codex CLI | **VERIFIED binary evidence** embedded version 0.180.0-alpha.5.1 | PATH resolves to the desktop app's `app/resources/codex.exe`. Read the embedded CLI version beside its usage text. CLI startup, authentication and drafting **UNVERIFIED**. |
| Canvas | **VERIFIED metadata** `@napi-rs/canvas` 0.1.100 | Found under the Codex runtime's Node modules. `gym_ink.py` and `sports_mystery.py` extend `NODE_PATH`. Native loading **UNVERIFIED**. |

## 6. Where state and media live

| Owner | Input and working state | Review and delivery |
|---|---|---|
| Unified | `jobs/<id>/{brief,direction,scenes,assets,state}.json`, `history/`, `takes/`, `MISSING.md`, `run.lock`. Work also accumulates in `.factory/work/<id>/` and job-local `cache/{speech,shots}/`. | `jobs/<id>/previews/<revision>/<target>/` contains video, SRT, cover, WAV, post, QA and manifest. Production signoff sits at the preview revision. Portable reviews live under `jobs/<id>/review/`. Finals go to `Final Output/factory/<id>/<revision>/<target>/`. Plans and journals use `jobs/<id>/release/<revision>/<target>/`. |
| Library and series | `series/<id>/bible.json`, `episodes/`, `assets/series/<id>/`, `assets/projects/<id>/`, `assets/shared/`. Base art lookup prefers series, then job, then shared, selecting the highest version within the first matching scope. | `pipeline.py:remember` records continuity. `scripts/video.py:metrics` stores supplied snapshots under `analytics/factory/<id>/`. |
| Directed Video | `assets/projects/video/<slug>/brief.json`, private `assets/projects/video/g-edge/jobs/personal/<slug>/status.json`, locks and `rNNN/` revisions. | `Final Output/video/<slug>/` includes private review copies. Other historical jobs also live under this tree. |
| Legacy Shorts | `assets/projects/shorts/<slug>/{brief,run}.json` → `runs/YYYYMMDD-<slug>/` with state, input hashes, numbered evidence, media and `out/`. Found 21 run state files. | `Final Output/shorts/<slug>/`, run-local `delivery.json`, approval, journal, receipts and analytics when applicable. `analytics/` also holds ideas, learning and eligibility data. |
| DevDay | `assets/projects/devday-exchange/`, `jobs/devday-exchange/timeline.json` and sibling `takes/`, `history/`, `remotion/` and `.factory/work/devday-exchange/`. | `jobs/devday-exchange/review/` and `jobs/devday-exchange/qa/nov6-draft.json`. This draft is outside the final manifest count. |

**VERIFIED** — Five of six job directories contain `state.json`. Two Gym episodes record `approval_3`, two sports jobs record `approval_2`, DevDay records `storyboard`, and `stick-life-stories-one-minute-plank/` contains a review only. Fresh approval checks are **UNVERIFIED**. There are 37 MP4s under `Final Output/`, of which 28 are listed by the checked manifests. The other nine, including loose Episode 2 copies, have **UNVERIFIED** provenance. Folder location alone is insufficient evidence of acceptance.

## 7. Capability gaps and confirmation tests

**UNVERIFIED** — These are proposed tests only. No permission to run them is implied.

| Status from source | Evidence and limit | What would confirm it after approval |
|---|---|---|
| Implemented with output evidence | Unified preview, signoff, standard render, shot reuse and checks in `pipeline.py` and `media.py`. | Use an isolated private two-scene fixture. Confirm missing signoff blocks final production. After real signoff, change one scene and check cache reuse, invalidated approval, stream lengths and manifests. |
| Implemented with output evidence | Legacy HyperFrames and Remotion paths, plus the DevDay editor. Existing output passes sample checks. | Separately exercise a recorded lesson, local-voice Short and isolated timeline edit. Check vertical and wide layouts, cut frames, SRT, audible sync and QA. Keep private media within its owner. |
| Partial | `model.py` restricts base stage actions and casts. `walk_back.py` and `ballpark.py` hardcode episode choreography. Missing-art prompts do not draw the requested assets. | Check an unsupported action and missing plate, then inspect an approved supported fixture for intended motion and missing-art handling. |
| Partial | `docs/unified-factory.md` describes portable reviews and work placement. `pipeline.py:preview` generates revision packages. The generic path does not build every review page. See `.factory/work/brooklyn-strike-three/package_review.py`. | Compare a clean preview's inventory with the guide and open a portable review offline on another machine. |
| Partial | `pipeline.py:derive` accepts supplied ideas. Metrics intake takes snapshots. `release.py` and Shorts delivery contain real network code. Live outcomes **UNVERIFIED**. | Run offline fixtures with fake transports for changed hashes, wrong destinations, missing approval and uncertain responses. These tests cannot establish live provider success. |
| Documented only or deferred | Cinematic is accepted at intake but `pipeline.py:approved` requires standard. The dashboard is deferred in `docs/unified-factory.md`. No autonomous end-to-end planner appears in `scripts/video.py`. | A cinematic renderer, dashboard entry or autonomous planner would require implementation and separate acceptance criteria first. |

## 8. Planner → Cutter → Motion, Captions, Sound

The missing link is a shared edit decision list. Today `model.py:scenes_for` overlays fields on existing scenes. It does not turn recorded source ranges into a new sequence. The base renderer derives caption and audio timing inside the picture loop. A changed cut can therefore require separate corrections in each workflow.

| Part | Decision | Reuse and required change |
|---|---|---|
| Planner | **CHANGE** | Keep angle selection, series context, research, platform variants and `model.py` validation. Emit stable shot IDs, source references, intended durations, target, rights scope and approved narrative order. Allow authored JSON without an LLM. |
| Cutter | **BUILD** | Build the missing shared timeline compiler. Reuse DevDay's trim validation, linked audio and frame extraction patterns. Evaluate `.agents/skills/media-use/scripts/lib/cutlist.mjs` for keep/remove, filler and silence ranges. Its `transcript-cut.mjs` wrapper includes telemetry and is outside the factory path. Keep the vendor package intact. |
| Motion | **REUSE** | Preserve the stage, Canvas, Remotion and HyperFrames renderers behind an explicit selection per job. Supply frame ranges, layout, source transforms and cues. Reject unsupported actions before encoding. |
| Captions | **CHANGE** | Convert Windows word starts, attached timings, Whisper words and DevDay frame cues into one timed track. Rebase after cuts, drop removed words and derive burn-in and SRT from the same cues. Keep language and platform grouping explicit. |
| Sound | **CHANGE** | Retain recorded takes, local voice marks, DevDay's group mixing and FFmpeg loudness checks. Schedule voice, ambience, music and effects against the same frame ranges. Keep provider quote approval independent. |

### Future design · one cut, separate named looks

**Chosen approach** — Keep one `timeline.json` per cut and save looks separately. DevDay already separates shots, captions and audio in `jobs/devday-exchange/timeline.json`. Embedding the selected look would make a single file easier to carry, but comparing looks would require changing or duplicating the edit. Separate files let the operator compare the same cut side by side. This is a proposal for later implementation.

| Owner | Proposed responsibility |
|---|---|
| Editor and Cutter | The timeline records schema version, frame rate, total frames, stable shot IDs, source IDs and hashes, source in/out, destination start/end, manual crop and linked audio ranges. Use inclusive starts and exclusive ends. The Cutter reads timing and media only. |
| Caption editor | Store corrected words and cues with stable IDs and destination frames. Keep the original local transcript for corrections. A timing or text edit creates a new revision. |
| Look and compositor | A named look references the timeline digest, style ID and version, and optional cue, mask or pointer tracks by ID. The compositor reads it after cutting. Styling may change appearance only. A mismatched digest requires review. Review each styled output against its own hash and applicable campaign rules. |

**First looks after clipping** — Start with **Captions cut** for styled corrected cues, then **Words behind the person** using a foreground mask, then **Live edit with five AI cursors** using five timed pointer tracks. Foreground masking and face-aware reframing are separate capabilities to build. The cursor behavior remains open for later design. Switching looks must leave the timeline, source ranges, corrected cues and linked audio unchanged. No style code or files are part of Step 1.

## 9. Risks and laptop limits

| Priority | Finding and consequence |
|---|---|
| High | **Reproducibility.** The original audit found `scripts/video.ps1`, `scripts/video.py`, `workflows/factory/`, `docs/unified-factory.md` and `tests/test_unified_factory.py` untracked. Step 1 preserved those files locally. A clean checkout still requires local tools and owner-supplied media. A local commit cannot protect against drive failure. |
| High | **Credentials.** A nonempty plaintext ElevenLabs credential assignment exists at `.env.local:1`. Git ignores it and it is absent from the current index. `package.json` and `workflows/video-factory/explainer/personal.py:226–229` can load it. Whole-folder copies can include it. `.agents/skills/media-use/scripts/lib/telemetry.mjs:12` contains a vendor analytics ingestion key, distinct from a private provider credential. No values are reproduced. External exposure, key validity and Git history are **UNVERIFIED**. The pattern scan covered selected local text files up to 5 MiB, with dependency and binary exclusions. It cannot certify a secret-free tree. |
| High | **Provider isolation.** `workflows/shorts-factory/shorts/writer.py:86–90` filters several credential prefixes from the Codex child environment but omits the unified `FACTORY_` prefix. A child could inherit release credentials if present. `workflows/shorts-factory/shorts/sound.py` checks script, settings and cost. Directed `personal.py:218–240` checks revision and character count. Direct helpers such as `tools/voices.mjs` and `.factory/work/brooklyn-strike-three/narration.cjs` are separate paths. Enforce the same exact quote rule at every paid entry. |
| High | **Release ambiguity.** Unified `release.py:86–100` checks an explicit plan hash. Legacy `workflows/shorts-factory/shorts/__main__.py:128–131` calls `delivery.publish` after a separate publish command. `delivery.py:95–112` binds approval to channel, plan and cut, with timing in the plan. The separate operator instruction remains essential. Never infer it from a file, status or review. |
| Medium | **Machine-specific paths.** `tools/render.ps1:16`, `tools/assemble_audio.py:31` and `tools/setup_explainer_skills.py:25` reference old `D:/CODEX/Obs/` locations. `studio.py:17` assumes Windows Arial. The launchers depend on a per-user Codex runtime. `tools/explainer-env.ps1:12` and `workflows/shorts-factory/shorts/production.py:42` pin a Chrome cache path. Separate installs, mixed FFmpeg versions and private render locks make upgrades fragile. |
| Medium | **State and concurrency.** The profile context managers in `walk_back.py`, `sports_mystery.py` and `ballpark.py` temporarily replace module functions. Job locks protect one directory. They do not isolate global changes in a future multithreaded worker. Local caches and unmanifested copies also complicate recovery. |

### i7, 16 GB RAM, MX330 with 2 GB VRAM

**UNVERIFIED capacity estimate** — Hardware profile supplied by the operator. CPU generation, thermal performance, available RAM, GPU support, free disk and render speed were not benchmarked.

- The base encoder uses four libx264 threads. Directed Whisper uses CPU INT8 with four threads. HyperFrames requests two workers and disables browser GPU use. Shared Remotion uses SwiftShader and concurrency two. DevDay uses three render workers. See `workflows/factory/media.py`, `workflows/video-factory/explainer/explainer.py:182–185,225–226`, `workflows/core/renderers/remotion.mjs` and `jobs/devday-exchange/remotion/render.mjs`. These settings concentrate work on the CPU. Do not budget for hardware acceleration without a separate check.
- A 1080 × 1920 RGBA frame takes about 7.9 MiB. At 30 fps that is about 237 MiB/s of uncompressed frame traffic. Holding 624 such frames would take about 4.8 GiB before browser and audio overhead. Streaming and compressed files reduce resident memory. DevDay trades RAM for disk I/O by caching PNGs and writing JPEGs. Its work directory currently totals roughly 1.52 GiB in logical file sizes, including tools and earlier work.
- For a future approved benchmark, start with one job, one browser worker, low-resolution previews and sequential transcription and encoding. Measure elapsed time, peak RAM, VRAM, disk growth and thermal slowdown before raising concurrency. Treat 4K, large GPU models and simultaneous browser renders as unproven on 2 GB VRAM.

### Step 1 preservation record

**VERIFIED** — Local branch `main`, parent `70d7f1f`, commit `8deb748ba6b99481f6e03343023b070d1d0f4472`. No push. Read the exact list with `git show --name-status --format= 8deb748`.

| Check | Result |
|---|---|
| Untracked inventory | **PASS** — All 79 non-ignored untracked files accounted for. 75 were committed with 23 tracked modifications. The remaining four are listed below. The index is clean. |
| Preservation | **PASS** — All 98 committed paths matched the announced list. All working files retained their original SHA-256. Git blobs matched 24 originals byte for byte and 74 after normalizing CRLF to LF. Git flagged 20 extra blank lines at EOF and two trailing spaces or tabs. Preserved the existing formatting. |
| Private material and credentials | **PASS for the commit** — Scanned each selected file and verified the staged and committed bytes for secret patterns, credentials in URLs, embedded media and opaque IDs. No hits in the 98 files. No private media, job folders, provider credentials or generated reports added. The local credential at `.env.local:1` remains ignored. The excluded vendor analytics key is described in §9. Secret validity, outside exposure and historical commits remain **UNVERIFIED**. |
| Dependencies | **PASS for inventory** — See §5 and the metadata checks below. No installs, imports of project modules, tests, job commands, network calls to providers or renders. |

**Four untracked exclusions** — `docs/ARCHITECTURE_AUDIT.md` and `skills-audit-visual.html` are local reports. `.agents/skills/stickman-animation/SKILL.md` references a shared Drive resource with unverified access settings. Its companion `agents/openai.yaml` stayed with it. The independent Stickman renderer is in the commit. Ignored DevDay job code remains inside its original private folder.

**Dependency cross-check** — All seven root JS dependencies, five under `.factory/js/` and the legacy HyperFrames dependency match installed versions or declared ranges. In addition to §5, React DOM is 19.2.3, ONNX Runtime Node is 1.31.1 and DevDay’s installed esbuild is 0.28.1. The 26 Python pins in `requirements-explainer.txt` match `.factory/requirements.lock` and the combined installed metadata when `.factory/av-compat/` precedes `.factory/python/`. The bundled Python includes NumPy 2.3.5 and Pillow 13.0.0. Local Whisper requires the separate package path. Runtime compatibility remains **UNVERIFIED**.

## 10. Revised plan

**Step 1 complete. Step 2 authorized. Steps 3–5 remain proposals.** Keep work local. No paid calls or auto-posting.

### 1. Preserve only · PASS

**Reuse** Git and dependency records. **Pass** — 79 untracked files accounted for, 98 committed paths verified, credential scan clear for those paths, versions recorded. **Excluded** — refactoring, health checks and production.

### 2. Prove one hand-cut clip

**Adapt** DevDay and **reuse** FFmpeg and local Whisper. **Build** one path.

One local file + handwritten cuts → `timeline.json` → trim → local Whisper captions with operator corrections → hand-positioned 9:16 crop → source audio → one MP4.

**Pass** — 1080 × 1920 at 30 fps, cuts and A/V sync within one frame, corrected caption and chosen crop visible, source hash unchanged. **Excluded** — automatic selection, tracking, styles and batches.

### 3. Add moment finding and the Planner

**Build** `rules.json` with campaign ID, version, authorized sources, permission evidence, allowed uses, platforms, duration bounds, format, caption text (post copy and on-screen requirements), hashtags, disclosure wording and placement, watermark rules, credits, exclusions and deadline. Require operator confirmation of the exact rules hash.

**Reuse** the transcript. **Build** a Planner that ranks eligible moments. **Pass** — three timecoded suggestions with reasons on qualifying footage. One selection feeds Step 2 unchanged. Missing or changed confirmation blocks ranking. **Excluded** — link retrieval and submission.

### 4. Add campaign clipping

**Reuse** confirmed rules. **Build** authorized link intake, compliance checks and a local submission log. Campaign permission may leave host download restrictions unresolved. Before adding any downloader, report applicable terms, risks and permitted alternatives, then seek separate approval.

**Pass** — reject unauthorized links. Three cases return PASS, FAIL and MANUAL for met, violated and uncertain requirements. Only PASS permits manual submission review. Log campaign, platform, clip hash, rules revision, status, date, post link, rejection reason, views with observation time, and payout with currency. Flag duplicates. **Excluded** — downloaders and automatic submission.

### 5. Extend only after clipping works

**Reuse** one timeline. **Build** separate named looks in order — Captions cut, Words behind the person, Live edit with five AI cursors. **Build** face-aware reframing and a health checker. **Change** hardcoded paths.

**Pass** — all looks preserve the cut hash, the primary face stays in frame for ≥95% of visible frames, a relocated fixture runs on the laptop without exhausting memory and a missing tool is reported. **Excluded** — cloud rendering and parallel batches.
