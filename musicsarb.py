"""Read-only local audio and MIDI diagnostics."""
import argparse
import json
import math
from pathlib import Path
from collections import Counter

import mido
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import signal


__version__ = "0.2.0"


def db(value):
    return round(20 * math.log10(value), 2) if value > 0 else None


def tempo(x, rate):
    """Estimate the dominant repeating attack period from a 100 Hz envelope."""
    step = round(rate / 100)
    n = len(x) // step
    if n < 400:
        return None
    energy = np.sqrt(np.mean(x[:n * step].reshape(n, step) ** 2, axis=1))
    attacks = np.maximum(np.diff(energy), 0)
    if not attacks.any() or np.sum(attacks > attacks.max() * .2) < 4:
        return None
    attacks -= attacks.mean()
    ac = signal.correlate(attacks, attacks, method="fft")[len(attacks)-1:]
    lag = int(np.argmax(ac[30:101])) + 30
    if ac[lag] <= .2 * ac[0]:
        return None
    return round(60 * rate / (lag * step), 1)


def key(x, rate):
    """Compare octave-folded spectral peaks to major and minor profiles."""
    size = 2 ** math.ceil(math.log2(rate / 6))
    if len(x) < size:
        return None
    window = np.hanning(size)
    spectrum = np.zeros(size // 2 + 1)
    for start in range(0, len(x) - size + 1, size // 2):
        spectrum += abs(np.fft.rfft(x[start:start + size] * window))
    peaks = signal.find_peaks(spectrum, height=.03 * spectrum.max())[0]
    hz = peaks * rate / size
    valid = (hz >= 55) & (hz <= 2000)
    pitch = np.rint(69 + 12 * np.log2(hz[valid] / 440)).astype(int) % 12
    chroma = np.bincount(pitch, weights=spectrum[peaks[valid]], minlength=12)
    if np.sum(chroma > chroma.max() * .1) < 3:
        return None
    profiles = {
        "major": [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],
        "minor": [6.33,2.68,3.52,5.38,2.6,3.53,2.54,4.75,3.98,2.69,3.34,3.17],
    }
    names = "C C# D D# E F F# G G# A A# B".split()
    if np.ptp(chroma) == 0:
        return None
    score, label = max(
        (np.corrcoef(chroma, np.roll(profile, i))[0, 1], f"{name} {mode}")
        for mode, profile in profiles.items() for i, name in enumerate(names)
    )
    return label if score >= .5 else None


def analyze(path):
    data, rate = sf.read(path, always_2d=True)
    if data.shape[1] > 2 or rate < 8000 or not len(data):
        raise ValueError("Use nonempty mono or stereo audio at 8 kHz or higher")
    if not np.isfinite(data).all():
        raise ValueError("Non-finite audio samples")
    duration = len(data) / rate
    rms = np.sqrt(np.mean(data ** 2))
    loudness = None
    if duration >= .4 and rms > 0:
        level = pyln.Meter(rate).integrated_loudness(data)
        if math.isfinite(level):
            loudness = round(float(level), 2)
    excerpt = data[:rate * 90].mean(axis=1)
    return dict(seconds=round(duration, 3), sample_rate=rate, channels=data.shape[1],
                sample_peak_dbfs=db(abs(data).max()), rms_dbfs=db(rms),
                near_full_scale_samples=int((abs(data) >= .999).sum()),
                max_dc_offset=round(float(abs(data.mean(axis=0)).max()), 6),
                integrated_lufs=loudness, estimated_bpm=tempo(excerpt, rate),
                estimated_key=key(excerpt, rate))


def compare(first, second):
    a, b = analyze(first), analyze(second)
    levels = a["integrated_lufs"], b["integrated_lufs"]
    if None in levels:
        raise ValueError("Both files need measurable integrated loudness")
    gain = round(levels[1] - levels[0], 2)
    peak = round(a["sample_peak_dbfs"] + gain, 2)
    return dict(first=a, second=b, gain_for_first_db=gain,
                predicted_sample_peak_dbfs=peak, exceeds_full_scale=peak > 0)


FILE_ERRORS = (OSError, RuntimeError, ValueError, EOFError, KeyError, OverflowError)


def batch(paths):
    """Process files in order, keeping failed entries in the report."""
    results = []
    failed = 0
    for path in paths:
        row = {"file": Path(path).name}
        try:
            row["analysis"] = analyze(path)
        except FILE_ERRORS:
            # Keep absolute paths and decoder-specific messages out of batch JSON.
            row["error"] = "Cannot analyze audio. Check format, access and duration."
            failed += 1
        results.append(row)
    return {"total": len(results), "failed": failed, "results": results}


def midi_check(path):
    song = mido.MidiFile(path)
    if song.type == 2 or song.ticks_per_beat <= 0:
        raise ValueError("Use type 0 or 1 MIDI with positive ticks per beat")
    active = Counter()
    notes = unmatched = 0
    for msg in song.merged_track:
        if msg.type not in ("note_on", "note_off"):
            continue
        pair = msg.channel, msg.note
        if msg.type == "note_on" and msg.velocity:
            active[pair] += 1
            notes += 1
        elif active[pair]:
            active[pair] -= 1
        else:
            unmatched += 1
    return dict(tracks=len(song.tracks), ticks_per_beat=song.ticks_per_beat,
                note_ons=notes, unmatched_offs=unmatched, unclosed_notes=sum(active.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"musicsarb {__version__}")
    commands = parser.add_subparsers(required=True)
    for func, count, help_text in [
        (analyze, 1, "Measure audio levels and estimate tempo and key"),
        (compare, 2, "Calculate gain to match the first file to the second"),
        (batch, "+", "Analyze multiple audio files in order"),
        (midi_check, 1, "Check MIDI note pairs"),
    ]:
        name = "midi" if func is midi_check else func.__name__
        sub = commands.add_parser(name, help=help_text, description=help_text)
        sub.add_argument("files", nargs=count, metavar="FILE")
        sub.set_defaults(func=func)
    args = parser.parse_args()
    try:
        report = batch(args.files) if args.func is batch else args.func(*args.files)
        print(json.dumps(report, indent=2, allow_nan=False))
    except FILE_ERRORS as exc:
        parser.error(str(exc) or "Invalid or truncated file")
    if report.get("failed"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
