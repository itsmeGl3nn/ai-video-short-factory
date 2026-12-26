# Sports mysteries with Milo

Use this template for the channel’s curiosity stories through sports. [The baseball pilot](../jobs/strike-three-still-safe/review/index.html) demonstrates the same character animation as the Facebook Reels, with a dedicated YouTube cut. The [template](../workflows/shorts-factory/briefs/sports-mystery.json) lives in the Shorts library. The [unified factory](unified-factory.md) handles direction, validation, local previews and signoff.

## Start a story

Ask the factory to suggest two or three sports mysteries for Milo. An example request follows.

> Make a YouTube sports mystery with Milo about a shot that comes back off the post. Open on what looks impossible. Make me guess before the replay. Keep it under 45 seconds. Show me the angles first.

~~~powershell
.\scripts\video.ps1 new post-puzzle --template sports-mystery
.\scripts\video.ps1 validate-brief post-puzzle
~~~

Use a fresh ID. The example starts with a fictional football practice. Adapt the generated brief before reviewing it, or pass a JSON file of overrides with --input. Keep two or three distinct angles. For a real rule include its conditions, a dated source and a separate description of the fictional play. Check every claim. Keep visuals original.

When the operator has picked an angle, use the exact selected text and the actual reviewer.

~~~powershell
.\scripts\video.ps1 choose post-puzzle --angle "<selected angle>" --reviewer "<reviewer>"
.\scripts\video.ps1 outline post-puzzle
~~~

Outline creates editable, empty lines and labels in scenes.json once. It cannot replace an existing script. Fill the visual direction, spoken lines, on-screen labels, YouTube title and description. Keep meaningful beats legible on mute. Each story row lists beat, seconds, camera, pose and direction. Set total_duration_s to the sum, from 20 to 44.9 seconds.

| Beat | Job |
|---|---|
| Hook | Start with a puzzling consequence and a question within three seconds. |
| Guess | Show Milo making the obvious assumption. |
| Test | Let him act on it. |
| Clue | Expose the detail he missed. |
| Replay | Slow down the exact action. |
| Reveal | Give one plain-English explanation. |
| Proof | Trace the consequence visually. |
| Reaction | End on Milo’s payoff or a callback to frame one. |

Use 2–6 seconds per beat after the hook. Limit spoken lines to 14 words and labels to 26 characters. Optional phrases must join to the spoken line exactly, each with one to five words. The active word lights up with the local voice. The same boundaries drive captions.srt.

## Animation and art

[The stage](../workflows/factory/sports-stage.cjs) calls the [existing Milo rig](../workflows/factory/gym-cast.cjs) with custom hand contacts and expressions. Use wide, detail, replay, trace and reaction for the ball demonstrations. The starter sets show a football at a post, a basketball at a rim or a tennis ball at the net. The baseball sequence is specific to an uncaught third strike. It uses a new stadium and equipment sheet scoped to its job. New plays need matching choreography and cleared artwork. Changing prose alone cannot invent a new move. Keep previous job assets private. Leave the existing Facebook series, legacy park skit and sports renders intact.

~~~powershell
.\scripts\video.ps1 assets post-puzzle
.\scripts\video.ps1 preview post-puzzle
.\scripts\video.ps1 status post-puzzle
~~~

Review the portrait preview with and without sound. Check contact, subtitle legibility, speech, the factual answer and thumbnail. The preview is private. Follow the unified approval steps before producing a full-resolution cut. Publishing is disabled by default.
