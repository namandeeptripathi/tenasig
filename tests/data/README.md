# Test data

`ptbxl_NNNNN_lr.npz`: PTB-XL records, 100 Hz version, 12 leads, 10 s each.
Records 00001 to 00006, plus records found during the full PTB-XL run (listed below).

Arrays: `signal` (1000 × 12, mV, float32), `fs` (100), `leads` (lead names).
Converted from the WFDB `.dat` files (16-bit, 1000 units per mV); values otherwise unchanged.

Source: Wagner P, Strodthoff N, Bousseljot R, Samek W, Schaeffter T. PTB-XL, a large
publicly available electrocardiography dataset (version 1.0.3). PhysioNet (2022).
https://doi.org/10.13026/kfzx-aw45. Licensed under CC BY 4.0.

Why it's here: on this record, lead aVF has T waves about as tall as the R waves,
and leads III, aVR and V1 have negative QRS complexes. v0.1 counted the aVF
T waves as beats (21 instead of 11) and placed beats off the QRS on the
inverted leads. On record 00006, lead aVL has T waves as tall as its QRS and of
opposite sign; an earlier v0.2 draft counted two of them (one belonging to a beat
cut off at the start of the recording). `tests/test_regressions.py` keeps all
these fixed.

Records added after the full PTB-XL run (v0.2.1, all 21,799 records):

| Record | Why it's here |
|---|---|
| 00067 | QRS cut off by the end of the recording: six leads reported it on the last sample, six did not |
| 01530 | Filter edge transient at the start reported as a beat on sample 0 (4 leads) |
| 01394 | Baseline ramp at the end reported as a beat on the last sample (5 leads) |
| 00039 | aVF missed one normal-looking beat; recovered by the search-back (v0.3) |
| 00057 | Lead III: QRS amplitude swings beat to beat, only 6 of 11 beats found before the search-back (10 after) |
| 00163 | Sinus arrhythmia; lead III missed one small beat; recovered by the search-back |
| 12305 | Two PVCs: the whole-record re-check removed them as T waves in II, V6 and aVR, and with one polarity per lead they were marked on a small bump beside the PVC (fixed in v0.4) |
| 00290 | Lead V4: false beat at 9.97 s, a QRS-like transient made by the band-pass filter's padding at the end of the recording (issue #1, fixed after v0.4.0) |
| 00373 | Lead V1: the same, at 9.94 s (issue #1) |
