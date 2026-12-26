# Asset specs and generation prompt templates

Verify current platform specs before locking sizes; they change.

## Sizes (defaults)
- Shorts / Reels frame: 1080x1920 (9:16)
- Long video frame: 1920x1080 (16:9)
- Backgrounds: render at or above frame size; for slow pans make them 1.3-2x wider or taller
- Character sheets: 2048 px on the long side, transparent PNG
- Props: 1024 px on the long side, transparent PNG
- Audio: WAV or high-bitrate MP3, normalized; voices from ElevenLabs

## Caption safe zones (9:16)
Keep key action and faces out of the top ~12% and bottom ~20% of the frame, where platform UI and captions sit. Confirm against the current platform UI.

## Character reference sheet prompt template
```
Character reference sheet of <NAME>, <one-line role>.
Style: <ANIMATION_STYLE>. Palette: <3-5 colors>. Line weight: <thin/medium/bold>.
Views: front, three-quarter, side. Expressions: neutral, happy, angry, shocked, smug.
Appearance: <from Character Bible>. Outfit: <...>.
Plain transparent or flat background. Consistent proportions across all views. No text.
```

## Background prompt template
```
Background plate: <LOCATION NAME>, <time of day>, <mood>.
Style: <ANIMATION_STYLE>. Ratio: <9:16 or 16:9>. Camera: <wide / mid / close>.
Leave the top and bottom areas visually quiet for captions. No characters, no text.
Variants needed: <day, night, damaged, etc.>
```

## Prop prompt template
```
Single prop: <ITEM>. Style: <ANIMATION_STYLE>. Isolated on a transparent background.
Same line weight and palette as the characters. No shadow baked in unless requested.
```

## Stickman rig notes
- Keep one master stickman rig per series: head size, line width, joint style fixed
- Store pose and expression libraries per character in `animations/`
- Reuse backgrounds and props across all episodes; vary only what the story needs

## Audio notes
- Music: state mood, tempo, length, loop or no loop; avoid anything that resembles a known track
- SFX: one row per cue with scene id and timing
- Voices: one voice_id per speaker, stored in `characters/<name>/voice.json`
