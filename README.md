# MusicSarb Audio Tools

Check a mix, compare the loudness of two exports, or find missing MIDI note releases from the command line. All analysis runs locally. The commands read your files and print JSON without saving audio or sending data anywhere.

## Quick start

Use Python 3.10 or newer. From the extracted repository, run the following in a virtual environment.

```sh
python -m pip install .
musicsarb analyze "mix.wav"
musicsarb compare "mix.wav" "reference.flac"
musicsarb midi "part.mid"
```

Replace the example paths with local files. WAV and FLAC are recommended. Other formats depend on your installed libsndfile. You can also use `python -m musicsarb` in place of `musicsarb`.

## Reading a report

| Command | What to look for |
| --- | --- |
| analyze | Duration, sample rate, channels, sample peak, RMS, integrated LUFS, maximum absolute channel DC offset, near-full-scale sample count, tempo and key estimates |
| compare | Gain in dB to apply to the first file to match the second, plus the resulting estimated sample peak |
| midi | Track count, ticks per beat, note starts, unmatched releases and notes still open at the end |

For example, if the first file measures −12 LUFS and the second measures −15 LUFS, the suggested gain is −3 dB. A predicted peak above 0 dBFS signals potential overload. The command leaves both originals untouched.

## Measurement limits

- Audio must be mono or stereo at 8 kHz or higher. The complete file is decoded into memory. Use short exports on memory-constrained devices.
- Sample peaks exclude intersample peaks. Samples at or above 0.999 absolute amplitude are counted per channel. This is a warning indicator and cannot establish clipping by itself.
- Loudness uses pyloudnorm. Silence, gated material or clips shorter than 400 ms can return null. Comparison requires two measurable files.
- Tempo and key use the first 90 seconds summed to mono. Tempo follows repeated attacks from 60 to 200 BPM and needs at least four seconds. Half-time and double-time readings are possible. Key uses spectral peaks and Krumhansl–Kessler profiles. Treat both estimates as hints, especially for sparse or changing arrangements.
- MIDI checks pair note events by channel and pitch across merged tracks, including zero-velocity note releases. They support type 0 and 1 files with metrical timing. Sustain pedal behavior and device-specific messages are outside the check.

## Development

ChatGPT and Codex assisted with coding and testing. Contributors can use [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) in Codex to review changes or suggest tests using synthetic audio. The toolkit runs locally and requires no OpenAI account or API key.

Run `python -m unittest discover -s tests -v` after installation. Tests generate their own temporary signals and MIDI events. The Git ignore rules allow only listed project files. Update the list deliberately when adding source files. Keep personal media and credentials outside the project.

Released under the MIT License.
