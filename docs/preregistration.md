# Pre-registration (v0, 17 Dec 2026, ~01:00 Madrid)

Committed before the final model selection. Later deviations are logged in `docs/lab_notebook.md` as deviations.

## Data roles
- **Synthetic series** (`sim/generate.py`, TEM-view at the pinned commit, seeds in each manifest): training and threshold calibration.
- **Dev (30 labelled cases):** external test of synthetic-trained models, and the only labelled data for the dev-CV models (repeated stratified 5-fold, 20 repeats, plus leave-one-out).
- **Test (60 cases):** prediction only. Never used to fit, tune, select or normalise anything; no pseudo-labels; no test-time adaptation. Per-series computations only.

## Features (fixed list, `src/sib/models.py:MAIN`, 20 features)
Image evidence (13): `reg_res_max_z, reg_far_gain_max, chi_cons_max, chi_cons_med, chi_trim_max, chi_zero_slope, spec_chg_max, spec_aniso_chg_max, spec_hk_drop, spec_peak_drop, det_hot_max, det_col_persist, tmp_spike_gap`.
Declared priors and metadata (7): `pri_knockon_p, pri_radiolysis_q, pri_beam_resistant, pri_is_bio, pri_is_gr, pri_log_counts, pri_log_dose_rate`.
Excluded from all candidates: `det_mean_excess_z` (frame mean vs `counts_per_px`: a property of the data generation, ablation only).
Declared nuisance: bio step 1→2 excluded from step statistics (present in every bio series of every class).

## Model families and grid
1. **Rules** (`src/sib/rules.py`): thresholds = q-quantile of synthetic sample-only series per specimen; q ∈ {0.95, 0.99, 0.995}.
2. **Synthetic-trained classifier**: HistGradientBoosting (max_iter 300, lr 0.05, 15 leaves, min leaf 20, L2 1.0) and logistic regression (C = 1), on MAIN; trained on all synthetic sets available at selection time.
3. **Dev-CV logistic** on MAIN (C = 1).
4. **Stacker**: logistic (C = 0.3) on the synthetic classifier's log-probabilities + `pri_knockon_p`, `pri_radiolysis_q`, fitted on dev (evaluated in dev CV).
The README material facts (mof only beam; au/si/sto never beam) are applied to all probabilistic models.

## Selection rule
Metric: official final score (mean of macro-F1 all and contested). For synthetic-trained models and rules: the dev score (external test). For dev-fitted models: the mean over 20 repeats of 5-fold CV. Because dev CIs are ±15-20 points, a more complex candidate replaces a simpler one only if its point estimate is ≥ 3 points higher; ties go to the more explainable model (rules > synthetic classifier > stacker > dev-CV logistic).

## Single final candidate rule
The final submission is produced by the selected candidate retrained on its full training data (synthetic sets, plus all 30 dev cases if it is dev-fitted), with seed 0. No change after seeing any test prediction, except fixing crashes or format errors (logged).

## Ablations reported regardless of outcome
No priors (image only), no detector test, no spectral features, no registration/χ², plus `det_mean_excess_z`. Frames-needed curve (2-5 frames). Agent vs classifier.
