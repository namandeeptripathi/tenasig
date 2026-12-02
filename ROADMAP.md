# Roadmap

Each item below can become a GitHub issue. Items marked **good first issue** need no deep signal-processing background.

## Validated ECG (v0.2–v0.4)

- [x] Validate on MIT-BIH record 100 (see `VALIDATION.md`)
- [x] Run `examples/validate_mitbih.py` on all 44 non-paced records and add the per-record table to `VALIDATION.md` (v0.3)
- [x] Pan-Tompkins **search-back** for missed beats (v0.3)
- [x] T-wave rejection: Pan-Tompkins slope test plus a width test for low sampling rates (v0.2)
- [x] Handle **inverted leads**: `polarity="auto"` (v0.2)
- [x] Run the detector over all 21,799 PTB-XL records and report cross-lead agreement (v0.3)
- [ ] **Giant-beat lockout:** one very large PVC lifts the threshold and the beats after it are missed. Pan & Tompkins search-back in the threshold loop fixed MIT-BIH 228 (Se 56% → 99.9%) and cut PTB-XL lockout leads 912 → 635; still open when the normal beats are far below half the threshold (PTB-XL 00858 V3: 5 of 24 beats, 01426 V4: 3 of 14)
- [ ] **Low-amplitude leads:** T waves and noise counted on leads with a 0.1–0.2 mV QRS (often III, aVL)
- [x] Vote-consensus metric for PTB-XL (v0.4)
- [x] PVCs removed as T waves, and marked beside the complex (PTB-XL 12305, v0.4)
- [ ] **End-of-record artefacts:** the most common PTB-XL failure type (8,504 leads): a ramp or step in the last ~100 ms taken for a beat. Find out whether it is in the data or from the filters
- [ ] **Landmark differences:** on paced and wide beats, leads mark different points of the same beat (e.g. PTB-XL 05547, paced: spike vs QRS, 140 ms). Decide which point to report, or report the QRS onset
- [ ] PVC below the integrator threshold (PTB-XL 12305, leads I and V1 at 9.75 s)
- [ ] False beats in ventricular flutter (MIT-BIH 207) and real pauses filled by the search-back
- [ ] **good first issue:** add a `plot_ecg(ecg, fs, peaks)` helper (matplotlib as an optional dependency)
- [ ] **good first issue:** add tests for very short signals near the 2 s limit
- [ ] **good first issue:** add docstring examples that run under `pytest --doctest-modules`

## More HRV

- [ ] Ectopic / artefact RR correction (e.g. Malik rule, ±20% of the previous RR)
- [ ] Frequency-domain HRV: LF, HF, LF/HF (Lomb-Scargle so no resampling is needed)
- [ ] Poincaré metrics: SD1, SD2
- [ ] **good first issue:** a `hrv_summary()` that returns a pandas DataFrame when pandas is installed

## More signals

- [ ] PPG: peak detection and pulse rate
- [ ] SpO2 from red/IR PPG (ratio-of-ratios, with a clear calibration warning)
- [ ] EMG: envelope (RMS, rectify + low-pass), onset detection
- [ ] Respiration rate from ECG (amplitude / RR modulation)

## Low-cost hardware

- [ ] **good first issue:** example that reads an AD8232 ECG module from an Arduino over serial
- [ ] Real-time (streaming) version of the detector
- [ ] Benchmarks on Raspberry Pi

## Docs and community

- [ ] Documentation site (MkDocs) with a step-by-step Pan-Tompkins tutorial notebook
- [ ] **good first issue:** an Amharic translation of the README
- [ ] **good first issue:** add a CITATION.cff file
- [ ] Publish to PyPI
