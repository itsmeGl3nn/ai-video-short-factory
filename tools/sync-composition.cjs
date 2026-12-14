// HyperFrames reads these times before launching its browser.
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(process.argv[2] || path.join(__dirname, "../assets/projects/video/g-edge"));
const data = JSON.parse(fs.readFileSync(path.join(root, "assets/audio/timing.json"), "utf8"));
require(path.join(root, "src/scenes.js"));
if (data.scenes.length !== lesson.scenes.length || data.fps !== 30 || !Number.isInteger(data.totalFrames)) {
  throw new Error("The measured audio timeline does not match the current film.");
}
data.scenes.forEach((timed, index) => {
  const scene = lesson.scenes[index];
  if (timed.lines.length !== scene.cues.length || timed.lines.some((line, i) => line.text !== scene.cues[i][1])) {
    throw new Error("The caption script changed since recording. Reassemble the audio before rendering.");
  }
});
for (const name of ["master.wav", "timing.js"]) fs.accessSync(path.join(root, "assets/audio", name));
const duration = String(data.totalFrames / data.fps);
const index = path.join(root, "index.html");
let html = fs.readFileSync(index, "utf8");
function replaceOnce(pattern, value) {
  if (!pattern.test(html)) throw new Error("Missing composition anchor: " + pattern.source);
  html = html.replace(pattern, value);
}
for (const id of ["main", "page"]) {
  replaceOnce(new RegExp('(<(?:main|div) id="' + id + '"[^>]*? data-duration=")[^"]*(")'), (_, before, after) => before + duration + after);
}
replaceOnce(/<!-- measured-timing -->[\s\S]*?<!-- \/measured-timing -->/,
  '<!-- measured-timing -->\n  <script src="assets/audio/timing.js"></script>\n  <!-- /measured-timing -->');
replaceOnce(/<!-- mastered-audio -->[\s\S]*?<!-- \/mastered-audio -->/,
  '<!-- mastered-audio -->\n    <audio id="lesson-master" class="clip" preload="auto" src="assets/audio/master.wav" data-start="0" data-duration="' + duration + '" data-track-index="1" data-volume="1"></audio>\n    <!-- /mastered-audio -->');
fs.writeFileSync(index, html);
console.log("Scene and master track timeline: " + data.totalFrames + " frames at " + data.fps + " fps.");
