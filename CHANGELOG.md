# Changelog

## Unreleased

- **False beats from search-back on low-amplitude leads.** On leads with small QRS
  complexes, search-back could mistake noise and P or T waves for heartbeats,
  triggering extra detections. Search-back gating and beat candidate selection
  were improved to filter out noise, edge artifacts, and non-QRS waves while
  retaining genuine beats. PTB-XL (21,799 records, vote metric): records where
  every lead matches 63.63% → 64.39%, FP 30,189 → 26,110, FN 15,403 → 14,904,
  gross Se 99.52% → 99.54%, PPV 99.07% → 99.19%, low-amplitude leads
  4,787 → 4,492, lockout leads 635 → 618. MIT-BIH (44 records): FP 465 → 454,
  FN unchanged at 336, record 228 sensitivity 99.85%. PTB-XL 00876 aVF now passes
  at 50 ms without false beats (issue #20), while a few individual leads still
  regress or lock out (e.g. 08968 III, 03101 II) (issue #24, #28 by
  @namandeeptripathi).

## 0.5.0

Thanks to the two first-time contributors in this release:
[@Phantom6Paradise7](https://github.com/Phantom6Paradise7) (#14) and
[@SamirLakhe](https://github.com/SamirLakhe) (#19).

- **New: `hrv_summary(peaks, fs)`** returns the time-domain HRV metrics as a one-row
  `pandas.DataFrame` with the units in the column names (`mean_rr_ms`, `mean_hr_bpm`,
  `sdnn_ms`, `rmssd_ms`, `pnn50_pct`). pandas stays optional: without it the function
  raises an `ImportError` with the install command (issue #8, #19 by @SamirLakhe).
- **False beats at the end of the recording** (issue #1, the most common PTB-XL
  failure type in v0.4.0). Forward-backward filtering pads each end of the signal
  with an odd reflection, which turned a ramp or step in the last samples into a
  QRS-like transient in the 5-15 Hz band (PTB-XL 00290 V4, 00373 V1). The detector
  now extends the end of the signal by 1 s of its last value before that band-pass.
  PTB-XL records where every lead matches: 61.26% → 63.36%; FP 29,772 → 28,353,
  FN 19,123 → 19,189. MIT-BIH: 2 more false beats, both in the last 0.2 s of a
  record. A large step in the raw data itself is still taken for a beat.
- **Lockout: one very large beat hides the beats after it** (issue #2, part of; MIT-BIH
  228 found only 56% of its beats). A large beat lifted the signal-peak estimate of the
  adaptive threshold, and it only learns from detected beats, so it never came down.
  The threshold loop now has the Pan & Tompkins (1985) search-back: if no beat is found
  for 1.66 RR averages, the largest candidate in that interval above half the threshold
  is a beat. The RR average is clamped to 0.6-1.5 s, so extra detections (P waves,
  noise) cannot shorten it. MIT-BIH: gross Se 98.59% → 99.67%, PPV 99.60% → 99.54%
  (FN 1,423 → 336, FP 400 → 465; 228: 56.06% → 99.85%; the extra false beats are in
  the ventricular flutter episodes of 207). PTB-XL: records where every lead matches
  63.36% → 63.63%, FN 19,189 → 15,403, FP 28,353 → 30,189, lockout leads 912 → 635.
  More noise and P waves are taken for beats on low-amplitude leads.
- New regression fixtures: PTB-XL 00290, 00373, 01077; MIT-BIH 228 (first 180 s,
  lead MLII).
- Tests for the input limits of `detect_r_peaks`: 99 Hz, exactly 2 s against one
  sample short at 100/250/360 Hz, and 2-3 s signals at 40 and 180 bpm (issue #6,
  #14 by @Phantom6Paradise7).

## 0.4.0

Found on PTB-XL 12305 (sinus rhythm with two PVCs). See VALIDATION.md.

- **PVCs removed as T waves.** The whole-record re-check dropped any detection
  under half the median QRS slope and over 1.8 times its width. A PVC is wide and
  gentle too, so it was removed (12305: II, V6, aVR; MIT-BIH 221 and 106 lost
  hundreds of beats this way). The re-check now applies only to a detection that
  could be a T wave or artefact: within 360 ms of the previous detection or the
  start (Pan & Tompkins 1985), or one whose removal leaves no RR gap longer than
  1.66 median RR. A PVC is usually followed by a compensatory pause, so it stays.
- **PVCs marked beside the complex.** With `polarity="auto"` a beat whose
  opposite deflection is more than twice as large is now marked there, instead
  of on the lead's usual side. Beats cut off at a record end are not switched.
  `polarity="positive"`/`"negative"` still force one side.
- `validate_ptbxl.py`: new **vote-consensus metric** (a beat is real if 7 of 12
  leads detect it within 150 ms; per-lead Se/PPV; timing spread reported
  separately; failure type per lead; landmark-only records by SCP code). The old
  count metric is kept for comparison. It scored paced record 05547 at 0/12 leads
  although every lead finds every beat.
- `validate_mitbih.py` reports beat placement by beat type (N, V, other).
- New regression fixture: PTB-XL 12305.

Known limitations: in 12305 leads I and V1 still miss the 9.75 s PVC (below the
integrator threshold); an interpolated PVC (no pause) can still be removed; on
some paced beats the per-beat switch moves a lead between the pacemaker spike and
the QRS.

Results: MIT-BIH (44 records, MLII) gross Se 98.03% → 98.59%, PPV 99.57% →
99.60%; PVC beats marked more than 50 ms off 10.08% → 2.43%. PTB-XL (vote
metric) records where every lead matches 60.73% → 61.26%, gross Se 99.36% →
99.41%, PPV 99.09% → 99.08%.

## 0.3.0

Found by the first run over all 21,799 PTB-XL records and all 44 MIT-BIH records
(see VALIDATION.md for the full before/after numbers).

- **Beats reported on the first or last sample.** Filter edge transients and
  baseline ramps at the ends of a recording were reported as beats, and a QRS cut
  off by the end of a recording was reported by some leads but not others
  (PTB-XL 00067, 01530, 01394). A beat whose peak would be the first or last
  sample is no longer reported.
- **Search-back for missed beats** (Pan & Tompkins 1985). Small beats in an
  otherwise regular rhythm were missed (PTB-XL 00057 lead III: 6 of 11 beats).
  Any RR gap longer than 1.66 median RR intervals is searched again, and the
  steepest QRS-like candidate in it is accepted. Candidates are judged on QRS
  slope and width in the cleaned signal rather than on half the integrator
  threshold, because at 100 Hz a narrow QRS can sit at noise level in the
  5–15 Hz integrator. This can fill a real pause with a P wave or noise.
- scipy's `PeakPropertyWarning` no longer leaks out of `detect_r_peaks`.
- `examples/validate_mitbih.py` selects lead MLII by name (record 114 has its
  channels swapped and was scored on V5) and prints TP/FP/FN per record.
- New regression fixtures: PTB-XL 00039, 00057, 00067, 00163, 01394, 01530.

Results: MIT-BIH (44 records, MLII) gross Se 96.95% → 98.03%, PPV 99.68% →
99.57%. PTB-XL records where all 12 leads agree 51.77% → 55.91%.

## 0.2.1

- **T wave at the start of a recording counted as a beat.** Found on PTB-XL 00006, lead
  aVL, where the T waves are as tall as the QRS and of opposite sign. The first
  detection was the T wave of a beat cut off at the start, so the running T-wave check
  had a bad reference. A second pass now re-checks every detection against the
  record's median QRS slope and width (needs at least 4 detections).
- Regression fixtures: PTB-XL records 00002 to 00006. All 72 leads of the 6 records
  now agree on their beats.

## 0.2.0

Fixed two bugs found on PTB-XL record 00001:

- **T waves counted as beats.** On leads where the T wave is as tall as the R wave
  (aVF on this record), the detector counted 21 beats instead of 11. Candidates within
  360 ms of the previous beat are now rejected as T waves using the Pan-Tompkins slope
  test plus a width test. The width test is needed at low sampling rates (100 Hz),
  where the slope test alone misses tall T waves.
- **Wrong beat position on inverted leads.** On leads with a negative QRS (III, aVR, V1)
  the beat was placed on a small positive bump, up to ~50 ms away. New
  `polarity="auto"` (default) places beats on the dominant QRS deflection;
  `"positive"` and `"negative"` force it.

Also added `t_amplitude` to `synthetic_ecg` and regression tests in
`tests/test_regressions.py`.

## 0.1.0

First release: filters, Pan-Tompkins R-peak detection, time-domain HRV, beat matching,
synthetic ECG.
