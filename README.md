# MusicSarb Audio Tools

**Check a mix before you export the next version.** Measure loudness, compare two renders, scan a batch of files or track down a stuck MIDI note. Each command prints JSON and leaves your originals untouched.

[Quick start](#quick-start) · [Compare mixes](#compare-mixes) · [Batch reports](#batch-reports) · [MIDI checks](#midi-checks) · [Measurement limits](#measurement-limits)

## Quick start

Install Python 3.10 or newer. Open a terminal in the folder containing `pyproject.toml` and run these commands in a virtual environment.

```sh
python -m pip install .
musicsarb --version
musicsarb analyze "mix.wav"
```

Use your own file paths. WAV and FLAC are recommended. Other formats depend on your installed libsndfile. If the shell cannot find the command, use `python -m musicsarb` in place of `musicsarb`.

| Question | Report fields |
| --- | --- |
| How loud is the whole track? | `integrated_lufs`, `rms_dbfs` |
| How close is it to full scale? | `sample_peak_dbfs`, `near_full_scale_samples` |
| What did I export? | `seconds`, `sample_rate`, `channels`, `max_dc_offset` |
| What tempo and key might fit? | `estimated_bpm`, `estimated_key` |

A JSON `null` means that measurement was unavailable.

## Compare mixes

```sh
musicsarb compare "mix.wav" "reference.flac"
```

The first file is the one you would adjust. The second is the target. For a mix at −16 LUFS with a −2 dBFS peak and a reference at −12 LUFS, the relevant fields would read

```json
{
  "gain_for_first_db": 4.0,
  "predicted_sample_peak_dbfs": 2.0,
  "exceeds_full_scale": true
}
```

Here, boosting the mix by 4 dB would push its sample peak above full scale. For a level-matched listening comparison, turn the reference down by 4 dB instead. The command only calculates gain.

## Batch reports

```sh
musicsarb batch "mix 1.wav" "mix 2.wav" "master.flac" > report.json
```

Files are processed one at a time in input order. Each entry in `results` has a filename and either an analysis or an error. A failed file does not stop the remaining checks. Exit status 0 means success, 1 means a batch included failures and 2 indicates a usage or single-file error.

## MIDI checks

```sh
musicsarb midi "part.mid"
```

Check `unclosed_notes` for missing releases and `unmatched_offs` for releases without a matching start. The report also lists tracks, ticks per beat and note starts.

## Privacy

Analysis runs locally without network calls or API keys. Batch reports include filenames. Review those names before sharing a report. Keep recordings, client files and credentials outside the repository.

## Measurement limits

- Audio must be mono or stereo at 8 kHz or higher. The complete file is decoded into memory. Use short exports on memory-constrained devices.
- Sample peaks exclude intersample peaks. Samples at or above 0.999 absolute amplitude are counted per channel. This is a warning indicator and cannot establish clipping by itself.
- Loudness uses pyloudnorm. Silence, gated material or clips shorter than 400 ms can return null. Comparison requires two measurable files.
- Tempo and key use the first 90 seconds summed to mono. Tempo follows repeated attacks from 60 to 200 BPM and needs at least four seconds. Half-time and double-time readings are possible. Key uses spectral peaks and Krumhansl–Kessler profiles. Treat both estimates as hints, especially for sparse or changing arrangements.
- MIDI checks pair note events by channel and pitch across merged tracks, including zero-velocity note releases. They support type 0 and 1 files with metrical timing. Sustain pedal behavior and device-specific messages are outside the check.

## Development

ChatGPT and Codex assisted with coding and testing. Contributors can use [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) in Codex to review changes or suggest tests using synthetic audio. The toolkit runs locally and requires no OpenAI account or API key.

Run `python -m unittest -v` after installation. The tests generate temporary audio and MIDI data locally.

To [report an issue](https://github.com/musicsarb/musicsarb-audio-tools/issues), include your operating system, Python version, toolkit version and a minimal example using synthetic data. Remove personal paths and file names.

## Changes in 0.2.0

- Analyze multiple exports with one command and keep results for readable files.
- Flag predicted sample peaks above full scale when comparing mixes.
- Check the installed version with `musicsarb --version`.
- Run the test suite directly from the project root.

## License

[MIT](LICENSE) · MusicSarb
