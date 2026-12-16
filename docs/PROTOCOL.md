# Paired-film protocol 0.2

## Fixture and timing

This is a laboratory hypothesis. A flexible panel moving mainly toward the camera may produce almost no lateral edge displacement. Check the direction and the available contrast first. If the measurement fails on a known stimulus, stop at calibration.

Use removable frames holding clean samples A and B over equal apertures. Keep their tension unchanged when exchanging them. Use a matching rigid sample in the middle. Give all three the same dark-left/light-right vertical edge. Added ink, labels or tape can change the response. Document them. Use stable illumination, fixed optics and an isolated speaker outside the image. Use only synthetic or expressly permitted playback in a controlled space. No hidden capture.

| Take | Left third | Middle third | Right third |
|---|---|---|---|
| ab | A | Rigid reference | B |
| ba | B | Same reference | A |

Frame a 3:1 region. The reader resizes it to a 96 by 32 grid. Centre each edge at x = 16, 48 or 80 and y = 16 respectively. Each measurement uses rows 12 to 19 and the eight columns around each centre. The average endpoint contrast must be at least 45 gray levels. Preserve edge orientation when exchanging mounts. The model assumes small shifts and near-constant lighting.

- Use a true 4,000 samples per second, one sample per frame. A 240 fps phone cannot meet this protocol.
- Each take contains exactly 5,000 frames, including the first 1,000 frames of the simultaneous 320, 920 and 1,600 Hz probe. The next 4,000 frames contain the command. The first frame must start at the received pilot onset.
- Synchronize the trigger to the same playback twice. Keep geometry and latency fixed. This version does no time alignment. One frame of error at 1,600 Hz is 144 degrees. Use an independently measured timing reference. If the fixture cannot repeat the timing, do not interpret the prediction.
- Frame count alone cannot prove correct sampling. Verify the actual camera clock, dropped or duplicate frames, LED flicker, exposure, compression, trigger offset and speaker response separately. Prefer a lossless format. The generated fixtures play slowly at 25 fps for compatibility.
- A thin-film resonance in this simulator is a modelling choice. Its absolute optical scale has no measured physical calibration. Validate on a separate pilot session before freezing thresholds.

## Enrol and test a private bench model

```sh
python -m wrapperlab stimuli local/enrol-playback --voice rms
python -m wrapperlab stimuli local/test-playback --voice slt
```

Each folder contains ten commands, four unfamiliar words and one pilot followed by silence. These 16 kHz mono WAVs are interpolated from 4 kHz fixtures. The generated WAVs and physical speaker may change spectral amplitudes. Keep acoustic playback comfortable and record the conditions. Play identical WAVs for the two takes of a trial. Capture only the target.

Create `local/train.csv` relative to the clips. Use all ten labels at least once, with distinct files for every row. Additional examples are allowed. A failed pair rejects enrolment. Keep every final test clip and all views of its originating utterance out of enrolment.

```csv
word,ab,ba
yes,a01.mkv,b01.mkv
no,a02.mkv,b02.mkv
up,a03.mkv,b03.mkv
down,a04.mkv,b04.mkv
left,a05.mkv,b05.mkv
right,a06.mkv,b06.mkv
on,a07.mkv,b07.mkv
off,a08.mkv,b08.mkv
stop,a09.mkv,b09.mkv
go,a10.mkv,b10.mkv
```

```sh
python -m wrapperlab enroll local/train.csv local/bench.npz
python -m wrapperlab predict local/new-ab.mkv local/new-ba.mkv --model local/bench.npz
```

Choose a fresh output filename. The model contains normalized centroids. Do not publish models derived from private recordings. `--synthetic-holdout` trains a simulator-only model to test generated fixtures. Never use that option to claim physical validation.

## What each check means

| Metric | Prototype rule | Meaning |
|---|---:|---|
| pilot | ≥ 0.020 | Weakest panel's largest probe displacement, minimum over both takes |
| level | ≥ 0.018 | Lower of the two command RMS values after reference subtraction |
| common | ≤ 0.60 | Highest ratio of reference standard deviation to differential motion RMS |
| film | ≥ 0.93 | Average cosine match for corresponding material probe vectors |
| delta | ≥ 0.08 | Film match minus same-slot match |
| repeat | ≥ 0.50 | Mean zero-lag cosine of corresponding differential traces |
| agreement | both | Each individual take must rank the combined winner first |
| score | ≥ 0.44 | Cosine similarity to the best training centroid |
| margin | ≥ 0.035 | Gap from first to second score |

Displacements are approximate resized pixels. Scores are dimensionless. The CSV records the first failure, including for rows with high forced scores. A physical check cannot establish which word was played. The viewer lets you raise the final margin on recorded decisions. This is a sensitivity analysis on already viewed examples.

## Experiment history

All runs are exploratory. Four synthetic voices do not support population-level inferences. The first eight-condition sweep used positive log features without mean subtraction (`first_pass.json`). Only two of 40 held-out commands were displayed, both correct. Centring the feature vector increased that to 23, of which 12 were correct (`centred.json`). A separate median power floor, adjacent-band smoothing and per-time centring variant produced seven correct among 15 displayed commands (`contrast.json`). We retained the global centring rule and added a repeated-playback check and two challenge conditions in `summary.json`. These development choices used the same small corpus. The earlier JSON files are run records, not independent validation.

Seeds are 1000 + 100 × voice index + word index. Familiar replays add 5,000. Mismatches combine take one with take two of the next command, cyclically, using a seed offset of 10,000. The other conditions reuse the base seed. The alternatives share the same source recordings. This enables paired comparisons but invalidates treating rows as independent samples.

For a real trial, split by speaker, source clip, film sample and day. Randomize the command order and anonymize the filenames. Record camera timing, exposure, film tension, geometry, mounting order, source level, and every rejected attempt. Include off-vocabulary playback, silence, both rigid, wrong playback, no swap, shuffled labels and a light-only control. Count every withheld known command as a miss. Reserve a fresh, untouched session for final evaluation.
