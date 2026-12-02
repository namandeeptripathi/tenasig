# tenasig

**Simple, tested biosignal processing for students and low-resource clinics.**

*Tena* (ጤና) means "health" in Amharic.

`tenasig` is a small Python library for ECG work: cleaning signals, finding heartbeats and computing heart rate variability (HRV). It depends only on NumPy and SciPy. The code is short enough to read in an afternoon, and every function cites the method it implements.

> **Status: alpha (v0.5).** Validated on all 44 non-paced MIT-BIH Arrhythmia records (lead MLII: sensitivity 99.67%, PPV 99.54%) and on all 21,799 PTB-XL records (every lead matches the 12-lead consensus beats in 63.63% of records; gross sensitivity 99.52%, PPV 99.07% across leads). Known weak spots: artefacts at the end of a recording, low-amplitude leads, frequent large PVCs, paced rhythms. See [VALIDATION.md](https://github.com/yeab7505/tenasig/blob/main/VALIDATION.md).
>
> **Not a medical device.** Do not use it for diagnosis or treatment decisions.

## Why another ECG library?

Larger toolkits such as NeuroKit2 and BioSPPy are excellent. `tenasig` aims at a different need:

- **Readable for learning.** Biomedical engineering students should be able to open `ecg.py` and follow Pan-Tompkins line by line, with the paper next to it.
- **Light enough for cheap hardware.** It needs only NumPy and SciPy and runs on old laptops and Raspberry Pi-class devices.
- **Sensible defaults for where it's used.** The power-line notch defaults to **50 Hz**, the mains frequency across Africa, Europe and most of Asia. Pass `mains_freq=60` in the Americas.
- **Honest numbers.** Detector performance is reported with the standard metrics (sensitivity, PPV), using the scorer included in the library.

## Install

```bash
pip install tenasig
```

For development (tests, linting, the validation scripts):

```bash
git clone https://github.com/yeab7505/tenasig.git
cd tenasig
pip install -e ".[dev,validation]"
```

## Quickstart

```python
from tenasig import synthetic_ecg, detect_r_peaks, rr_intervals, hrv_time

fs = 360  # Hz
ecg, _ = synthetic_ecg(duration=60, fs=fs, heart_rate=72, noise=0.05,
                       baseline_wander=0.5, powerline=0.3, seed=0)

peaks = detect_r_peaks(ecg, fs, mains_freq=50)
print(hrv_time(rr_intervals(peaks, fs)))
# {'mean_rr': ..., 'mean_hr': ..., 'sdnn': ..., 'rmssd': ..., 'pnn50': ...}
```

More in [`examples/`](https://github.com/yeab7505/tenasig/tree/main/examples).

## What's inside

| Module | Functions | Method |
|---|---|---|
| `filters` | `bandpass`, `highpass`, `lowpass`, `notch`, `remove_baseline` | Zero-phase Butterworth / IIR notch |
| `ecg` | `clean_ecg`, `detect_r_peaks` | Pan & Tompkins (1985), with T-wave rejection and automatic lead polarity |
| `hrv` | `rr_intervals`, `heart_rate`, `hrv_time`, `hrv_summary` | Task Force ESC/NASPE (1996) |
| `metrics` | `match_beats` | Beat matching (ANSI/AAMI EC57 style, 150 ms window) |
| `synth` | `synthetic_ecg` | Gaussian-wave beats with known R peaks, for tests |

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

CI runs the tests on Python 3.9–3.13.

## Contributing

Contributions are very welcome, especially from students. Check [ROADMAP.md](https://github.com/yeab7505/tenasig/blob/main/ROADMAP.md) for tasks marked **good first issue**, and read [CONTRIBUTING.md](https://github.com/yeab7505/tenasig/blob/main/CONTRIBUTING.md).

## References

- Pan J, Tompkins WJ. A real-time QRS detection algorithm. *IEEE Trans Biomed Eng.* 1985;32(3):230–236.
- Task Force of the ESC and NASPE. Heart rate variability: standards of measurement, physiological interpretation and clinical use. *Circulation.* 1996;93(5):1043–1065.
- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Eng Med Biol.* 2001;20(3):45–50.
- Wagner P, Strodthoff N, Bousseljot R, et al. PTB-XL, a large publicly available electrocardiography dataset. *Sci Data.* 2020;7:154.

## License

MIT
