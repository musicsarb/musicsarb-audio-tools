import tempfile
import unittest
from pathlib import Path

import mido
import numpy as np
import soundfile as sf

from musicsarb import analyze, compare, key, midi_check, tempo


class Diagnostics(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a = Path(tmp.name) / "a.wav"
        self.b = Path(tmp.name) / "b.wav"

    def test_level_difference(self):
        x = .25 * np.sin(2 * np.pi * 440 * np.arange(44100) / 44100)
        sf.write(self.a, x, 44100)
        sf.write(self.b, x / 2, 44100)
        report = compare(self.a, self.b)
        self.assertAlmostEqual(report["gain_for_first_db"], -6.02, delta=.03)

    def test_silence(self):
        sf.write(self.a, np.zeros(44100), 44100)
        report = analyze(self.a)
        for field in ("estimated_bpm", "integrated_lufs", "estimated_key"):
            self.assertIsNone(report[field])
        with self.assertRaises(ValueError):
            compare(self.a, self.a)

    def test_peak(self):
        sf.write(self.a, [[1., -.5], [0., 0.]], 44100)
        self.assertEqual(analyze(self.a)["near_full_scale_samples"], 1)

    def test_clicks(self):
        x = np.zeros(44100 * 8)
        x[4410::22050] = 1
        self.assertEqual(tempo(x, 44100), 120)

    def test_profile(self):
        t = np.arange(44100) / 44100
        x = sum(np.sin(2 * np.pi * f * t) for f in (261.63, 329.63, 392))
        self.assertEqual(key(x, 44100), "C major")

    def test_note_pairs(self):
        path = self.a.with_suffix(".mid")
        file = mido.MidiFile()
        track = file.add_track()
        for note, velocity in [(60, 80), (60, 0), (63, 0), (62, 75)]:
            track.append(mido.Message("note_on", note=note, velocity=velocity))
        file.save(path)
        report = midi_check(path)
        self.assertEqual(report["unmatched_offs"], 1)
        self.assertEqual(report["unclosed_notes"], 1)
        self.assertEqual(report["note_ons"], 2)

    def test_batch_preserves_order_and_input(self):
        from musicsarb import batch
        sf.write(self.a, np.zeros(512), 44100)
        original = self.a.read_bytes()
        report = batch([self.b, self.a])
        self.assertEqual(report["failed"], 1)
        self.assertEqual([r["file"] for r in report["results"]], ["b.wav", "a.wav"])
        self.assertIn("analysis", report["results"][1])
        self.assertNotIn(str(self.a.parent), str(report))
        self.assertEqual(original, self.a.read_bytes())

    def test_batch_cli_partial_failure(self):
        import json
        import subprocess
        import sys
        sf.write(self.a, np.zeros(256), 44100)
        run = subprocess.run([sys.executable, "-m", "musicsarb", "batch",
                              self.a, self.b], text=True, capture_output=True)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)["total"], 2)

    def test_multichannel_rejected(self):
        sf.write(self.a, np.zeros((1000, 3)), 48000)
        with self.assertRaisesRegex(ValueError, "mono or stereo"):
            analyze(self.a)

    def test_nonfinite_rejected(self):
        sf.write(self.a, np.array([np.nan]), 48000, subtype="FLOAT")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            analyze(self.a)

    def test_overload_warning(self):
        x = np.sin(2 * np.pi * 440 * np.arange(44100) / 44100)
        quiet = .1 * x
        quiet[100] = .9
        sf.write(self.a, quiet, 44100)
        sf.write(self.b, .5 * x, 44100)
        self.assertTrue(compare(self.a, self.b)["exceeds_full_scale"])
        self.assertFalse(compare(self.b, self.a)["exceeds_full_scale"])

    def test_midi_channels_are_independent(self):
        path = self.a.with_suffix(".mid")
        song = mido.MidiFile()
        track = song.add_track()
        track.append(mido.Message("note_on", channel=0, note=55))
        track.append(mido.Message("note_off", channel=1, note=55))
        song.save(path)
        report = midi_check(path)
        self.assertEqual(report["unclosed_notes"], 1)
        self.assertEqual(report["unmatched_offs"], 1)
