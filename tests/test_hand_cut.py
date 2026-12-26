"""Offline checks. No providers, footage, or existing jobs are used."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from workflows.core.files import ROOT, digest, read_json, save
from workflows.core.hand_cut import build_timeline, cues, corrected, srt, source_file
from workflows.factory import hand_cut

RANGES = [["00:00:05.000", "00:00:20.000"], ["00:00:32.000", "00:00:47.000"]]


class TimelineTests(TestCase):
    def test_requested_ranges(self):
        t = build_timeline(RANGES, "center", 48)
        self.assertEqual((t["fps"], t["frames"], t["crop"]), (30, 900, 0.5))
        self.assertEqual([(s["trim"], s["from"], s["end"]) for s in t["shots"]],
                         [(150, 0, 450), (960, 450, 900)])
        self.assertEqual([a["trim"] for a in t["audio"]], [150, 960])

    def test_uses_input_order_and_rounds_once(self):
        t = build_timeline([[2.05, 3.1], [0, 1.016]], "left", 6)
        self.assertEqual([s["trim"] for s in t["shots"]], [62, 0])
        self.assertEqual((t["frames"], t["crop"]), (61, 0))
        self.assertEqual(build_timeline([[0, 1]], "right", 1)["crop"], 1)
        self.assertEqual(build_timeline([[0, 1]], 0.33, 1)["crop"], 0.33)

    def test_no_implicit_cut_or_crop(self):
        for ranges in ([], [[3, 2]], [[0, 0.01]], [[-1, 3]], [[0, 60]], [["00:61:01", 4]],
                       [[False, 2]], [["[start]", "[end]"]], [[0, float("nan")]]):
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                build_timeline(ranges, "center", 47)
        for position in ("speaker", 1.2, True, None):
            with self.assertRaises(ValueError):
                build_timeline(RANGES, position, 47)

    def test_speech_is_clamped_to_each_shot_and_corrections_persist(self):
        t = build_timeline(RANGES, "center", 47)
        words = [[dict(start=14.64, end=15.21, word="Blue.")],
                 [dict(start=0.0, end=0.52, word="Gold.")]]
        raw = cues(t, words)
        self.assertEqual((raw[0]["end"], raw[1]["from"]), (450, 450))
        fixed = corrected(raw, [dict(raw[0], text="Blue train."), raw[1]])
        self.assertEqual(raw[0]["text"], "Blue.")
        self.assertIn("00:00:15,000\nBlue train.", srt(fixed))
        for bad in ([], [dict(raw[0], text=""), raw[1]], [dict(raw[0], end=451), raw[1]],
                    [dict(raw[0], text=r"{\pos(0,0)}caption"), raw[1]]):
            with self.assertRaises(ValueError):
                corrected(raw, bad)

    def test_source_must_exist_locally(self):
        for value in ("https://host/x.mp4", r"\\server\share\x.mp4",
                      "[paste your path here]", str(ROOT/"missing-example-video.mp4")):
            with self.assertRaises(ValueError):
                source_file(value)


class PrivateJobTests(TestCase):
    def setUp(self):
        parent = ROOT/".factory/work"
        parent.mkdir(parents=True, exist_ok=True)
        folder = TemporaryDirectory(dir=parent)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.source = self.root/"Private file.mp4"
        self.source.write_bytes(b"original")
        self.spec = dict(source=str(self.source), ranges=RANGES, crop="center")

    def test_refuses_to_write_into_existing_jobs(self):
        job = self.root/"jobs"/"other"
        job.mkdir(parents=True)
        save(job/"timeline.json", {"shots":[]})
        with self.assertRaises(ValueError):
            hand_cut.prepare(self.root, "other", self.spec)
        with self.assertRaises(ValueError):
            hand_cut.preview(self.root, "other")
        self.assertEqual(list(job.iterdir()), [job/"timeline.json"])
        with self.assertRaises(ValueError):
            hand_cut.prepare(self.root, "../outside", self.spec)

    def prepare_job(self):
        def extract(source, timeline, wav):
            wav.write_bytes(b"private audio")
        with patch.object(hand_cut, "duration", return_value=48), \
             patch.object(hand_cut, "trim_audio", side_effect=extract), \
             patch.object(hand_cut, "transcribe", return_value=[
                 [dict(start=1, end=2, word="train")], [dict(start=1, end=2, word="park")]]):
            hand_cut.prepare(self.root, "cut", self.spec)
        job = self.root/"jobs/cut"
        self.assertFalse((job/"review").exists())
        self.assertEqual(read_json(job/"timeline.json")["frames"], 900)
        self.assertTrue((job/"captions.json").is_file())
        self.assertFalse((self.root/"Final Output").exists())
        return job

    def test_preparation_is_private_and_changes_block_preview(self):
        job = self.prepare_job()
        with patch.object(hand_cut, "encode") as encoder:
            self.source.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "ource"):
                hand_cut.preview(self.root, "cut")
            self.source.write_bytes(b"original")
            save(job/"timeline.json", {})
            with self.assertRaisesRegex(ValueError, "imeline"):
                hand_cut.preview(self.root, "cut")
            encoder.assert_not_called()

    def test_failed_transcription_can_retry_without_replacing_evidence(self):
        def extract(source, timeline, wav):
            wav.write_bytes(b"failed attempt")
        with patch.object(hand_cut, "duration", return_value=48), \
             patch.object(hand_cut, "trim_audio", side_effect=extract), \
             patch.object(hand_cut, "transcribe", side_effect=RuntimeError("no speech")):
            with self.assertRaisesRegex(RuntimeError, "no speech"):
                hand_cut.prepare(self.root, "cut", self.spec)
        self.assertFalse((self.root/"jobs/cut").exists())
        earlier = next((self.root/".factory/work/cut").rglob("source.wav"))
        self.prepare_job()
        self.assertEqual(earlier.read_bytes(), b"failed attempt")

    def test_text_edits_make_new_reviews_and_originals_are_verified(self):
        job = self.prepare_job()
        def fake_encode(source, t, wav, rows, dest):
            (dest/"video.mp4").write_bytes(rows[0]["text"].encode())
        def fake_check(file, t):
            return {"sha256": digest(file)}
        with patch.object(hand_cut, "encode", side_effect=fake_encode) as encoder, \
             patch.object(hand_cut, "check_video", side_effect=fake_check):
            first = hand_cut.preview(self.root, "cut")
            self.assertEqual(first, hand_cut.preview(self.root, "cut"))
            self.assertEqual(encoder.call_count, 1)
            edited = read_json(job/"captions.json")
            edited[0]["text"] = "Blue train"
            save(job/"captions.json", edited)
            second = hand_cut.preview(self.root, "cut")
            self.assertNotEqual(first["video"], second["video"])
            self.assertIn("Blue train", Path(second["subtitles"]).read_text(encoding="utf8"))
            self.assertEqual(Path(first["video"]).read_bytes(), b"train")
            self.assertTrue(Path(second["video"]).is_relative_to(job/"review"))
            Path(second["video"]).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Changed review"):
                hand_cut.preview(self.root, "cut")
            self.assertEqual(encoder.call_count, 2)
