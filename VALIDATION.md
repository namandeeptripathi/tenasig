# Validation

Every number here comes from a script in `examples/` that you can rerun. Caveats
are stated next to the numbers. tenasig is not a medical device.

## Summary

| Dataset | Measure | v0.2.1 | v0.3.0 | v0.4.0 | main (unreleased) |
|---|---|---|---|---|---|
| MIT-BIH Arrhythmia, 44 records, lead MLII | Gross sensitivity | 96.95% | 98.03% | 98.59% | 99.67% |
| | Gross PPV | 99.68% | 99.57% | 99.60% | 99.54% |
| | PVC (V) beats marked > 50 ms from the annotation | not run | 10.08% | 2.43% | 2.66% |
| PTB-XL, all 21,799 records (100 Hz), vote metric | Records where every lead matches the consensus beats | not run | 60.73% | 61.26% | 63.63% |
| | Gross Se / PPV over all leads | not run | 99.36% / 99.09% | 99.41% / 99.08% | 99.52% / 99.07% |
| PTB-XL, old count metric | Records where all 12 leads agree | 51.77% | 55.91% | 56.71% | 58.80% |

"main (unreleased)" in the table above reflects v0.5.0 (commit `ca6a233` baseline),
which added the end-of-record fix for issue #1 and the search-back in the threshold
loop against lockout (issue #2). See "Since v0.5.0: false beats on low-amplitude
leads (issue #24)" below for the Stage 4 (`E2d`) and Stage 7 numbers.

The MIT-BIH numbers are against the database's reference beat annotations. The PTB-XL
numbers are not: PTB-XL has no beat annotations, so its "consensus beats" are the beats
that at least 7 of 12 leads agree on **in tenasig's own detections**. They measure
agreement between leads, not accuracy.

## MIT-BIH Arrhythmia Database, all 44 non-paced records

Data: MIT-BIH Arrhythmia Database (Moody & Mark 2001, PhysioNet), 48 half-hour
records at 360 Hz, minus the 4 paced records (102, 104, 107, 217) as is usual.
Lead MLII (selected by name; it is channel 0 in every record except 114).
Settings: `detect_r_peaks(x, 360, mains_freq=60)`, matching window 150 ms, all
beat annotations (`NLRBAaJSVrFejnE/fQ?`) used as reference.

Gross over 100,733 annotated beats, main: **Se 99.67%, PPV 99.54%** (TP 100,397,
FP 465, FN 336). v0.4.0: Se 98.59%, PPV 99.60% (FN 1,423, FP 398). v0.3.0: Se 98.03%,
PPV 99.57% (FN 1,980, FP 428). v0.2.1: Se 96.95%, PPV 99.68%.

The TP, FP, FN, Se and PPV columns are main; see "Since v0.4.0: lockout" below for
the records that changed.

| Record | Beats | TP | FP | FN | Se | PPV | Se (v0.3.0) | PPV (v0.3.0) |
|---|---|---|---|---|---|---|---|---|
| 100 | 2273 | 2273 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 101 | 1865 | 1864 | 4 | 1 | 99.95% | 99.79% | 99.89% | 99.73% |
| 103 | 2084 | 2082 | 0 | 2 | 99.90% | 100.00% | 99.90% | 100.00% |
| 105 | 2572 | 2561 | 35 | 11 | 99.57% | 98.65% | 99.53% | 98.77% |
| 106 | 2027 | 1986 | 1 | 41 | 97.98% | 99.95% | 92.80% | 99.95% |
| 108 | 1763 | 1751 | 144 | 12 | 99.32% | 92.40% | 95.92% | 90.82% |
| 109 | 2532 | 2532 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 111 | 2124 | 2123 | 0 | 1 | 99.95% | 100.00% | 99.86% | 100.00% |
| 112 | 2539 | 2539 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 113 | 1795 | 1795 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 114 | 1879 | 1878 | 0 | 1 | 99.95% | 100.00% | 99.95% | 100.00% |
| 115 | 1953 | 1953 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 116 | 2412 | 2391 | 2 | 21 | 99.13% | 99.92% | 99.09% | 99.87% |
| 117 | 1535 | 1535 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 118 | 2278 | 2278 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 119 | 1987 | 1987 | 1 | 0 | 100.00% | 99.95% | 100.00% | 99.95% |
| 121 | 1863 | 1862 | 0 | 1 | 99.95% | 100.00% | 99.95% | 100.00% |
| 122 | 2476 | 2476 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 123 | 1518 | 1515 | 0 | 3 | 99.80% | 100.00% | 99.80% | 100.00% |
| 124 | 1619 | 1613 | 0 | 6 | 99.63% | 100.00% | 98.09% | 100.00% |
| 200 | 2601 | 2597 | 2 | 4 | 99.85% | 99.92% | 99.77% | 99.88% |
| 201 | 1963 | 1908 | 0 | 55 | 97.20% | 100.00% | 96.84% | 100.00% |
| 202 | 2136 | 2130 | 0 | 6 | 99.72% | 100.00% | 99.20% | 100.00% |
| 203 | 2980 | 2919 | 17 | 61 | 97.95% | 99.42% | 97.08% | 99.42% |
| 205 | 2656 | 2646 | 0 | 10 | 99.62% | 100.00% | 99.59% | 100.00% |
| 207 | 1860 | 1852 | 237 | 8 | 99.57% | 88.65% | 97.20% | 91.27% |
| 208 | 2955 | 2938 | 3 | 17 | 99.42% | 99.90% | 96.21% | 99.89% |
| 209 | 3005 | 3005 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 210 | 2650 | 2628 | 4 | 22 | 99.17% | 99.85% | 98.68% | 99.81% |
| 212 | 2748 | 2748 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 213 | 3251 | 3249 | 0 | 2 | 99.94% | 100.00% | 99.85% | 100.00% |
| 214 | 2262 | 2258 | 1 | 4 | 99.82% | 99.96% | 99.56% | 99.96% |
| 215 | 3363 | 3361 | 0 | 2 | 99.94% | 100.00% | 99.91% | 100.00% |
| 219 | 2154 | 2154 | 0 | 0 | 100.00% | 100.00% | 99.91% | 100.00% |
| 220 | 2048 | 2048 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 221 | 2427 | 2418 | 0 | 9 | 99.63% | 100.00% | 86.57% | 100.00% |
| 222 | 2483 | 2465 | 0 | 18 | 99.28% | 100.00% | 98.79% | 100.00% |
| 223 | 2605 | 2595 | 0 | 10 | 99.62% | 100.00% | 99.42% | 100.00% |
| 228 | 2053 | 2050 | 7 | 3 | 99.85% | 99.66% | 56.06% | 99.48% |
| 230 | 2256 | 2256 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% |
| 231 | 1571 | 1570 | 0 | 1 | 99.94% | 100.00% | 99.94% | 100.00% |
| 232 | 1780 | 1780 | 7 | 0 | 100.00% | 99.61% | 99.94% | 99.61% |
| 233 | 3079 | 3076 | 0 | 3 | 99.90% | 100.00% | 99.84% | 100.00% |
| 234 | 2753 | 2752 | 0 | 1 | 99.96% | 100.00% | 99.89% | 100.00% |

**Beat placement** against the annotations (beats matched within 150 ms), by
annotated beat type:

| Beat type | Version | Beats matched | Median error | 95th percentile | > 50 ms off |
|---|---|---|---|---|---|
| Normal (N) | v0.3.0 | 73,472 | 2.8 ms | 5.6 ms | 0.52% |
| | v0.4.0 | 73,531 | 2.8 ms | 5.6 ms | 0.18% |
| | main | 74,435 | 2.8 ms | 5.6 ms | 0.18% |
| Ventricular (V) | v0.3.0 | 6,100 | 5.6 ms | 83.3 ms | 10.08% |
| | v0.4.0 | 6,590 | 2.8 ms | 38.9 ms | 2.43% |
| | main | 6,756 | 2.8 ms | 38.9 ms | 2.66% |
| All other beat types | v0.3.0 | 19,181 | 2.8 ms | 5.6 ms | 0.66% |
| | v0.4.0 | 19,189 | 2.8 ms | 5.6 ms | 0.10% |
| | main | 19,206 | 2.8 ms | 5.6 ms | 0.11% |

(`validate_mitbih.py` prints this table. Errors are to the nearest detection; at
360 Hz one sample is 2.8 ms.)

What changed in v0.4.0 (found on PTB-XL 12305): the whole-record re-check no longer
removes PVCs as T waves, and a beat that points the other way from the lead's
normal beats is marked on its own dominant deflection. 221 (Se 86.6% → 99.3%) and
106 (92.8% → 97.7%) were failing for the first reason, not the "lockout" as one
might guess; 108 gained from the second (FN 72 → 13).

Where it still fails:
- **228** was the worst record in v0.4.0 (Se 56%, the "lockout"); it is now 99.85%
  (see "Since v0.4.0: lockout" below).
- **201 (Se 97.2%)**, **203 (98.0%)**: not investigated yet.
- **207 (PPV 89%)** and **108 (PPV 92%)**: false beats. 207 contains ventricular
  flutter episodes (233 of its 237 false beats are inside them; flutter waves are
  not beat annotations); the v0.3.0 search-back added 88 of its false beats and the
  lockout search-back 65 more. 108 is known for large P waves and noise; not
  investigated yet.

Reproduce (MIT-BIH is downloaded from PhysioNet, or pass a local folder):

```bash
pip install -e ".[validation]"
python examples/validate_mitbih.py
python examples/validate_mitbih.py path/to/mitdb        # local copy
```

### Record 100 in detail (v0.2)

Data: record 100 from the MIT-BIH Arrhythmia Database (Moody & Mark 2001, PhysioNet),
30 min, 360 Hz, 2273 annotated beats (2239 N, 33 A, 1 V).
Settings: `detect_r_peaks(x, 360, mains_freq=60)`, matching window 150 ms. Results are the same for v0.1 and v0.2.

| Lead | Reference beats | Detected | TP | FP | FN | Sensitivity | PPV |
|---|---|---|---|---|---|---|---|
| MLII | 2273 | 2273 | 2273 | 0 | 0 | 100.00% | 100.00% |
| V5 | 2273 | 2268 | 2268 | 0 | 5 | 99.78% | 100.00% |

R-peak timing on MLII versus the annotations: median error 0.0 ms, 95th percentile of absolute error 2.8 ms.

HRV from the detected beats closely matches HRV from the annotated beats (MLII; HRV here uses all beats, including the 34 non-normal ones):

| Metric | From detected beats | From annotations |
|---|---|---|
| Mean RR (ms) | 794.6 | 794.6 |
| SDNN (ms) | 48.5 | 48.8 |
| RMSSD (ms) | 62.4 | 63.2 |
| pNN50 (%) | 10.3 | 10.0 |

**Caveat:** record 100 is one of the easiest records in the database (mostly normal sinus rhythm, clean signal). v0.4.0 still scores 2273/2273 on MLII with no false beats. See the 44-record table above for the harder records.

Reproduce:

```bash
pip install -e ".[validation]"
git clone --depth 1 https://github.com/MIT-LCP/wfdb-python.git
python examples/validate_mitbih.py wfdb-python/sample-data 100
```

## PTB-XL, all 21,799 records (100 Hz, 12 leads, 10 s each)

Data: PTB-XL version 1.0.3 (Wagner et al., PhysioNet), the 100 Hz files.
PTB-XL has no beat-by-beat annotations, so the 12 leads of each record are
compared with each other. Settings: `detect_r_peaks(x, 100, mains_freq=50)`.

**Vote metric (main, since v0.4.0).** A beat is real if at least 7 of the 12 leads
have a detection within 150 ms of it. Each lead is scored against those consensus
beats (sensitivity, PPV). How far apart the leads place the same beat is reported
separately, as the timing spread.

**The consensus is built from tenasig's own detections** on the 12 leads of the
record, not from reference annotations (PTB-XL has none at beat level). The PTB-XL
sensitivity and PPV below therefore measure how well each lead agrees with the
detector's majority, not accuracy against a cardiologist. Accuracy against reference
annotations is the MIT-BIH section above.

**Count metric (old, kept for comparison).** A lead agrees if it finds the majority
beat count and each beat is within 50 ms of the median across agreeing leads. It
mixes up "missed or extra beat" with "different landmark of the same beat": paced
record 05547 scored 0/12 leads although every lead finds all 10 beats (some leads
mark the pacemaker spike, others the wide QRS about 140 ms later). Under the vote
metric it scores 12/12 with a 140 ms timing spread.

**What this does and does not show.** Both are consistency checks, not accuracy:
a beat missed by 6 or more leads is not a consensus beat, so those leads are not
charged a miss. Use them to compare versions and find failure cases, not as a
sensitivity figure for a single lead.

### Since v0.4.0: false beats at the end of the record (issue #1)

The most common failure type in v0.4.0 was **edge** (8,504 leads). On the example
leads, a glitch in the last raw samples was spread backwards by the zero-phase filters
into a 100-250 ms ramp. Padding experiments on records 1-2,000 showed that the false
beats come from the 5-15 Hz band-pass of the detection chain (not from `clean_ecg`),
and only from its end: forward-backward filtering pads with an odd reflection, which
turns a ramp or step in the last samples into a QRS-like transient. The detector now
extends the end of the signal by 1 s of its last value before that band-pass.

| Measure (all 21,799 records, vote metric) | v0.4.0 | with the #1 fix |
|---|---|---|
| Records where every lead matches | 13,353 (61.26%) | 13,812 (63.36%) |
| Records where all but at most one lead match | 18,058 (82.84%) | 18,377 (84.30%) |
| Leads matching (of 261,588) | 244,617 (93.51%) | 245,857 (93.99%) |
| Extra detections (FP) | 29,772 | 28,353 |
| Missed beats (FN) | 19,123 | 19,189 |
| Leads of type "edge" | 8,504 (in 4,109 records) | 7,262 (in 3,518 records) |
| Records where all leads agree, old count metric | 12,362 (56.71%) | 12,792 (58.68%) |

Every rhythm group improves (e.g. SR 64.18% → 66.40%, AFIB 45.31% → 47.42% of records
where every lead matches). What got worse: 66 more missed beats (in records 1-2,000, the
changes we plotted were QRS complexes cut off by the end of the recording that some
leads now report and others do not); landmark-only
records 991 → 1,020 (records that now pass the vote metric but still have landmark
differences). MIT-BIH: 2 more false beats (records 105 and 207), both in the last 0.2 s
of the recording; nothing else changed.

Not fixed: when the raw data itself has a large step in its last samples (e.g. 05710
V1, 16154 I, 10399 III), the step still looks like a QRS. Edge remains the most common
failure type.

### Since v0.4.0: lockout (issue #2)

On MIT-BIH 228 the PVCs have about 7 times the integrator (MWI) energy of the normal
beats. The signal-peak estimate SPKI settled at PVC level, the threshold sat at about
twice the normal beats, and since SPKI only learns from detected beats it never came
down: 902 of 2,053 beats missed. The whole-record search-back could not help, because
with half the beats missing the median RR doubles and no gap looks long. The detector
now has the Pan & Tompkins (1985) search-back in the threshold loop: if no beat is found
for 1.66 RR averages, the largest candidate in that interval above half the threshold is
a beat, and it moves SPKI with weight 0.25. The RR average (median of the last 8 RR
intervals) is clamped to 0.6-1.5 s, and only the interval up to 1.66 RR averages after
the last beat is searched; without these two limits, P waves and noise on low-amplitude
PTB-XL leads shortened the RR average and the search-back filled every RR interval with
them (records 1-2,000: 589 more false beats, 199 fewer misses).

Variants tried on MIT-BIH (44 records) and PTB-XL records 1-2,000 (errors = FP + FN):

| Variant | MIT-BIH errors | 228 FN | PTB-XL 1-2,000 errors |
|---|---|---|---|
| before (v0.4.0 + #1 fix) | 1,823 | 902 | 3,995 |
| cap SPKI input at 1.5-3 times the median of the last 8 beats (228 only) | | 826-858 | |
| search-back, whole gap to the next candidate | 920 | 2 | 4,385 |
| ... plus SPKI cap at 2 times | 924 | 1 | 4,518 |
| search-back, 1.66 RR window only | 798 | 3 | 4,314 |
| ... plus RR clamped to 0.6-1.5 s (**shipped**) | **801** | **3** | **3,824** |
| ... plus candidate width at most 2.5 times the recent beats | 862 | 5 | 3,786 |
| ... plus width at most 1.8 times | 919 | 5 | 3,780 |
| ... plus slope and width (QRS-like) test | 925 | 5 | 3,818 |

Capping SPKI does not help: the lockout is a steady state at PVC level, not one
outlier. The width tests remove noise picks on PTB-XL but also real PVCs on MIT-BIH
(208: 17 → 71 missed), and the two cannot be told apart by slope, width or amplitude.

MIT-BIH, 44 records, lead MLII:

| Measure | before | main |
|---|---|---|
| Gross Se | 98.59% | 99.67% |
| Gross PPV | 99.60% | 99.54% |
| Missed beats (FN) | 1,423 | 336 |
| False beats (FP) | 400 | 465 |
| 228 | Se 56.06%, FN 902, FP 6 | Se 99.85%, FN 3, FP 7 |

22 records miss fewer beats (e.g. 208 FN 74 → 17, 124 31 → 6, 201 62 → 55, 203 73 → 61)
and none misses more. False beats: 207 172 → 237 (all but 4 of its false beats are in
its ventricular flutter episodes), 203 16 → 17, 228 6 → 7; 200 and 210 one fewer.

PTB-XL, all 21,799 records, vote metric:

| Measure | before | main |
|---|---|---|
| Records where every lead matches | 13,812 (63.36%) | 13,870 (63.63%) |
| Records where all but at most one lead match | 18,377 (84.30%) | 18,483 (84.79%) |
| Leads matching (of 261,588) | 245,857 (93.99%) | 246,306 (94.16%) |
| Missed beats (FN) | 19,189 | 15,403 |
| Extra detections (FP) | 28,353 | 30,189 |
| Leads of type "lockout" | 912 (in 580 records) | 635 (in 446 records) |
| Leads of type "missed beat" | 1,547 | 1,260 |
| Records where all leads agree, old count metric | 12,792 (58.68%) | 12,818 (58.80%) |

What got worse: 1,836 more false beats; 974 leads have more errors (801 of them of type
"low amplitude": the search-back takes noise or a P wave on a lead whose QRS is about
noise size), against 1,481 leads with fewer. By rhythm, records where every lead
matches drop for SBRAD (63.89% → 62.48%), BIGU (28.05% → 26.83%) and AFIB (47.42% →
47.36%) and rise for the others (e.g. STACH 54.84% → 56.54%, SARRH 58.55% → 59.97%).
Landmark-only records 1,020 → 1,052. MIT-BIH: PVC beats marked more than 50 ms off
2.43% → 2.66%, while 166 more PVCs are matched (6,590 → 6,756).

Not fixed: when the normal beats sit far below half the threshold, the search-back
cannot reach them (00858 V3: 5 of 24 beats, was 1; 01426 V4: still 3 of 14, its normal
beats are at about 0.1 times the threshold set by a few huge ones). 635 leads are still
of type "lockout", so issue #2 stays open.

### Since v0.5.0: false beats on low-amplitude leads (issue #24)

The PR #18 search-back in step 3a accepted any candidate above `0.5 * threshold`. On
low-amplitude leads where `spki <= 5 * npki`, `0.5 * threshold` drops below `npki`,
so noise and P/T-wave peaks entered `qrs`, lowered `spki`, and collapsed the
unclamped median RR in step 3c (`_search_back`), inserting further false beats.

Two incremental sets of changes in `detect_r_peaks` and `_search_back` address this:

**Stage 4 (`E2d`) — search-back gating and RR floor:**
1. Gate step 3a above `2.0 * npki` (`_SB_NPKI = 2.0`), with a lockout rescue in
   `(npki, 2.0 * npki]` when `init.max() / median(init) > 20.0`, `spki > 3.5 * npki`,
   and the candidate has QRS-like morphology in `cleaned` (`slope_ratio >= 0.35`,
   `width_ratio <= 1.5`). This prevents an initial giant beat inflating `init.mean()`
   and `npki` from locking out normal beats.
2. Clamp the median RR lower bound in step 3c (`_search_back`) to `0.45 s`
   (`_SB_WHOLE_RR_MIN`), blocking false-beat cascades while still recovering missed
   beats in tachycardia up to 160 bpm.

**Stage 7 (current working tree) — candidate ranking and start-transient width check:**
3. Step 2 replaces amplitude-only MWI peak spacing (`signal.find_peaks(mwi, distance=distance)`)
   with steepness-weighted non-maximum suppression over local MWI peaks (`raw_peaks`),
   ranking candidates within `distance` by `mwi * max_slope**2` (equivalently
   `sqrt(mwi) * max_slope`, measured from `cleaned`). Within one refractory window,
   a sharp low-amplitude or notched QRS outranks a slightly taller but broad P or T
   wave in the 5–15 Hz band (resolving the `00876 AVF` P wave around `2.90 s` vs the
   notched QRS at `3.08 s`).
4. Step 3b applies `_T_SLOPE_WIDE` (`0.75`) instead of `_T_SLOPE` (`0.5`) solely to
   extreme initial bandpass edge artifacts (`_T_START_WIDTH = 4.0`, triggered only when
   `i == 0 and p < distance and not needed and w_ / w_med > _T_START_WIDTH`), removing
   the start transient near `0.04 s` on `00876 AVF` without disturbing real initial QRS
   candidates such as `12305 III`.

Settings: Baseline commit `ca6a233` vs Stage 4 (`E2d`) and Stage 7, `PTB-XL 1.0.3`
(100 Hz, vote consensus at 150 ms tolerance, `--workers 2`) and `MIT-BIH Arrhythmia
Database` (44 non-paced records at 360 Hz, 100,733 annotated beats, 150 ms tolerance).

#### Full PTB-XL — 21,799 records (Stage 4 only; Stage 7 incomplete)

> [!IMPORTANT]
> Stage 7 full 21,799-record PTB-XL validation was stopped gracefully at `13,500/21,799`
> records with no final output files written. Full-dataset 21,799-record PTB-XL
> totals and low-amplitude FP reduction against `0.5.0` therefore reflect **Stage 4
> (`E2d`) only** and remain **unverified** for Stage 7.

Stage 4 vs Baseline (`0` crashed, `0` skipped, `0` detector refusals; 43.5 min
baseline / 42.8 min Stage 4; 261,588 leads, vote metric):

| Metric | Baseline (`ca6a233`) | Stage 4 (`E2d`) |
|---|---|---|
| TP | 3,207,449 | 3,207,041 |
| FP | 30,189 | 28,012 |
| FN | 15,403 | 15,703 |
| Total errors (`FP + FN`) | 45,592 | 43,715 |
| Sensitivity | 99.52% | 99.51% |
| PPV | 99.07% | 99.13% |
| Records where every lead matches | 13,870 (63.63%) | 13,913 (63.82%) |
| Leads matching (of 261,588) | 246,306 (94.16%) | 246,347 (94.17%) |
| Leads of type "lockout" | 635 (446 records) | 645 (455 records) |
| Records where all leads agree (old count metric) | 12,818 (58.80%) | 12,866 (59.02%) |

Low-amplitude PTB-XL leads in Stage 4 (classed `low amplitude` in either run):
- Baseline (`ca6a233`): FP 19,519, FN 4,069 (23,588 total errors).
- Stage 4 (`E2d`): FP 17,472, FN 4,312 (21,784 total errors, **7.65% reduction**;
  924 leads improved vs 296 leads worsened).
- Showcase reductions (FP/FN vs lead consensus): `00876 AVF` 15/0 → 1/0,
  `21320 II` 18/0 → 2/0, `14916 AVF` 14/0 → 0/0, `18348 AVF` 15/0 → 2/0,
  `15393 AVF` 13/0 → 1/0, `12929 III` 14/1 → 4/1, `00258 AVF` 12/3 → 4/3.
- Compared with an unguarded `2.0 * npki` gate (which caused giant-initial-beat
  lockout regressions), `E2d` recovers `08482 V3` (FN 21 → 0), `17795 V2` (18 → 0),
  `18859 AVR` (14 → 0), `08858 AVR` (14 → 0), `13222 II` (15 → 1), `10599 AVF`
  (16 → 2), `16901 III` (17 → 7), and `00858 V2` (22 → 9).

#### PTB-XL 2,000-record comparison (Stage 4 vs Stage 7)

First 2,000 PTB-XL records (`--limit 2000 --workers 2`, 0 crashed, 24,000 leads):

| Metric | Stage 4 (`E2d`) | Stage 7 |
|---|---|---|
| Total errors (`FP + FN`) | 3,653 | 3,479 |
| FP | 2,359 | 2,217 |
| FN | 1,294 | 1,262 |
| Sensitivity / PPV | 99.56% / 99.20% | 99.57% / 99.25% |
| Records where every lead matches (vote) | 1,310 (65.50%) | 1,325 (66.25%) |
| Low-amplitude failure leads | 400 (337 records) | 376 (312 records) |
| Beats with spread > 50 ms | 1,639 (6.69%) | 1,475 (6.02%) |
| Leads of type "lockout" | 52 (31 records) | 53 (33 records) |
| Records where all leads agree (50 ms) | 1,211 (60.55%) | 1,231 (61.55%) |

Across these 2,000 records vs Stage 4, 98 records improved, 54 worsened, and 1,848
were unchanged; `lockout` leads changed by +1 net (new `(644, AVL)` and
`(671, AVL)`, resolved `(800, AVR)`).

#### MIT-BIH — 44 records, lead MLII (100,733 annotated beats, Stage 7)

| Metric | Baseline (`ca6a233`) | Stage 7 |
|---|---|---|
| TP | 100,397 | 100,397 |
| FP | 465 | 454 |
| FN | 336 | 336 |
| Total errors (`FP + FN`) | 801 | 790 |
| Sensitivity | 99.67% | 99.67% |
| PPV | 99.54% | 99.55% |
| Record 228 | Se 99.85%, FN 3, FP 7 | Se 99.85%, FN 3, FP 8 |

Note: Stage 4 (`E2d`) had scored `TP 100,396, FP 450, FN 337, total errors 787`.
Relative to Stage 4, Stage 7 adds +2 FP on `105` (`35 → 37`) and +1 FP on `228`
(`7 → 8`), while improving `221` (`FN 9 → 7`, `FP 0`); `207` (`FP 222, FN 8`),
`108` (`FP 144, FN 12`), `208` (`FP 3, FN 17`), and `222` (`FP 0, FN 19`) remain
unchanged. Beat placement for Stage 7 (nearest detection within 150 ms): `N`
`2.8 ms` median (`5.6 ms` p95, `0.18%` `>50 ms`), `V` `2.8 ms` median (`38.9 ms`
p95, `2.68%` `>50 ms`), `other` `2.8 ms` median (`5.6 ms` p95, `0.11%` `>50 ms`).

#### Regressions, trade-offs, and fixture status

- Stage 4 gating at `2.0 * npki` traded +300 FN (`15,403 → 15,703`) and +10 `lockout`
  leads (`635 → 645`) on full PTB-XL to cut FP by 2,177 (`21146 AVF` FP 6→12 /
  FN 0→7, `03101 II` FN 3→16, `03550 AVL` FN 3→12, `14799 II` FN 1→8).
- Stage 7 resolves the two remaining failures on `00876 AVF`: `test_ptbxl_00876_avf_no_false_beats`
  now passes at the strict 50 ms tolerance (`tp=9, fp=0, fn=0`) without `xfail`,
  and the full pytest suite passes (`145 passed`). The PR #18 search-back cascade
  fix (`15 FP → 0 FP` at 150 ms) is also covered by
  `test_ptbxl_00876_avf_no_search_back_cascade`.

### Vote metric, v0.3.0 → v0.4.0

| Measure | v0.3.0 | v0.4.0 |
|---|---|---|
| Records where every lead matches the consensus (no FP, no FN) | 13,238 (60.73%) | 13,353 (61.26%) |
| Records where all but at most one lead match | 17,952 (82.35%) | 18,058 (82.84%) |
| Leads matching, overall (of 261,588) | 243,972 (93.27%) | 244,617 (93.51%) |
| Consensus beats | 268,405 | 268,441 |
| Gross sensitivity, all leads | 99.36% (FN 20,505) | 99.41% (FN 19,123) |
| Gross PPV, all leads | 99.09% (FP 29,351) | 99.08% (FP 29,772) |
| Crashes / records with no consensus beat | 0 / 0 | 0 / 0 |

v0.4.0 has 1,382 fewer missed and 421 more extra detections; the extra ones are
mostly on III and aVF.

| Lead | Se (v0.4.0) | PPV (v0.4.0) | Se (v0.3.0) | PPV (v0.3.0) |
|---|---|---|---|---|
| I | 99.66% | 99.32% | 99.61% | 99.32% |
| II | 99.38% | 98.97% | 99.33% | 99.00% |
| III | 98.58% | 97.92% | 98.54% | 97.96% |
| AVR | 99.70% | 99.34% | 99.64% | 99.36% |
| AVL | 99.08% | 97.96% | 99.08% | 97.98% |
| AVF | 98.74% | 97.79% | 98.66% | 97.84% |
| V1 | 99.51% | 99.48% | 99.48% | 99.48% |
| V2 | 99.61% | 99.55% | 99.58% | 99.55% |
| V3 | 99.57% | 99.43% | 99.53% | 99.42% |
| V4 | 99.68% | 99.70% | 99.63% | 99.70% |
| V5 | 99.68% | 99.76% | 99.63% | 99.75% |
| V6 | 99.68% | 99.76% | 99.65% | 99.76% |

**Timing spread** (latest minus earliest detection of a consensus beat across the
leads that found it; one sample is 10 ms):

| Measure | v0.3.0 | v0.4.0 |
|---|---|---|
| Median / 95th percentile / max | 20 / 70 / 300 ms | 20 / 70 / 300 ms |
| Beats with spread > 50 ms | 8.59% | 7.70% |
| Beats with spread > 100 ms | 3.19% | 2.34% |
| Records with at least one beat spread > 50 ms | 4,744 (21.76%) | 4,164 (19.10%) |

### Failure types across all 21,799 records

`validate_ptbxl.py` gives every lead with at least one error (FP or FN against the
consensus) the first type that fits, in this order:

- **lockout**: the lead found half the consensus beats or fewer;
- **edge**: every error is within 250 ms of the start or end of the record;
- **low amplitude**: the lead's QRS is under 0.3 mV peak to peak, or under 25 % of
  the largest lead in the record;
- **T wave**: only extra detections, all 150–500 ms after a consensus beat;
- **extra beat**, **missed beat**, **missed and extra**: the rest.

| Type | Leads (v0.3.0) | Records with such a lead (v0.3.0) | Leads (v0.4.0) | Records (v0.4.0) |
|---|---|---|---|---|
| lockout | 980 (0.37% of leads) | 639 (2.93%) | 909 (0.35% of leads) | 577 (2.65%) |
| edge | 8477 (3.24% of leads) | 4102 (18.82%) | 8504 (3.25% of leads) | 4109 (18.85%) |
| low amplitude | 4759 (1.82% of leads) | 4060 (18.62%) | 4721 (1.80% of leads) | 4011 (18.40%) |
| T wave | 414 (0.16% of leads) | 318 (1.46%) | 389 (0.15% of leads) | 300 (1.38%) |
| extra beat | 604 (0.23% of leads) | 396 (1.82%) | 555 (0.21% of leads) | 380 (1.74%) |
| missed beat | 2036 (0.78% of leads) | 1030 (4.72%) | 1547 (0.59% of leads) | 854 (3.92%) |
| missed and extra | 346 (0.13% of leads) | 251 (1.15%) | 346 (0.13% of leads) | 254 (1.17%) |

Percentages of leads are of 261,588; of records, of 21,799. A record can have
leads of several types.

What the types look like (from plots of randomly drawn leads, v0.3.0):
- **edge** is the most common type. Of its 8,477 leads, 6,296 have only extra
  detections: mostly a ramp or step in the last ~100 ms of the record (e.g. 10399
  III, 05710 V1, 16154 I, 03112 aVR) that is taken for a beat; the rest are QRS
  complexes cut off at the start or end that some leads detect and others do not.
  Whether the ramp is in the raw data or comes from the filters has not been
  checked.
- **low amplitude**: leads with a QRS about the size of the T wave or the noise
  (often III, aVL, aVF); extra and missed beats both occur.
- **missed beat**: mostly PVCs (e.g. 12808 V6, 18879 V6, 12888 V3, 11626 V4);
  v0.4.0 cut this type from 2,036 to 1,547 leads.
- **lockout**: one very large beat or artefact and the lead loses most of its
  beats. The search-back in the threshold loop cut it from 912 to 635 leads (see
  "Since v0.4.0: lockout"); the rest is open (issue #2).

**Landmark only**: records that pass the vote metric (every lead finds every beat)
but fail the old one (some leads mark a point of the beat more than 50 ms from the
others). v0.3.0: 1,051 records (4.82%); v0.4.0: 991 (4.55%). By SCP code:

| Code | All records with the code | Landmark only (v0.3.0) | Landmark only (v0.4.0) |
|---|---|---|---|
| PACE | 294 | 52 | 65 |
| CLBBB | 536 | 118 | 108 |
| CRBBB | 541 | 181 | 174 |
| IVCD | 787 | 33 | 22 |
| WPW | 79 | 3 | 2 |
| PVC | 1143 | 150 | 55 |
| (none of these) |  | 546 | 579 |

PVC records with landmark-only disagreement fell from 150 to 55 with the per-beat
polarity of v0.4.0. Paced records rose from 52 to 65: on some paced beats the
switch now moves a lead between the pacemaker spike and the QRS.

### By rhythm label (records where every lead matches)

| Rhythm | Records | Vote (v0.3.0) | Vote (v0.4.0) | Old metric (v0.4.0) |
|---|---|---|---|---|
| SR | 16748 | 63.66% | 64.18% | 60.01% |
| AFIB | 1514 | 45.18% | 45.31% | 40.36% |
| STACH | 826 | 53.15% | 53.63% | 46.61% |
| SARRH | 772 | 55.70% | 56.61% | 52.46% |
| (none) | 769 | 59.04% | 59.04% | 54.49% |
| SBRAD | 637 | 61.70% | 61.70% | 59.81% |
| PACE | 294 | 25.51% | 30.61% | 8.50% |
| SVARR | 157 | 46.50% | 47.13% | 40.76% |
| BIGU | 82 | 28.05% | 28.05% | 20.73% |
| AFLT | 73 | 30.14% | 28.77% | 24.66% |
| SVTAC | 27 | 48.15% | 44.44% | 37.04% |
| PSVT | 24 | 45.83% | 41.67% | 41.67% |
| TRIGU | 20 | 20.00% | 25.00% | 20.00% |

AFLT, SVTAC and PSVT lost 1 record each in v0.4.0 (small groups).

### Count metric history (old metric)

| Measure | v0.2.1 | + edge rule | + search-back (v0.3.0) | v0.4.0 |
|---|---|---|---|---|
| Records where all leads agree | 11,286 (51.77%) | 11,735 (53.83%) | 12,187 (55.91%) | 12,362 (56.71%) |
| Records where all but at most one lead agree | 16,245 (74.52%) | 16,813 (77.13%) | 17,024 (78.10%) | 17,408 (79.86%) |
| Leads agreeing, overall (of 261,588) | 234,776 (89.75%) | 237,092 (90.64%) | 238,331 (91.11%) | 241,762 (92.42%) |

The v0.3.0 count-metric column was run on the search-back commit; the later
v0.3.0 commits do not change detections. The v0.3.0 vote-metric column was run
on the v0.3.0 release with the v0.4.0 script. The v0.4.0 columns were run on the
detector as of the per-beat polarity commit; later v0.4.0 commits only change the
validation scripts, docs and version number.

### What the failures were in the first run (v0.2.1)

Of the 10,513 records that failed the count metric in v0.2.1: 5,783 had a lead
with extra beats, 4,392 a lead with missed beats, and 1,131 failed only on beat
placement. From plots of failing leads, the main types were record edges (fixed
in v0.3.0), missed small beats (fixed in v0.3.0 by the search-back), low-amplitude
leads, giant ectopic beats (618 records had a lead with half its beats or fewer,
e.g. 00858 V3 found 1 of 24), landmark differences on wide or paced beats (e.g.
05547, which is paced: some leads mark the pacemaker spike, others the QRS about
140 ms later; the v0.3.0 version of this file wrongly called it bundle branch
block), and PVCs.

Regression fixtures from these runs are in `tests/data/` (see the README there).

Reproduce (reads straight from the PhysioNet zip; about 20–30 min with 3–4 worker
processes):

```bash
python examples/validate_ptbxl.py path/to/ptb-xl-1.0.3.zip
```

### PTB-XL records 00001 to 00006 in detail (v0.2)

PTB-XL has no beat-by-beat annotations, so the check is whether all 12 leads of a
record find the same heartbeats. Settings: `detect_r_peaks(x, 100, mains_freq=50)`.

| Record | Beats | Heart rate | Leads agreeing (v0.1) | Leads agreeing (v0.2.1) | Max spread vs lead II |
|---|---|---|---|---|---|
| 00001 | 11 | 64 bpm | 11/12 (aVF: T waves counted) | 12/12 | 20 ms |
| 00002 | 8 | 47 bpm | not run | 12/12 | 30 ms |
| 00003 | 11 | 64 bpm | not run | 12/12 | 20 ms |
| 00004 | 13 | 75 bpm | not run | 12/12 | 30 ms |
| 00005 | 11 | 66 bpm | not run | 12/12 | 10 ms |
| 00006 | 13 | 83 bpm | 11/12 in v0.2.0 (aVL: 2 T waves counted) | 12/12 | 20 ms |
| **Total** | | | | **72/72** | |

At 100 Hz one sample is 10 ms, so a 20–30 ms spread is 2–3 samples. Some of it is
real: different leads see the QRS peak at slightly different times, and on leads where
the QRS points down the beat is placed on the negative deflection.

Bugs found here and fixed (see CHANGELOG.md):
- v0.1, 00001 aVF: tall T waves counted as beats (21 instead of 11).
- v0.1, 00001 III/aVR/V1: beat marked on a small positive bump instead of the negative QRS.
- v0.2.0, 00006 aVL: tall, opposite-sign T waves; one belonged to a beat cut off at the
  start of the recording, before the detector had a reference QRS.

All six records are regression tests in `tests/data/` (CC BY 4.0, see the README there).


## Synthetic signals

`tests/` also checks the detector on synthetic ECG with known beat times:
40–180 bpm, 100–1000 Hz, noise, baseline wander, 50/60 Hz mains, tall T waves,
inverted signals, (v0.3.0) every 4th beat at 35–40% amplitude, and (v0.4.0) wide
inverted PVCs in an upright lead.

## Sources

- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Eng
  Med Biol.* 2001;20(3):45–50. https://doi.org/10.13026/C2F305
- Wagner P, Strodthoff N, Bousseljot R, Samek W, Schaeffter T. PTB-XL, a large
  publicly available electrocardiography dataset (version 1.0.3). PhysioNet
  (2022). https://doi.org/10.13026/kfzx-aw45
- Goldberger AL et al. PhysioBank, PhysioToolkit, and PhysioNet. *Circulation.*
  2000;101(23):e215–e220.
