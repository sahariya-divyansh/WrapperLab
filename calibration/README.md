# Physical calibration with synthetic tones

1. Use your own tabletop, a separate speaker that can reproduce both low tones at a comfortable level, and a fixed camera. A small phone speaker may fail to reproduce these sounds. Check the source separately. Keep speaker and target off the same vibrating support. Use stable daylight. Aim only at the target. Do not film other people or private spaces.
2. Hold an empty, clean piece of film across a small opening at the left. On the right, fully bond a matching piece to a rigid card as a control. Keep textured areas at the same height. Centre them at 25% and 75% of the 16:9 landscape frame, halfway down. Each must cover the central 12.5% of frame width and 22.2% of frame height around its centre. No hands or visible speaker in frame. The control may still vibrate, so do a second run with both panels rigid.
3. Use true 240 captured frames per second. A phone can save 240 fps capture as 30 fps playback. What matters is that 2 real seconds gives about 480 distinct consecutive frames. Do not use interpolated, repeated, variable-speed, edited or social-media video. Avoid changes in focus, stabilization and exposure during a run. The script cannot confirm capture timing.
4. Run `python tones.py deck1` here to create 18 WAVs, 6 per class. Play each from a separate device and film one clip per trial, with the two-second sound or blank centred inside the clip. Keep 1.5 to 4 real seconds (360 to 960 frames) per clip. Preserve the same settings. Use labels trial_01.mp4 to trial_18.mp4 in a new folder named videos. MOV, MKV and AVI are also supported. Avoid storing audio where possible. FFmpeg selects only the first video stream. It never analyses an audio track.
5. Keep answer_key.csv away from whoever sets the decision thresholds. Run the checker and only then score. The person playing tones may hear them, so this is blinding of the scoring process, not a double-blind study.

    python check_tones.py videos
    python score.py deck1 videos/optical.csv

The optical.csv file appears in the video folder. Set aside the first run as practice. Use `python tones.py deck2` to create an independent shuffled order. Repeat with fresh folders and do a negative control with both samples rigid. For manual scoring, fill predictions.csv with 67, 89, blank or unsure, then run `python score.py deck1`.

### Reading the test

The script looks only at the middle 240 frames. It averages frequency power over each region on a 128 by 72 grayscale grid. For each prescribed tone it compares the three central bins against the median power in nearby bins. The reported dB values are relative spectral contrasts, not acoustic sound levels. The thresholds are illustrative. A reference peak at 8 dB or more causes abstention. A film peak below 6 dB in both bands gives blank. A positive label requires an 8 dB excess over the nonnegative reference contrast and a 4 dB lead over the other tone. Other cases are unsure.

A proposed screening rule for each fresh deck requires at least 5 of 6 correct per tone and 5 of 6 correct blanks, with no more than one false tone on blanks. Repeat after remounting. Reject a setup if the both-rigid version can still identify the tone labels. A null result can reflect the simple brightness measurement, missing bass, compression, lighting, a rigid sample or inadequate motion. A positive result can reflect a camera artifact or mechanical coupling. Neither outcome proves speech recognition. This is a deliberately limited check of two tones, not a motion-estimation implementation.


Run `python smoke_test.py` from this folder for five artificial checks, each with a conflicting audio track. These use generated brightness changes. Keep personal captures private.
