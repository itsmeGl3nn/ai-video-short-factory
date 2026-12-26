# AI Video Factory | Operator guide

Open D:\ChatGPT\AI Video Project as a Codex project. Start a new project chat and use $video-factory. Example prompt

> Create a short story for YouTube Shorts and Facebook Reels about a nervous gym rookie. The goal is to earn a second watch. Use expressive Stickman animation and local previews. Propose three angles.

The 13 project skills guide Codex through creative work. The local command validates structured jobs, synthesizes timed preview audio, draws supported actions, checks encoded packages and enforces approvals. It does not call a language model when run by itself. No background worker runs. Keep private projects, job data and credentials out of Git. Use PowerShell 7 from the project root.

## Project folders

The project root is `D:\ChatGPT\AI Video Project`. All paths below start there, including when the chat opens in another directory.

| Files | Folder |
| --- | --- |
| Project guides | docs/ |
| Script, storyboard, previews and approvals | jobs/<job-id>/ |
| Portable review page, artwork and video cuts | jobs/<job-id>/review/ |
| Working files | .factory/work/<job-id>/ |
| Approved exports | Final Output/factory/<job-id>/ |
| Older working files and migration records | .factory/history/ |

## Review the pilot

[Open the Gym Bros Stick review](../jobs/gym-bros-stick-s01e01/review/Pilot-review.html) or [compare the two casts in 20 seconds](../jobs/gym-bros-stick-s01e01/review/Cast-comparison.mp4). Keep the review page and its media files together.

~~~powershell
.\scripts\video.ps1 list
.\scripts\video.ps1 status gym-bros-stick-s01e01
~~~

[Review the finished pilot](../Final%20Output/Free%20Trial.html) and compare the master, YouTube Shorts and Facebook Reels. The creator approved the script, cast, platform edits and three local voices for private production. Each finished cut now awaits acceptance. The earlier cast review retains its original temporary soundtrack for comparison. Publishing is disabled for this pilot.

## Edit one local file by hand

Use a fresh ID, for example `hand-cut-01`. This private review path uses the DevDay editor's frame conventions without opening or changing a DevDay job. It requires the local English Whisper model, FFmpeg, FFprobe and Arial Bold. It has no release or final-export command.

Save the decisions under `.factory/work/hand-cut-01/cuts.json`. Point `source` to a local file containing picture and speech. Use forward slashes in Windows JSON paths, or double each backslash.

~~~json
{
  "source": "D:/Footage/clip.mp4",
  "ranges": [
    ["00:00:05.000", "00:00:20.000"],
    ["00:00:32.000", "00:00:47.000"]
  ],
  "crop": "center"
}
~~~

Ranges are kept in the order written. Each includes its start and excludes its end. Use seconds or `HH:MM:SS.sss`. Boundaries round to the nearest output frame at 30 fps. This example needs at least 47 seconds of source and yields 30 seconds. Short or missing inputs stop preparation. Choose `left`, `center`, `right` or a fixed horizontal fraction from 0 to 1. Vertical overflow is centered. No face tracking runs.

~~~powershell
.\scripts\video.ps1 cut-prepare hand-cut-01 --input .factory/work/hand-cut-01/cuts.json
~~~

Review `jobs/hand-cut-01/captions.json` and edit only each cue's `text`. Use plain text and keep each cue short enough for two lines. Leave IDs, frame ranges and `timeline.json` intact. The original local Whisper word times and trimmed source audio stay under `.factory/work/hand-cut-01/`.

~~~powershell
.\scripts\video.ps1 cut-preview hand-cut-01
.\scripts\video.ps1 status hand-cut-01
~~~

Check the MP4, SRT, corrected timeline, QA and manifest under `jobs/hand-cut-01/review/<revision>/`. The 1080 × 1920 picture and AAC source audio share the same cut points. Review the first and last frame, each join, speech sync and caption placement. Stream timestamps alone cannot prove lip sync. Edit caption text and preview again to keep a new revision. For changed footage, cuts or crop, prepare a new ID. Keep both private folders out of Git.

## Create a job

For the channel's YouTube sports stories use [Sports mysteries with Milo](sports-mysteries.md). The reusable template starts with `scripts/video.ps1 new <id> --template sports-mystery` and keeps the same approval checkpoints.

Use scripts/video.ps1 new <id> --input <file.json>. The input is a UTF-8 JSON object. A minimal short job could start with

~~~json
{
  "topic":"An unexpected coach","objective":"Make the viewer laugh",
  "platforms":["youtube_shorts","facebook_reels"], "style":"expressive stickman",
  "content_type":"short_story","renderer":"stage","publishing":false,
  "cast":{"Sam":{"pitch":1.0,"color":"#2861DD"}},
  "research":"Original fiction, no trend claims","angles":["A lost whistle","Coach for a minute"]
}
~~~

Use lowercase hyphenated job and series IDs. FORMAT also accepts auto, stickman_series, long_educational, youtube_shorts, facebook_reels and youtube_long. Verify the inferred profile before asking for a choice. Set series to the folder name of a series/<id>/bible.json to load a cast. Keep sensitive voices private. Use assets/series/<id>, assets/projects/<job>, then assets/shared for cleared reusable assets. Never pick a different project's private presenter. Each series can have a style, recurring world, gags, arcs and a versioned cast. Read prior entries in series/<id>/episodes before drafting.

1. Save research, references and two or three angle titles in jobs/<id>/brief.json. After the user selects one, run choose <id> --angle "A lost whistle" --reviewer "operator name" with that actual selection. Editing the brief requires another direction review.
2. Save jobs/<id>/scenes.json. Every target has its own post. Supply at least one intentional change per target for multi-platform jobs. Override durations only if totals still match the brief. The following sample shows the schema for one short scene.

~~~json
{
 "scenes":[{"id":1,"duration_s":4,"beat":"hook","speaker":"Sam","characters":["Sam"],
 "line":"Someone took my whistle.","visual":"Sam looks around","camera":"medium","action":"talk",
 "background":"stage","props":[],"sfx":"pop","on_screen_text":"WHERE IS IT?"}],
 "cuts":{
   "youtube_shorts":{"title":"Where is it?","description":"A gym mystery","changes":{"1":{"on_screen_text":"MISSING WHISTLE"}}},
   "facebook_reels":{"title":"My first class","description":"What went missing?","changes":{"1":{"line":"Guess what I lost on my first day.","on_screen_text":"MY FIRST CLASS"}}}
 }
}
~~~

3. Run assets <id> and preview <id>. Review assets.json and MISSING.md. The Gym Bros Stick v2 preview uses 720 × 1280 at 20 fps. The standard preview uses 540 × 960 or 960 × 540 at 10 fps. The generic stage draws one to three figures with talk, pose, flex or illustration actions. For artwork set image to a short ID and place a cleared art-<id>_v1.png or .jpg in the asset scope. The highest numeric version in the first matching scope is used. A plate replaces the generic figures. The gym renderer is purpose-built for Gym Bros Stick, with 14 choreographed actions in workflows/factory/model.py. Detailed visual descriptions are directions for the artist. New motion needs implemented choreography. Neither renderer automatically turns arbitrary prose into movement.
4. Audio defaults to local English speech. To replace a line set recording to a unique basename under jobs/<id>/takes and supply a WAV plus a JSON object with speaker, exact line and starts containing word character offsets pos and seconds t. Use approved recordings. Local previews are free. A budget is information only and cannot authorize paid calls. Obtain separate exact quotes before using external providers. The CLI does not call paid APIs.
5. After checkpoint 2 only, record the actual signoff in a separate JSON file and run approve <id> --input <signoff.json>. Include revision and review from status, reviewer and boolean approved, script, timing, characters, assets, voices, platform_cuts. Approval of local speech requires use_local_voices true. Do not sign for the user. Run render <id> after approval. Standard delivers 30 fps at 1080 × 1920 or 1920 × 1080 under Final Output/factory/<id>/<revision>/<target>. Use --target for a single cut. Cinematic is a planning option until an appropriate renderer exists.
6. Use resume <id> after an interruption. Edit only the source files, then preview again. Shots are cached by inputs and software revision. An old approval cannot release a different cut. Never alter sealed packages. For accepted series masters run remember <id>. For educational spin-offs use derive <id> --input <ideas.json> with an array of 3 to 5 objects containing id, topic, hook and payoff. Child jobs restart at direction. Use metrics <id> --input <snapshot.json> with source, observed_at, platform and attributable measures for manual analytics ingestion.

## Explicit release only

Enable publishing only on a separately requested non-test brief before review. Validate current platform requirements and rights. Run plan <id> --target <platform> --input <details.json> after final QA. Supply destination, when, made_for_kids and synthetic. YouTube requires an exact channel ID and future timestamp with offset. Facebook requires a Page ID and immediate, and blocks cases needing manual disclosure. Plans and posts are local. Review title, description, disclosures, tags, thumbnail and scheduled time. Thumbnail is a local suggestion.

Only the human operator supplies approval.json beside the plan. It binds plan_sha256, video_sha256, target, destination, when, reviewer and explicit true values for approved, rights, qa and disclosures. Require an additional explicit instruction for publish <id> --target <platform> --explicit-release <approved plan hash>. Private process credentials are FACTORY_YOUTUBE_TOKEN or FACTORY_PAGE_TOKEN and FACTORY_META_VERSION. Never put tokens into job files. The upload journal blocks automatic retries. If the result is uncertain check the provider manually. A submission is not proof of publication. Connectors have offline tests only.

## Compatibility

Legacy commands in scripts/factory.ps1 still open their original jobs. Existing G-Edge, Three.js, Remotion and HyperFrames workflows remain available separately. The unified command uses a local Python vector stage, Windows speech and FFmpeg. The local launcher expects the Codex Python runtime, Pillow, NumPy, PowerShell 7, Windows English speech, Arial and .factory/bin/ffmpeg.exe and ffprobe.exe. The dashboard is deferred.

