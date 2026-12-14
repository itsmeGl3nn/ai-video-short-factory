// Regenerate subtitles directly from the same data as the composition.
const fs = require("node:fs");
const path = require("node:path");
require("../src/scenes.js");
const { id, scenes } = globalThis.lesson;
const timingPath = path.join(__dirname, "../assets/projects/video/g-edge/assets/audio/timing.json");
const recorded = fs.existsSync(timingPath) ? JSON.parse(fs.readFileSync(timingPath, "utf8")) : null;
function stamp(seconds) {
  return new Date(Math.round(seconds * 1000)).toISOString().slice(11, 23).replace(".", ",");
}
let offset = 0;
const entries = [];
for (const [sceneIndex, scene] of scenes.entries()) {
  const measured = recorded?.scenes[sceneIndex];
  if (recorded && (!measured || measured.lines.length !== scene.cues.length)) {
    throw new Error("The script changed. Reassemble the audio before exporting captions.");
  }
  for (const [index, [start, text]] of scene.cues.entries()) {
    if (measured) {
      const line = measured.lines[index];
      if (text !== line.text) throw new Error("Recorded timing belongs to a different caption script.");
      entries.push([entries.length + 1, stamp(line.startFrame / recorded.fps) + " --> " + stamp(line.captionEndFrame / recorded.fps), text].join("\r\n"));
      continue;
    }
    const end = scene.cues[index + 1]?.[0] ?? scene.duration;
    if (start < 0 || start >= end || end > scene.duration || scene.cues[0][0] !== 0) {
      throw new Error("Invalid caption times in " + scene.section);
    }
    entries.push([entries.length + 1, stamp(offset + start) + " --> " + stamp(offset + end), text].join("\r\n"));
  }
  offset += measured ? measured.durationFrames / recorded.fps : scene.duration;
}
const out = path.join(__dirname, "..", "Final Output/video/g-edge");
fs.mkdirSync(out, {recursive: true});
fs.writeFileSync(path.join(out, id + ".srt"), entries.join("\r\n\r\n") + "\r\n");
console.log(entries.length + " captions / " + offset + " seconds");
