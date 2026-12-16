# Legacy synthetic experiment

The supplied synthetic.npz contains 40 non-audio feature maps. Each one comes from one of 10 English words spoken by one of four synthetic Flite voices (awb, kal16, rms and slt). No recorded human study or actual wrapper response is represented. Optional make_features.py regenerates the file using an FFmpeg build with the flite filter. It overwrites the supplied map and results may differ by build. The original environment used FFmpeg 7.1.6 and NumPy 2.3.5.

Each map uses 16 time windows over the active word, 32 frequency bands ending at 4 kHz and unit input RMS. No duration or filename is supplied as a feature. The two channel responses are ideal magnitudes with shape H(f) = 1 / sqrt(1 + Q^2 * (f/f0 - f0/f)^2). They are conceptual transfer functions. They do not describe specific materials. A = 450 Hz, B = 1450 Hz, Mid = geometric mean, Wide = same centre with Q=1 instead of 3. Flat passes all bands equally. A+A and B+B use two channels each to match A+B. Peak fixes the maximum transfer gain at 1. RMS is an ideal sensitivity check with the clean two-channel magnitude tensor scaled to 0.4 RMS per clip before noise. This scaling would require oracle information.

Stable uses no centre drift and noise SD 0.15. Remounted draws independent uniform centre shifts within 25 percent at the same noise. Noisy uses the same drift with SD 0.50. Noise is independent Gaussian perturbation to the magnitude features, clipped at zero after addition. All variants share perturbation draws. This ignores phase, mechanics, optics, pixels, exposure, sampling and real sensor noise. The fixed random seed is 1626. There are 100 draws of the same 40 utterances, not 4,000 independent speech recordings. Mid, Wide and matched-RMS were exploratory checks added after the initial comparison.

Each of the four voices is held out in turn. A cosine nearest-centroid classifier uses log-compressed features from the other three voices. The task is forced choice among ten balanced words (10 percent chance). No silence or unknown class is modelled here. Column names after mean_percent give the held-out voice results. The four synthetic voices cannot represent population variability. Do not interpret a few points of simulated difference as a statistically established engineering improvement.

## Reading

- https://data.csail.mit.edu/vidmag/VisualMic/  — reference recordings and video
- https://doi.org/10.3390/s26051407 — Wang et al. on Mandarin subtitles from bag vibrations
- https://doi.org/10.1002/aisy.202500526 — mechanical features for spoken digits
- https://arxiv.org/abs/1804.03209 — keyword spotting versus transcription
- https://ffmpeg.org/ffmpeg-filters.html#flite — synthetic speech source

All study targets, script thresholds and sensor comparisons in this kit are proposed experiments. They are independent of the published authors.

Run `python experiment.py` in this directory to regenerate results.csv. See page 6 of the research report.
