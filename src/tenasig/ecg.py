"""ECG cleaning and R-peak detection.

The detector follows the Pan-Tompkins pipeline:

    Pan J, Tompkins WJ. "A Real-Time QRS Detection Algorithm."
    IEEE Trans Biomed Eng. 1985;32(3):230-236.

band-pass (5-15 Hz) -> derivative -> squaring -> moving-window integration
-> adaptive threshold with T-wave rejection -> refinement to the dominant QRS
deflection, with a search-back for missed beats.

Edge handling of the band-pass (see step 1): Gustafsson F. "Determining the
initial states in forward-backward filtering." IEEE Trans Signal Process.
1996;44(4):988-992.
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy import signal

from .filters import _validate, bandpass, lowpass, notch, remove_baseline

__all__ = ["clean_ecg", "detect_r_peaks"]

_MIN_FS = 100.0

# T-wave rejection, for candidates within 360 ms of the previous beat
# (ratios are against the median of the last 8 accepted beats):
_T_SLOPE = 0.5  # slope ratio below this -> T wave (Pan & Tompkins 1985)
_T_SLOPE_WIDE = 0.75  # ... or slope ratio below this
_T_WIDTH = 1.8  # ... together with a half-height width ratio above this
_T_START_WIDTH = 4.0  # extreme width ratio of an initial bandpass edge artifact in step 3b
_GLOBAL_MIN_BEATS = 4  # whole-record re-check needs at least this many detections
_FLIP = 2.0  # polarity="auto": mark a beat on its opposite deflection if this much larger
_END_PAD = 1.0  # s of constant extension at the end before the QRS band-pass

# Search-back for missed beats (Pan & Tompkins 1985), run over the whole record:
_SB_RR = 1.66  # search a gap longer than this many median RR intervals
_SB_SLOPE = 0.3  # ... for a candidate with at least this QRS slope ratio
_SB_WHOLE_RR_MIN = 0.45  # s: lower bound on median RR in whole-record search-back

# Search-back during the adaptive threshold (Pan & Tompkins 1985), see step 3:
_SB_THRESHOLD = 0.5  # accept a candidate above this fraction of the threshold
_SB_NPKI = 2.0  # ... and at least this multiple of the running noise estimate NPKI
_SB_RESCUE_INIT_SNR = 20.0  # initial peak / median ratio indicating a giant beat in init
_SB_RESCUE_SPKI_SNR = 3.5  # active SPKI / NPKI ratio required for lockout rescue
_SB_RESCUE_SLOPE = 0.35  # minimum QRS slope ratio for lockout rescue in (NPKI, 2*NPKI]
_SB_RESCUE_WIDTH = 1.5  # maximum wave width ratio for lockout rescue in (NPKI, 2*NPKI]
_SB_SPKI_WEIGHT = 0.25  # weight of a beat found this way in the signal-peak estimate
_SB_RR_RANGE = (0.6, 1.5)  # s: the RR average is clamped to this range (100-40 bpm)


def clean_ecg(x, fs: float, mains_freq: float | None = 50.0) -> np.ndarray:
    """Remove baseline wander, power-line noise and high-frequency noise.

    Steps: 0.5 Hz high-pass, notch at ``mains_freq`` (skip with ``None``),
    40 Hz low-pass.
    """
    x = _validate(x, fs)
    y = remove_baseline(x, fs, cutoff=0.5)
    if mains_freq is not None and mains_freq < fs / 2:
        y = notch(y, fs, freq=mains_freq)
    if 40.0 < fs / 2:
        y = lowpass(y, fs, cutoff=40.0)
    return y


def detect_r_peaks(
    x,
    fs: float,
    refractory: float = 0.2,
    mains_freq: float | None = 50.0,
    polarity: str = "auto",
) -> np.ndarray:
    """Detect R peaks (QRS fiducial points) in a single-lead ECG.

    Parameters
    ----------
    x : 1-D ECG signal (any unit).
    fs : sampling rate in Hz (at least 100 Hz).
    refractory : minimum time between beats in seconds (0.2 s = 300 bpm max).
    mains_freq : power-line frequency for cleaning (50 or 60), or None.
    polarity : where to place each beat inside its QRS complex.
        ``"auto"`` (default) uses the dominant QRS deflection of the lead:
        the positive peak on upright leads, the negative peak on leads whose
        QRS points down (often III, aVR, V1). A beat whose opposite deflection
        is more than twice as large (e.g. a PVC pointing the other way) is
        marked on that deflection instead. ``"positive"`` always uses the
        maximum, ``"negative"`` always the minimum.

    Returns
    -------
    np.ndarray of int, sample indices of the detected beats.

    Notes
    -----
    T-wave rejection extends Pan & Tompkins (1985). A candidate within 360 ms
    of the previous beat is treated as a T wave if its maximum slope is under
    half the typical QRS slope, or under 0.75 of it while also being more than
    1.8 times as wide. The width test catches tall T waves at low sampling
    rates (e.g. 100 Hz), where the slope test alone is not enough. A second
    pass then drops any detection that is both under half the record's median
    QRS slope and over 1.8 times its median width (this catches T waves at the
    start of a recording, before the running estimates have settled).

    Search-back (Pan & Tompkins 1985): if no beat is found for 1.66 RR averages
    (median of the last 8 RR intervals, clamped to 0.6-1.5 s), the largest
    candidate in that interval above half the threshold and above ``2 * NPKI``
    is taken as a beat. This keeps one very large beat from lifting the
    threshold above all the beats that follow it (the "lockout"), while
    preventing noise-level peaks from collapsing SPKI on low-amplitude leads.
    A second search-back over the whole record then judges candidates on QRS
    slope and width in the cleaned signal.

    A beat whose peak would be the first or last sample is not reported: its
    true peak is outside the recording (or it is an edge artifact).
    """
    if polarity not in ("auto", "positive", "negative"):
        raise ValueError(f"polarity must be 'auto', 'positive' or 'negative', got {polarity!r}")
    x = _validate(x, fs)
    if fs < _MIN_FS:
        raise ValueError(f"fs must be at least {_MIN_FS} Hz, got {fs}")
    if x.size < int(2 * fs):
        raise ValueError("need at least 2 seconds of signal")

    # 1. QRS-enhancing chain. Before the 5-15 Hz band-pass, the end of the signal
    #    is extended by 1 s of its last value. Forward-backward filtering pads
    #    each end by default with an odd (point-symmetric) reflection, which
    #    turns a ramp or step in the last samples into a QRS-like transient;
    #    a constant extension does not (on edge transients of forward-backward
    #    filtering see Gustafsson 1996). Only the end is extended: on PTB-XL
    #    the false beats were at the end, and extending the start as well gave
    #    no gain and changed the initial threshold.
    pad = np.full(int(round(_END_PAD * fs)), x[-1])
    qrs_band = bandpass(np.concatenate([x, pad]), fs, 5.0, 15.0, order=2)[: x.size]
    deriv = np.gradient(qrs_band)
    squared = deriv**2
    win = max(int(round(0.15 * fs)), 1)
    mwi = np.convolve(squared, np.ones(win) / win, mode="same")

    # 2. Candidate peaks, at most one per refractory period.
    #    Rank local MWI peaks by mwi * max_slope**2 (equivalently
    #    sqrt(mwi) * max_slope) so within one refractory window a sharp
    #    low-amplitude or notched QRS beats a slightly taller but broad P or T
    #    wave in the 5-15 Hz band.
    distance = max(int(round(refractory * fs)), 1)
    raw_peaks, _ = signal.find_peaks(mwi)
    if raw_peaks.size == 0:
        return np.array([], dtype=int)

    # 3. Adaptive threshold (signal / noise peak running estimates)
    #    with T-wave rejection, measured on the cleaned (0.5-40 Hz) signal.
    cleaned = clean_ecg(x, fs, mains_freq=mains_freq)
    abs_clean = np.abs(cleaned)
    abs_slope = np.abs(np.gradient(cleaned))
    slope_half = max(int(round(0.075 * fs)), 1)
    peak_half = int(round(0.1 * fs))
    t_wave_window = int(round(0.36 * fs))

    def max_slope(i):
        return abs_slope[max(i - slope_half, 0) : i + slope_half + 1].max()

    scores = np.array([mwi[pk] * (max_slope(pk) ** 2) for pk in raw_peaks], dtype=float)
    kept = []
    suppressed = np.zeros(raw_peaks.size, dtype=bool)
    for idx in np.argsort(-scores, kind="mergesort"):
        if suppressed[idx]:
            continue
        pk = int(raw_peaks[idx])
        kept.append(pk)
        suppressed[idx] = True
        j = idx - 1
        while j >= 0 and pk - raw_peaks[j] < distance:
            suppressed[j] = True
            j -= 1
        j = idx + 1
        while j < raw_peaks.size and raw_peaks[j] - pk < distance:
            suppressed[j] = True
            j += 1
    candidates = np.array(sorted(kept), dtype=int)

    def wave_width(i):
        lo = max(i - peak_half, 0)
        m = lo + int(np.argmax(abs_clean[lo : i + peak_half + 1]))
        with warnings.catch_warnings():
            # a maximum on a slope (not a local peak) has width 0; that is fine here
            warnings.simplefilter("ignore", RuntimeWarning)  # scipy PeakPropertyWarning
            return signal.peak_widths(abs_clean, [m], rel_height=0.5)[0][0]

    def is_t_wave(slope, width):
        slope_ratio = slope / np.median(slopes[-8:])
        width_ratio = width / max(np.median(widths[-8:]), 1.0)
        return slope_ratio < _T_SLOPE or (slope_ratio < _T_SLOPE_WIDE and width_ratio > _T_WIDTH)

    init = mwi[: int(2 * fs)]
    spki = init.max() / 3.0
    npki = init.mean() / 2.0
    med_init = float(np.median(init))
    init_peak_ratio = float(init.max() / med_init) if med_init > 0 else 0.0
    threshold = npki + 0.25 * (spki - npki)
    qrs, slopes, widths = [], [], []
    rejected = []  # candidates rejected since the last beat
    rr_lo, rr_hi = (r * fs for r in _SB_RR_RANGE)
    for p in candidates:
        # 3a. Search-back (Pan & Tompkins 1985). The signal-peak estimate SPKI only
        #     learns from detected beats, so one very large beat (a PVC or an
        #     artefact) can lift the threshold above the normal beats that follow,
        #     and they are never detected to bring it down again (issue #2, MIT-BIH
        #     228). If no beat was found for 1.66 RR averages, the largest candidate
        #     in that interval above half the threshold is taken as a beat, and it
        #     moves SPKI with a larger weight (0.25), as in Pan & Tompkins.
        #     The RR average is the median of the last 8 RR intervals clamped to
        #     0.6-1.5 s: extra detections (P or T waves, noise) would otherwise
        #     shorten it, so a normal RR interval looks like a missed beat and the
        #     search-back fills it with more of the same. Only the interval up to
        #     1.66 RR averages after the last beat is searched, not the whole gap to
        #     the current candidate (otherwise the P wave just before a beat is
        #     taken), and a candidate that looks like a T wave is skipped. No QRS
        #     width test: on MIT-BIH the wide candidates rejected that way were PVCs.
        while qrs and rejected:
            rr = float(np.median(np.diff(qrs[-9:]))) if len(qrs) > 1 else rr_hi
            limit = _SB_RR * min(max(rr, rr_lo), rr_hi)
            if p - qrs[-1] <= limit:
                break
            best = None
            for c in rejected:
                if (
                    mwi[c] <= _SB_THRESHOLD * threshold
                    or c - qrs[-1] < distance
                    or c - qrs[-1] > limit
                    or p - c < distance
                    or (best is not None and mwi[c] <= mwi[best])
                ):
                    continue
                slope_c = width_c = None
                if mwi[c] <= _SB_NPKI * npki:
                    # A giant beat in the first 2 s inflates init.mean() and NPKI;
                    # rescue narrow, steep QRS candidates strictly above NPKI while
                    # SPKI remains elevated, without re-admitting low-SNR T waves.
                    if (
                        mwi[c] <= npki
                        or init_peak_ratio <= _SB_RESCUE_INIT_SNR
                        or spki <= _SB_RESCUE_SPKI_SNR * npki
                    ):
                        continue
                    slope_c, width_c = max_slope(c), wave_width(c)
                    sr = slope_c / np.median(slopes[-8:])
                    wr = width_c / max(np.median(widths[-8:]), 1.0)
                    if sr < _SB_RESCUE_SLOPE or wr > _SB_RESCUE_WIDTH:
                        continue
                if c - qrs[-1] < t_wave_window:
                    if slope_c is None:
                        slope_c, width_c = max_slope(c), wave_width(c)
                    if is_t_wave(slope_c, width_c):
                        continue
                best = c
            if best is None:
                break
            qrs.append(best)
            slopes.append(max_slope(best))
            widths.append(wave_width(best))
            spki = _SB_SPKI_WEIGHT * mwi[best] + (1 - _SB_SPKI_WEIGHT) * spki
            threshold = npki + 0.25 * (spki - npki)
            rejected = [c for c in rejected if c > best]

        is_beat = mwi[p] > threshold
        slope = width = None
        if is_beat and qrs and p - qrs[-1] < t_wave_window:
            slope, width = max_slope(p), wave_width(p)
            if is_t_wave(slope, width):
                is_beat = False  # T wave
        if is_beat:
            qrs.append(p)
            slopes.append(slope if slope is not None else max_slope(p))
            widths.append(width if width is not None else wave_width(p))
            spki = 0.125 * mwi[p] + 0.875 * spki
            rejected = []
        else:
            npki = 0.125 * mwi[p] + 0.875 * npki
            rejected.append(int(p))
        threshold = npki + 0.25 * (spki - npki)

    if not qrs:
        return np.array([], dtype=int)

    # 3b. Second pass against the whole record. Early on, the running medians
    #     rest on one or two beats (and the first detection may itself be the
    #     T wave of a beat cut off at the start), so re-check detections against
    #     the median QRS of the record: under half its slope and over 1.8 times
    #     its width looks like a T wave. A wide, gentle complex can also be a
    #     beat, though (a PVC), so only a detection that could be a T wave or an
    #     artefact is checked:
    #     - it is within 360 ms of the previous detection or of the start of the
    #       recording (the Pan & Tompkins 1985 T-wave window), or
    #     - removing it leaves an RR interval no longer than the search-back limit
    #       (1.66 median RR), i.e. the rhythm does not need it. A PVC is usually
    #       followed by a compensatory pause, so removing it would leave a gap.
    #       The last detection is checked this way only if it is within one
    #       refractory period of the end of the recording.
    if len(qrs) >= _GLOBAL_MIN_BEATS:
        s_med, w_med = np.median(slopes), max(np.median(widths), 1.0)
        limit = _SB_RR * float(np.median(np.diff(qrs)))
        keep = []
        for i, (p, s_, w_) in enumerate(zip(qrs, slopes, widths)):
            prev = qrs[i - 1] if i else 0
            if i + 1 < len(qrs):
                needed = qrs[i + 1] - prev > limit
            else:
                needed = x.size - 1 - p >= distance or x.size - 1 - prev > limit
            may_be_t = p - prev < t_wave_window or not needed
            slope_limit = (
                _T_SLOPE_WIDE
                if i == 0 and p < distance and not needed and w_ / w_med > _T_START_WIDTH
                else _T_SLOPE
            )
            if not (may_be_t and s_ / s_med < slope_limit and w_ / w_med > _T_WIDTH):
                keep.append(p)
        qrs = keep

    # 3c. Search-back for missed beats (Pan & Tompkins 1985). A gap longer than
    #     1.66 median RR intervals most likely holds a beat that fell under the
    #     threshold. At 100 Hz a narrow QRS has much of its energy above the
    #     5-15 Hz band, so a small beat can sit at noise level in the MWI. The
    #     candidate is therefore judged on the cleaned signal instead, like the
    #     T-wave test: the steepest candidate in the gap is a beat if its slope is
    #     at least 0.3 of the record's median QRS slope, it is no more than 1.8
    #     times as wide, and it passes the T-wave test.
    if len(qrs) >= _GLOBAL_MIN_BEATS:
        qrs = _search_back(
            qrs,
            candidates,
            x.size,
            distance,
            t_wave_window,
            max_slope,
            wave_width,
            min_rr=_SB_WHOLE_RR_MIN * fs,
        )

    # 4. Refine each detection to the QRS peak in the cleaned signal: the lead's
    #    dominant deflection (median over beats). With polarity="auto", a beat
    #    whose opposite deflection is more than twice as large is marked there
    #    instead: an ectopic beat (e.g. a PVC) can point the other way from the
    #    lead's normal beats. Only beats whose whole window is inside the
    #    recording are switched (a QRS cut off at an end cannot be judged).
    windows = [(max(p - peak_half, 0), min(p + peak_half + 1, x.size)) for p in qrs]
    auto = polarity == "auto"
    if auto:
        pos = np.median([cleaned[lo:hi].max() for lo, hi in windows])
        neg = np.median([-cleaned[lo:hi].min() for lo, hi in windows])
        polarity = "negative" if neg > pos else "positive"
    oriented = (1.0 if polarity == "positive" else -1.0) * cleaned
    strength = {}  # beat sample -> size of the deflection it was placed on
    for lo, hi in windows:
        seg = oriented[lo:hi]
        if auto and lo > 0 and hi < x.size and -seg.min() > _FLIP * max(seg.max(), 0.0):
            r, size = lo + int(np.argmin(seg)), -seg.min()
        else:
            r, size = lo + int(np.argmax(seg)), seg.max()
        strength[r] = max(size, strength.get(r, -np.inf))
    # Refinement can pull two detections onto nearby samples; keep the stronger.
    keep = []
    for r in sorted(strength):
        if keep and r - keep[-1] < distance:
            if strength[r] > strength[keep[-1]]:
                keep[-1] = r
        else:
            keep.append(r)
    r_peaks = np.asarray(keep, dtype=int)
    # 5. A beat must peak inside the recording. If the maximum is the first or
    #    last sample, it is a filter edge transient, baseline drift, or a QRS cut
    #    off by the end of the recording whose true peak lies outside it. Same
    #    convention as scipy.signal.find_peaks, which never returns the end samples.
    return r_peaks[(r_peaks > 0) & (r_peaks < x.size - 1)]


def _search_back(
    qrs, candidates, n, distance, t_wave_window, max_slope, wave_width, min_rr=0.0
):
    """Fill RR gaps longer than ``_SB_RR`` median RR intervals with the best QRS-like
    candidate (see step 3c of ``detect_r_peaks``). The stretches before the first
    beat and after the last are checked the same way."""
    qrs = list(qrs)
    limit = _SB_RR * max(float(np.median(np.diff(qrs))), min_rr)
    s_med = float(np.median([max_slope(p) for p in qrs]))
    w_med = max(float(np.median([wave_width(p) for p in qrs])), 1.0)
    # (start, end, start is a beat): the gaps between beats and at both ends
    stack = [(0, qrs[0], False), (qrs[-1], n - 1, True)]
    stack += [(a, b, True) for a, b in zip(qrs[:-1], qrs[1:])]
    found = []
    while stack:
        a, b, after_beat = stack.pop()
        if b - a <= limit:
            continue
        lo = np.searchsorted(candidates, a + distance if after_beat else a)
        hi = np.searchsorted(candidates, b - distance, side="right")
        best, best_slope = None, 0.0
        for c in candidates[lo:hi]:
            slope = max_slope(c)
            sr, wr = slope / s_med, wave_width(c) / w_med
            if sr < _SB_SLOPE or wr > _T_WIDTH or slope <= best_slope:
                continue
            if after_beat and c - a < t_wave_window and (
                sr < _T_SLOPE or (sr < _T_SLOPE_WIDE and wr > _T_WIDTH)
            ):
                continue  # T wave of the beat before
            best, best_slope = int(c), slope
        if best is not None:
            found.append(best)
            stack += [(a, best, after_beat), (best, b, True)]
    return sorted(qrs + found)
