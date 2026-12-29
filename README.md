# MusicSarb Audio Tools

[![Tests](https://github.com/musicsarb/musicsarb-audio-tools/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/musicsarb/musicsarb-audio-tools/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/musicsarb/musicsarb-audio-tools?color=blue)](https://github.com/musicsarb/musicsarb-audio-tools/releases)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Open-source audio analysis tools for music producers, audio engineers and developers.**

Measure loudness, compare mixes, estimate tempo and musical key, analyze multiple audio exports and identify MIDI note errors directly from the command line.

All analysis runs locally and leaves your original files untouched.

[Features](#features) · [Installation](#installation) · [Usage](#usage) · [Testing](#testing) · [Roadmap](#roadmap) · [Contributing](#contributing)

---

## Features

| Feature | Description |
| --- | --- |
| BPM Detection | Estimate the tempo of audio files |
| Key Estimation | Identify likely major and minor keys |
| Loudness Analysis | Measure integrated LUFS |
| Peak Analysis | Measure sample peaks and RMS levels |
| Audio Diagnostics | Detect near-full-scale samples and DC offset |
| Loudness Comparison | Calculate gain differences between two mixes |
| Batch Processing | Analyze multiple audio files in one command |
| MIDI Validation | Identify unmatched and unclosed MIDI notes |
| JSON Reports | Generate machine-readable analysis reports |
| Local Processing | Analyze files without uploading audio |

## Installation

### Requirements

- Python 3.10 or newer
- pip
- Git if cloning the repository

### Clone the repository

```bash
git clone https://github.com/musicsarb/musicsarb-audio-tools.git
cd musicsarb-audio-tools
```

### Install

```bash
python -m pip install .
```

### Verify installation

```bash
musicsarb --version
```

Expected output:

```text
musicsarb 0.2.0
```

If the command is unavailable, use `python -m musicsarb` instead.

## Usage

### 1. Analyze an audio file

```bash
musicsarb analyze "mix.wav"
```

The analysis includes:

- Audio duration
- Sample rate
- Channel count
- Sample peak level
- RMS level
- Integrated loudness
- Near-full-scale sample count
- Maximum DC offset
- Estimated BPM
- Estimated musical key

WAV and FLAC are recommended. Additional format support depends on the installed libsndfile version.

### 2. Compare two mixes

```bash
musicsarb compare "mix.wav" "reference.flac"
```

Calculate the gain required for the first audio file to match the integrated loudness of the second.

Example report excerpt:

```json
{
  "gain_for_first_db": 4.0,
  "predicted_sample_peak_dbfs": 2.0,
  "exceeds_full_scale": true
}
```

This example indicates that increasing the first mix by 4 dB would push its predicted sample peak above full scale.

The command calculates gain without modifying either audio file.

### 3. Batch audio analysis

```bash
musicsarb batch "mix1.wav" "mix2.wav" "master.flac"
```

Save the results as a JSON report:

```bash
musicsarb batch "mix1.wav" "mix2.wav" "master.flac" > report.json
```

Files are processed individually in input order. If one file fails, the remaining files can still be analyzed.

### 4. MIDI validation

```bash
musicsarb midi "melody.mid"
```

Detect:

- Unclosed MIDI notes
- Unmatched note-off events
- Total note starts
- MIDI track count
- Ticks per beat

### 5. Command-line help

```bash
musicsarb --help
```

## Command Reference

| Command | Purpose |
| --- | --- |
| `musicsarb analyze` | Analyze a single audio file |
| `musicsarb compare` | Compare integrated loudness |
| `musicsarb batch` | Analyze multiple audio files |
| `musicsarb midi` | Validate MIDI note events |
| `musicsarb --version` | Display installed version |
| `musicsarb --help` | Display available commands |

## Dependencies

| Library | Purpose |
| --- | --- |
| NumPy | Numerical processing |
| SciPy | Digital signal processing |
| SoundFile | Audio file decoding |
| pyloudnorm | Integrated loudness measurement |
| Mido | MIDI file processing |

Dependencies are installed automatically through pip.

## Testing

The project includes 12 automated tests covering audio analysis, loudness comparison, batch processing, MIDI validation and error handling.

Run the test suite:

```bash
python -m unittest -v
```

Tests generate temporary synthetic audio and MIDI data locally.

GitHub Actions is configured to test the project across Python 3.10, 3.11 and 3.12.

[View GitHub Actions](https://github.com/musicsarb/musicsarb-audio-tools/actions)

## Privacy

- Local audio processing
- No audio uploads required
- No API keys required
- No OpenAI account required
- Original audio files remain unchanged

Batch reports contain filenames. Review reports before sharing them publicly.

## Measurement Limits

- Audio must be mono or stereo at 8 kHz or higher.
- Audio files are decoded into memory.
- BPM estimation operates approximately between 60 and 200 BPM.
- Tempo and key estimation use the first 90 seconds of audio.
- Half-time and double-time tempo readings are possible.
- Musical key detection is an estimate.
- Sample peak measurements exclude intersample peaks.
- Near-full-scale samples do not necessarily indicate clipping.
- Silence and very short audio clips may return unavailable loudness measurements.
- MIDI validation supports type 0 and type 1 files with metrical timing.

A JSON `null` indicates that a measurement was unavailable.

## AI-Assisted Development

MusicSarb Audio Tools was developed with assistance from OpenAI ChatGPT and Codex.

Contributors can use [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) in Codex to assist with:

- Code review
- Debugging
- Automated test development
- Documentation
- Performance optimization
- Future feature development

The audio analysis engine runs independently using local Python libraries.

## Changelog

### v0.2.0

- Added batch audio analysis
- Added predicted peak overload warnings
- Improved command-line help
- Added version reporting
- Expanded automated tests from 6 to 12
- Improved error handling
- Updated documentation

### v0.1.0

- Initial audio analysis toolkit
- BPM and musical key estimation
- Integrated LUFS measurement
- RMS and sample peak analysis
- Loudness comparison
- MIDI note validation

[View Releases](https://github.com/musicsarb/musicsarb-audio-tools/releases)

## Roadmap

- [x] Audio analysis
- [x] BPM and key estimation
- [x] Loudness comparison
- [x] MIDI validation
- [x] Batch audio processing
- [x] JSON reporting
- [x] Automated test suite
- [ ] Waveform visualization
- [ ] Frequency spectrum analysis
- [ ] Stereo correlation measurement
- [ ] True peak measurement
- [ ] CSV report export
- [ ] Improved tempo detection
- [ ] Desktop graphical interface

Roadmap items are proposed improvements and may change.

## Contributing

Contributions, bug reports and feature suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Add or update tests.
5. Run the test suite.
6. Submit a pull request.

Use synthetic test data or audio you have permission to distribute.

## Support

Found a bug or have a feature suggestion?

[Open an Issue](https://github.com/musicsarb/musicsarb-audio-tools/issues)

Include your operating system, Python version, toolkit version and a minimal reproducible example.

## Author

**MusicSarb**

[GitHub Profile](https://github.com/musicsarb) · [Repository](https://github.com/musicsarb/musicsarb-audio-tools)

## License

Distributed under the [MIT License](LICENSE).

Copyright © 2026 MusicSarb
