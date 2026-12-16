# WrapperLab

**Can a detector tell whether a signal follows a piece of packaging when two films trade places?**

This experimental bench reads two **silent videos** of the same scheduled playback. It checks whether the optical response follows the film, measures common movement on a rigid panel, and displays one of ten commands or **UNSURE**. The lab protocol requires a visible three-panel fixture, a calibration signal and two synchronized playbacks.

[Research report](docs/WrapperLab-Research.pdf) · [Offline viewer](docs/WrapperLab.html) · [All trials](examples/trials.csv) · [Bench protocol](docs/PROTOCOL.md) · [Phone calibration](calibration/README.md)

**Status — software prototype, synthetic evidence only.** No physical wrapper has been measured here. The code cannot transcribe ordinary conversations. It makes too many false decisions to use in a live application. For a no-install tour, download the repository ZIP, extract it and open `docs/WrapperLab.html` locally in a browser. The viewer explores a saved run. The Python package runs inference.

## Try it

Use Python 3.10 or later with NumPy. Run these commands from the repository root. On Windows, substitute `py` for `python` if needed.

```sh
python -m pip install -r requirements.txt
python -m wrapperlab demo
python -m wrapperlab demo --mode locked
python -m wrapperlab demo --word bird --voice awb
python -m wrapperlab benchmark results
```

The first example yields YES. The second should withhold a result because the panels stayed put. The third deliberately shows a **false word**. A fresh benchmark writes `results/trials.csv` and `results/summary.json`, replacing previous outputs there. No external API, trained weights or GPU are required.

To exercise actual video decoding, install FFmpeg with FFV1 support and run the following. Choose a fresh directory for each render.

```sh
python -m wrapperlab render local/fixture
python -m wrapperlab predict local/fixture/ab.mkv local/fixture/ba.mkv --synthetic-holdout rms
```

The saved fixtures are synthetic 5,000-frame videos. FFmpeg reads only video stream 0. Capture time and playback speed are different. See the [protocol](docs/PROTOCOL.md) before attempting a lab recording.

## What the benchmark found

| Synthetic test | Trials | Correct commands | False words | Unsure |
|---|---:|---:|---:|---:|
| Held-out voice | 40 | 12 | 11 | 17 |
| Same recording, fresh rendering | 40 | 39 | 0 | 1 |
| Larger mounting changes | 40 | 10 | 9 | 21 |
| Weak motion | 40 | 0 | 0 | 40 |
| Five invalid conditions | 200 | — | 0 | 200 |
| Outside the vocabulary | 16 | — | 4 | 12 |

The invalid conditions are identical panel order, different playbacks, shared camera motion, a silent command interval and fully rigid panels. These are designed counterexamples. Their success cannot establish a real-world false-alarm rate. **12/40** counts withheld commands as misses. Of the 23 displayed commands only 12 were correct. The repeatability test reuses the exact enrolment waveform. It says little about new voices.

The unweighted classifier got 21/40 forced choices right on held-out voices. Pilot weighting got 20/40. We have no evidence of a classification gain from weighting. The strongest lead is the controlled swap as a test for invalid measurements. Its novelty is unverified.

## Project map

- [wrapperlab](wrapperlab) contains the video reader, physical checks, classifier, synthetic renderer and evaluation.
- [examples](examples) contains 56 Flite utterances, all trial metrics and summaries of exploratory variants. See [experiment notes](docs/PROTOCOL.md#experiment-history).
- [tools/separation.py](tools/separation.py) sweeps eleven simulated resonance settings at two drift levels and writes [separation.csv](examples/separation.csv). It tests pilot separability without the classifier or image noise.
- [calibration](calibration) is an independent 240 fps phone experiment with two tones and a blank. It cannot identify words.
- [legacy](legacy) reproduces the separate idealized spectral experiment on page 6.
- [tools/fixtures.py](tools/fixtures.py) rebuilds the synthetic corpus using the optional FFmpeg Flite filter. Builds can differ. [tools/dashboard.py](tools/dashboard.py) regenerates the offline viewer from the checked-in CSV.
- [tests](tests) includes regression and invalid-input checks. Run the commands below. Node is optional for viewer checks.

```sh
python -m unittest discover -s tests -v
python tools/dashboard.py
node tests/viewer.cjs
cd calibration
python smoke_test.py
```

Use controlled playback on your own bench with explicitly permitted material. Keep people and surrounding private spaces out of frame. Save your models, manifests, captures and recordings under `local/`. Keep raw imagery and identifying data out of version control.
