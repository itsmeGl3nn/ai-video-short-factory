# Talking Explainer

The shared engine controls when a character speaks, blinks and gestures. Each renderer owns the art, pose choices and scene design. No asset lookup, speaker catalog, provider calls or publishing live here.

1. Write a question or hook, demonstrate the idea, explain the change and close with an example or payoff. Pick the gestures that fit the speaker.
2. Supply a voice-only mono PCM16 WAV and consecutive scenes aligned to the frame rate. Each scene has absolute start and end seconds and a words array. Each word provides spelling in `w` and absolute seconds in `s` and `e`. Use a sample rate divisible by 15, such as 48 kHz. Allow a measured pause of at least 0.3 seconds.
3. Call `timeline(wav, scenes, fps=30)` for per-scene mouth frames, blinks and accent strengths, plus a QA report. Mouth shapes approximate articulation from audio energy and frequency. They are not phoneme recognition. A smooth accent highlights the longest spoken word. Call `captions(words, max_chars, max_words)` to group text by length, punctuation and gaps.
4. Map these cues to the owning character. Inspect the actual encoded result. The gate requires at least 90% active word midpoints and at least 90% resting pause midpoints. Timing checks cannot establish visual quality or rights.

Keep source voice recordings, brand data and fitted character assets in their owning project. Use the [shared review rules](../qa/README.md).
