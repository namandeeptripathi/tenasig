"""tenasig: simple, tested biosignal processing for students and low-resource clinics.

"Tena" (ጤና) means "health" in Amharic.
"""

from .ecg import clean_ecg, detect_r_peaks
from .filters import bandpass, highpass, lowpass, notch, remove_baseline
from .hrv import heart_rate, hrv_summary, hrv_time, rr_intervals
from .metrics import match_beats
from .synth import synthetic_ecg

__version__ = "0.4.0"

__all__ = [
    "bandpass",
    "clean_ecg",
    "detect_r_peaks",
    "heart_rate",
    "highpass",
    "hrv_time",
    "hrv_summary",
    "lowpass",
    "match_beats",
    "notch",
    "remove_baseline",
    "rr_intervals",
    "synthetic_ecg",

]
