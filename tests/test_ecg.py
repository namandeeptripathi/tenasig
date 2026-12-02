import numpy as np
import pytest

from tenasig import clean_ecg, detect_r_peaks, match_beats, synthetic_ecg


@pytest.mark.parametrize("fs", [250.0, 360.0, 500.0, 1000.0])
@pytest.mark.parametrize("hr", [40.0, 60.0, 100.0, 150.0, 180.0])
def test_clean_synthetic_perfect_detection(fs, hr):
    ecg, ref = synthetic_ecg(duration=30, fs=fs, heart_rate=hr, seed=1)
    det = detect_r_peaks(ecg, fs)
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["fn"] == 0 and m["fp"] == 0
    # Located on the true R peak, not just near it
    assert np.max(np.abs(np.sort(det) - ref)) <= max(1, int(0.005 * fs))


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("mains", [50.0, 60.0])
def test_noisy_synthetic(seed, mains):
    fs = 360.0
    ecg, ref = synthetic_ecg(
        duration=60,
        fs=fs,
        heart_rate=75,
        rr_std=0.05,
        noise=0.05,
        baseline_wander=0.5,
        powerline=0.3,
        mains_freq=mains,
        seed=seed,
    )
    det = detect_r_peaks(ecg, fs, mains_freq=mains)
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["sensitivity"] >= 0.99
    assert m["ppv"] >= 0.99


def test_scale_invariant():
    fs = 360.0
    ecg, _ = synthetic_ecg(duration=20, fs=fs, seed=3)
    a = detect_r_peaks(ecg, fs)
    b = detect_r_peaks(ecg * 1000.0, fs)  # mV -> uV
    np.testing.assert_array_equal(a, b)


def test_deterministic():
    fs = 360.0
    ecg, _ = synthetic_ecg(duration=20, fs=fs, noise=0.05, seed=7)
    np.testing.assert_array_equal(detect_r_peaks(ecg, fs), detect_r_peaks(ecg, fs))


def test_flat_signal_returns_no_beats():
    fs = 360.0
    det = detect_r_peaks(np.zeros(int(10 * fs)), fs)
    assert det.size == 0


def test_clean_ecg_keeps_r_peaks_in_place():
    fs = 500.0
    ecg, ref = synthetic_ecg(duration=10, fs=fs, baseline_wander=1.0, powerline=0.5, seed=2)
    cleaned = clean_ecg(ecg, fs)
    for r in ref:
        lo, hi = r - 10, r + 11
        assert lo + int(np.argmax(cleaned[lo:hi])) == r


@pytest.mark.parametrize(
    "x, fs",
    [
        (np.zeros(int(1.0 * 360)), 360.0),  # under 2 s
        (np.zeros(1000), 50.0),  # fs too low
        (np.zeros(300), 99.0),  # just below 100 Hz limit
    ],
)
def test_detector_bad_inputs(x, fs):
    with pytest.raises(ValueError):
        detect_r_peaks(x, fs)


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
def test_detect_r_peaks_exactly_two_seconds(fs):
    ecg, ref = synthetic_ecg(duration=2.0, fs=fs, heart_rate=60.0, seed=1)
    assert ecg.size == int(2 * fs)
    det = detect_r_peaks(ecg, fs)
    assert det.size > 0
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["fn"] == 0 and m["fp"] == 0


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
def test_detect_r_peaks_one_sample_short_of_two_seconds_raises(fs):
    ecg, _ = synthetic_ecg(duration=2.0, fs=fs, heart_rate=60.0, seed=1)
    with pytest.raises(ValueError):
        detect_r_peaks(ecg[:-1], fs)


@pytest.mark.parametrize("duration", [2.0, 3.0])
@pytest.mark.parametrize("hr", [40.0, 180.0])
def test_detect_r_peaks_short_signals_at_extreme_heart_rates(duration, hr):
    fs = 250.0
    ecg, ref = synthetic_ecg(duration=duration, fs=fs, heart_rate=hr, seed=2)
    det = detect_r_peaks(ecg, fs)
    assert np.all((det > 0) & (det < ecg.size - 1))
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["fn"] == 0 and m["fp"] == 0
