"""Regression tests for bugs found on real data."""

from pathlib import Path

import numpy as np
import pytest

from tenasig import detect_r_peaks, match_beats, synthetic_ecg

DATA_DIR = Path(__file__).parent / "data"
PTBXL_IDS = ["00001", "00002", "00003", "00004", "00005", "00006", "00039", "00163",
             "00290", "00373", "01077"]


def load_ptbxl(rid):
    d = np.load(DATA_DIR / f"ptbxl_{rid}_lr.npz")
    return d["signal"].astype(float), float(d["fs"]), [str(x) for x in d["leads"]]


@pytest.fixture(scope="module")
def ptbxl():
    return load_ptbxl("00001")


# Expected beat counts, checked by eye against the plots.
# 00039 (aVF) and 00163 (III) each lost one small beat before the search-back (v0.3).
PTBXL_BEATS = {
    "00001": 11, "00002": 8, "00003": 11, "00004": 13, "00005": 11, "00006": 13,
    "00039": 14, "00163": 10,
    # 00290 (V4) and 00373 (V1): false beat in the last 50 ms (issue #1, v0.4.1)
    "00290": 12, "00373": 11,
    # 01077 (III): only 2 of 8 beats before the search-back in the threshold loop (issue #2)
    "01077": 8,
}


@pytest.mark.parametrize("rid", PTBXL_IDS)
def test_ptbxl_every_lead_agrees(rid):
    sig, fs, leads = load_ptbxl(rid)
    peaks = {lead: detect_r_peaks(sig[:, i], fs, mains_freq=50) for i, lead in enumerate(leads)}
    counts = {lead: p.size for lead, p in peaks.items()}
    assert set(counts.values()) == {PTBXL_BEATS[rid]}, counts
    ref = peaks["II"]
    for lead, p in peaks.items():
        assert np.max(np.abs(p - ref)) <= 0.04 * fs, lead


def test_ptbxl_00006_avl_t_wave_at_record_start_not_counted():
    sig, fs, leads = load_ptbxl("00006")
    p = detect_r_peaks(sig[:, leads.index("AVL")], fs, mains_freq=50)
    assert p.size == 13
    assert p[0] > 0.5 * fs  # first real QRS is at 0.65 s; T wave at ~0.2 s


def test_ptbxl_all_leads_find_same_11_beats(ptbxl):
    sig, fs, leads = ptbxl
    peaks = {lead: detect_r_peaks(sig[:, i], fs, mains_freq=50) for i, lead in enumerate(leads)}
    counts = {lead: p.size for lead, p in peaks.items()}
    assert set(counts.values()) == {11}, counts
    # Every lead marks the same beats, within 30 ms of lead II
    ref = peaks["II"]
    for lead, p in peaks.items():
        assert np.max(np.abs(p - ref)) <= 0.03 * fs, lead


def test_ptbxl_avf_tall_t_waves_not_counted(ptbxl):
    sig, fs, leads = ptbxl
    p = detect_r_peaks(sig[:, leads.index("AVF")], fs, mains_freq=50)
    assert p.size == 11
    assert np.min(np.diff(p)) > 0.8 * fs  # no beat-to-T-wave intervals (~0.3 s)


@pytest.mark.parametrize("lead", ["III", "AVR", "V1"])
def test_ptbxl_inverted_leads_mark_the_negative_qrs(ptbxl, lead):
    sig, fs, leads = ptbxl
    x = sig[:, leads.index(lead)]
    p = detect_r_peaks(x, fs, mains_freq=50)
    # the marked sample is the deepest point of its QRS, well below baseline
    assert np.all(x[p] - np.median(x) < -0.1)


# Found on the full PTB-XL run (v0.2.1): beats reported on the first or last sample.
# 00067: a QRS cut off by the end of the recording, reported at sample 999 by six
#        leads and not at all by the other six.
# 01530: filter edge transient at the start, reported as a beat at sample 0 (4 leads).
# 01394: baseline ramp at the end, reported as a beat at sample 999 (5 leads).
PTBXL_EDGE = {"00067": 10, "01530": 11, "01394": 14}


@pytest.mark.parametrize("rid", PTBXL_EDGE)
def test_ptbxl_no_beat_on_first_or_last_sample(rid):
    sig, fs, leads = load_ptbxl(rid)
    peaks = {lead: detect_r_peaks(sig[:, i], fs, mains_freq=50) for i, lead in enumerate(leads)}
    counts = {lead: p.size for lead, p in peaks.items()}
    assert set(counts.values()) == {PTBXL_EDGE[rid]}, counts
    ref = peaks["II"]
    for lead, p in peaks.items():
        assert p[0] > 0 and p[-1] < sig.shape[0] - 1, lead
        assert np.max(np.abs(p - ref)) <= 0.06 * fs, lead


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
def test_never_reports_first_or_last_sample(fs):
    ecg, ref = synthetic_ecg(duration=10, fs=fs, heart_rate=60, seed=7)
    # cut the recording around the last R peak and around the first one
    for k in range(-3, 4):
        det = detect_r_peaks(ecg[: ref[-1] + k], fs)
        assert det[-1] < ref[-1] + k - 1, k
        det = detect_r_peaks(ecg[ref[0] + k :], fs)
        assert det[0] > 0, k


def test_ptbxl_00057_iii_small_beats_found_by_search_back():
    # Lead III: QRS amplitude swings beat to beat; before the search-back the
    # detector found 6 of the 11 beats. It now finds 10 (the 11th, at 9.4 s, is
    # still missed: the gap to the end of the recording is too short to search).
    sig, fs, leads = load_ptbxl("00057")
    ref = detect_r_peaks(sig[:, leads.index("II")], fs, mains_freq=50)
    p = detect_r_peaks(sig[:, leads.index("III")], fs, mains_freq=50)
    m = match_beats(p, ref, fs, tolerance=0.05)
    assert ref.size == 11 and m["fp"] == 0 and m["tp"] >= 10, m


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
@pytest.mark.parametrize("scale", [0.35, 0.4])
def test_search_back_finds_occasional_small_beats(fs, scale):
    ecg, ref = synthetic_ecg(duration=30, fs=fs, heart_rate=70, noise=0.01, seed=11)
    half = int(0.3 * fs)
    for r in ref[2::4]:  # every 4th beat at 35-40 % amplitude
        ecg[max(r - half, 0) : r + half] *= scale
    det = detect_r_peaks(ecg, fs)
    # the last second is left out: a gap at the very end is too short to search
    keep = ref < ecg.size - fs
    m = match_beats(det[det < ecg.size - fs], ref[keep], fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
@pytest.mark.parametrize("hr", [50.0, 75.0, 110.0])
@pytest.mark.parametrize("t_amp", [1.0, 1.5])
def test_synthetic_tall_t_waves_rejected(fs, hr, t_amp):
    ecg, ref = synthetic_ecg(duration=30, fs=fs, heart_rate=hr, t_amplitude=t_amp,
                             noise=0.02, seed=4)
    m = match_beats(detect_r_peaks(ecg, fs), ref, fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m


@pytest.mark.parametrize("fs", [250.0, 500.0])
def test_inverted_synthetic_marks_true_r(fs):
    ecg, ref = synthetic_ecg(duration=20, fs=fs, heart_rate=70, seed=5)
    det = detect_r_peaks(-ecg, fs)
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0
    assert np.max(np.abs(det - ref)) <= max(1, int(0.005 * fs))


def test_polarity_override():
    fs = 360.0
    ecg, ref = synthetic_ecg(duration=20, fs=fs, seed=6)
    pos = detect_r_peaks(ecg, fs, polarity="positive")
    np.testing.assert_array_equal(pos, detect_r_peaks(ecg, fs))
    neg = detect_r_peaks(ecg, fs, polarity="negative")
    # forced negative lands on the S wave, just after R
    assert np.all((neg - ref > 0) & (neg - ref <= 0.05 * fs))


def test_bad_polarity_raises():
    with pytest.raises(ValueError):
        detect_r_peaks(np.zeros(1000), 360.0, polarity="up")


def test_no_peak_width_warnings_on_ptbxl_fixtures():
    # scipy's PeakPropertyWarning leaked out of the QRS width measurement when a
    # candidate's maximum is on a slope rather than a peak. The search-back measures
    # many more candidates, and 00057 lead III started to show it.
    import warnings

    for path in sorted(DATA_DIR.glob("ptbxl_*_lr.npz")):
        sig, fs, leads = load_ptbxl(path.name[6:11])
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            for i in range(len(leads)):
                detect_r_peaks(sig[:, i], fs, mains_freq=50)


# PTB-XL 12305: sinus rhythm with two PVCs, at about 4.6 s and 9.75 s.
def test_ptbxl_12305_pvcs_not_removed_as_t_waves():
    # v0.3.0 removed the PVCs in II, V6 (4.6 s) and aVR (9.75 s): the whole-record
    # re-check took the wide, gentle PVC for a T wave. Leads I and V1 still miss
    # the 9.75 s PVC: it never rises above the integrator threshold there.
    sig, fs, leads = load_ptbxl("12305")
    for i, lead in enumerate(leads):
        p = detect_r_peaks(sig[:, i], fs, mains_freq=50)
        assert p.size == (13 if lead in ("I", "V1") else 14), lead
        assert np.min(np.abs(p - 4.6 * fs)) <= 0.15 * fs, lead
        if lead not in ("I", "V1"):
            assert np.min(np.abs(p - 9.75 * fs)) <= 0.15 * fs, lead


def test_ptbxl_12305_pvcs_marked_on_their_own_deflection():
    # v0.3.0 chose one polarity per lead, so in upright leads the inverted PVC was
    # marked on a small bump beside it: the 4.6 s PVC spread over 140 ms across
    # leads. Each beat may now use its opposite deflection if it is twice as large.
    sig, fs, leads = load_ptbxl("12305")
    for t in (4.6, 9.75):
        marks = []
        for i in range(len(leads)):
            p = detect_r_peaks(sig[:, i], fs, mains_freq=50)
            near = p[np.abs(p - t * fs) <= 0.15 * fs]
            marks += near.tolist()
        assert len(marks) >= 10 and max(marks) - min(marks) <= 0.05 * fs, (t, marks)


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
def test_inverted_pvc_in_upright_lead_marked_on_its_peak(fs):
    ecg, ref = synthetic_ecg(duration=20, fs=fs, heart_rate=70, noise=0.01, seed=13)
    t = np.arange(ecg.size) / fs
    for k in (6, 14):  # two beats replaced by wide, inverted, 2x-amplitude PVCs
        c = ref[k] / fs
        ecg[np.abs(t - c) < 0.3] = 0.0
        ecg += -2.0 * np.exp(-((t - c) ** 2) / (2 * 0.03**2))
    det = detect_r_peaks(ecg, fs)
    m = match_beats(det, ref, fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m
    for k in (6, 14):
        assert np.min(np.abs(det - ref[k])) <= max(1, int(0.01 * fs))
    # forcing the polarity still marks the positive side
    pos = detect_r_peaks(ecg, fs, polarity="positive")
    assert np.min(np.abs(pos - ref[6])) > 0.05 * fs


# Issue #1: false beats at the end of the recording. The odd reflection that
# forward-backward filtering uses as padding turned the last samples of these
# leads into a QRS-like transient in the 5-15 Hz band.
@pytest.mark.parametrize("rid,lead", [("00290", "V4"), ("00373", "V1")])
def test_ptbxl_no_false_beat_from_band_pass_edge(rid, lead):
    sig, fs, leads = load_ptbxl(rid)
    p = detect_r_peaks(sig[:, leads.index(lead)], fs, mains_freq=50)
    assert p.size == PTBXL_BEATS[rid]
    assert p[-1] < sig.shape[0] - 0.3 * fs  # v0.4.0: a beat at 9.94-9.97 s


# Issue #2: lockout. One very large beat lifts the signal-peak estimate (SPKI) of the
# adaptive threshold above the normal beats that follow; SPKI only learns from
# detected beats, so it never comes down. Fixed by the Pan & Tompkins search-back in
# the threshold loop (step 3a of detect_r_peaks).
def test_ptbxl_01077_iii_not_locked_out():
    sig, fs, leads = load_ptbxl("01077")
    ref = detect_r_peaks(sig[:, leads.index("II")], fs, mains_freq=50)
    p = detect_r_peaks(sig[:, leads.index("III")], fs, mains_freq=50)
    m = match_beats(p, ref, fs, tolerance=0.05)
    assert ref.size == 8 and m["fp"] == 0 and m["fn"] == 0, m  # v0.4: 2 of 8


def test_ptbxl_00876_avf_no_false_beats():
    sig, fs, leads = load_ptbxl("00876")
    ref = detect_r_peaks(sig[:, leads.index("II")], fs, mains_freq=50)
    p = detect_r_peaks(sig[:, leads.index("AVF")], fs, mains_freq=50)
    m = match_beats(p, ref, fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m


def test_ptbxl_00876_avf_no_search_back_cascade():
    # Issue #24: before gating step 3a against NPKI and bounding step 3c's RR
    # median, 00876 aVF reported 15 extra beats at 150 ms (24 total vs 9 in II).
    sig, fs, leads = load_ptbxl("00876")
    ref = detect_r_peaks(sig[:, leads.index("II")], fs, mains_freq=50)
    p = detect_r_peaks(sig[:, leads.index("AVF")], fs, mains_freq=50)
    m = match_beats(p, ref, fs, tolerance=0.15)
    assert m["fn"] == 0 and m["fp"] <= 1, m


@pytest.mark.parametrize("hr", [150.0, 160.0])
def test_tachycardia_search_back_recovers_small_beats(hr):
    fs = 250.0
    ecg, ref = synthetic_ecg(duration=30, fs=fs, heart_rate=hr, noise=0.01, seed=11)
    half = int(0.12 * fs)
    for r in ref[4::6]:
        ecg[max(r - half, 0) : r + half] *= 0.38
    det = detect_r_peaks(ecg, fs)
    keep = ref < ecg.size - fs
    m = match_beats(det[det < ecg.size - fs], ref[keep], fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m


def test_whole_record_search_back_respects_rr_lower_bound():
    from tenasig.ecg import _SB_WHOLE_RR_MIN, _search_back

    fs = 100.0
    # Clustered detections collapse median(diff(qrs)) to 25 samples (0.25 s),
    # while real 0.70 s intervals hold a candidate that passes slope/width.
    qrs = [100, 125, 150, 175, 200, 270, 340, 410]
    candidates = np.array([100, 125, 150, 175, 200, 235, 270, 305, 340, 375, 410])
    out = _search_back(
        qrs,
        candidates,
        n=500,
        distance=20,
        t_wave_window=36,
        max_slope=lambda _: 1.0,
        wave_width=lambda _: 2.0,
        min_rr=_SB_WHOLE_RR_MIN * fs,
    )
    assert out == qrs


def test_low_snr_search_back_limits_false_beats():
    rng = np.random.default_rng(9)
    clean_base, ref = synthetic_ecg(
        duration=15, fs=100.0, heart_rate=60, noise=0.0, t_amplitude=0.8, seed=9
    )
    ecg = 0.2 * clean_base + 0.035 * rng.standard_normal(clean_base.size)
    det = detect_r_peaks(ecg, 100.0)
    m = match_beats(det, ref, 100.0, tolerance=0.05)
    assert m["fn"] == 0 and m["fp"] <= 1, m


def test_giant_initial_beat_lockout_recovers_normal_beats():
    # A single giant beat in the first 2 s inflates init.mean() and NPKI so
    # subsequent normal beats fall in (NPKI, 2*NPKI]; lockout rescue must
    # still recover them via their QRS slope and width.
    fs = 100.0
    ecg, ref = synthetic_ecg(duration=15, fs=fs, heart_rate=100, noise=0.12, seed=7)
    half = int(0.08 * fs)
    ecg[max(ref[0] - half, 0) : ref[0] + half] *= 3.5
    det = detect_r_peaks(ecg, fs)
    keep = ref < ecg.size - fs
    m = match_beats(det[det < ecg.size - fs], ref[keep], fs, tolerance=0.05)
    assert m["fn"] == 0 and m["fp"] == 0, m


def test_mitbih_228_pvcs_do_not_lock_out_normal_beats():
    # MIT-BIH 228, lead MLII, first 180 s: frequent PVCs with about 7 times the
    # integrator energy of the normal beats. From 22 s on, v0.4 kept the threshold at
    # PVC level and found 132 of 210 beats (77 of the 78 missed beats are normal).
    d = np.load(DATA_DIR / "mitdb_228_mlii_180s.npz")
    x, fs, ref = d["signal"].astype(float), float(d["fs"]), d["beats"]
    m = match_beats(detect_r_peaks(x, fs, mains_freq=60), ref, fs, tolerance=0.15)
    assert m["fn"] <= 2 and m["fp"] <= 2, m


@pytest.mark.parametrize("fs", [100.0, 250.0, 360.0])
def test_search_back_recovers_beats_after_giant_beats(fs):
    ecg, ref = synthetic_ecg(duration=60, fs=fs, heart_rate=70, noise=0.01, seed=3)
    half = int(0.1 * fs)
    for r in ref[3::5]:  # every 5th beat 4 times as tall (16 times in the integrator)
        ecg[max(r - half, 0) : r + half] *= 4.0
    det = detect_r_peaks(ecg, fs)
    # the last second is left out: a gap at the very end is too short to search
    keep = ref < ecg.size - fs
    m = match_beats(det[det < ecg.size - fs], ref[keep], fs, tolerance=0.05)
    assert m["fp"] == 0 and m["fn"] == 0, m  # v0.4: 45 of 70 beats missed
