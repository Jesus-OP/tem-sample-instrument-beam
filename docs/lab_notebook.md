# Lab notebook (public, curated)

Challenge 1.10 "Sample, instrument or beam?" (MicHackathon 3). This is the curated record for the jury: decisions, pre-registration, results and dead ends. Every number comes from a command listed here.

## 1. Harness
- Official metric reproduced: `python eval/score_dev.py --baseline` → public baseline on dev: all 50.0, contested 52.4, **final 51.2**. Stratified bootstrap 95% CI of the final: [30.3, 70.3]. With 30 dev cases one case moves the score by 3-7 points.

## 2. What the simulator taught us (checked with TEM-view itself)
- Frames are 2×2-binned 224-px TEM-view renders at the default field of view per specimen.
- Crystals moved by integer pixels translate exactly; sub-pixel moves of the aliased lattice images cannot be undone by any interpolation (χ²/px 3-160 on dev crystal `sample` cases). The Poisson null test must therefore be calibrated per specimen on synthetic sample-only series.
- Every bio series in the challenge (dev and test, all classes) changes at step 1→2 (high-k power ×2-10, then flat; the change follows the specimen). We exclude that step from bio step statistics (declared nuisance; a real change at exactly that step in bio is invisible to us).
- Dev frame means equal `counts_per_px` to Poisson precision except in the two detector-defect cases (z = 121, 47). This is an artifact of how the data were generated; we keep it **out** of all models (ablation only).
- The stage-log residuals on dev (0.025-0.033 nm per axis for amorphous specimens) match a 0.02 nm error on every absolute reading with the log relative to frame 0.

## 3. Digital-twin training data
`sim/generate.py`: 7000 labelled series (v1: 3000 at TEM-view default thickness/defocus; v2: 4000 with thickness and defocus randomised to match dev frame contrast). Graphene kV is 80 or 200 for every class; metadata ranges are the dev ranges widened; instrument subtypes: focus step, astigmatism step, unlogged drift, detector defect (our own model); beam: beam on between frames.

## 4. Results on dev
Dev has 30 labelled cases (10 per class). Synthetic-trained models never see dev, so for them dev is an external test. **One dev case moves the final score by 3-7 points; every CI below is wide.** All numbers: `python eval/scoreboard.py` (→ `results/scoreboard_dev.csv`), figure `figures/scoreboard_dev.png`.

| Model | all | contested | final [95% CI] |
|---|---|---|---|
| Public baseline (kit) | 50.0 | 52.4 | 51.2 [30, 70] |
| Synthetic-trained gradient boosting, 20 features | 64.0 | 63.9 | 63.9 [42, 81] |
| Synthetic-trained logistic, 20 features | 79.9 | 77.5 | 78.7 [58, 94] |
| Dev-only logistic, repeated CV 5×20 | 80.4 | 63.1 | 71.8 [58, 86] (repeat range) |
| Rules, null test first, q = 0.99 (**before the dose principle**) | 73.5 | 65.8 | **69.6** [49, 86] |
| **Rules, physics first, q = 0.99 (submitted)** | 86.5 | 91.5 | **89.0** [72, 98] |
| Claude agent, prompt v0 (blind), Sonnet 5.5 | 72.6 | 71.9 | 72.2 [52, 88] |
| Claude agent, prompt v1 (+ dose principle), Sonnet 5.5, 3 runs identical | 82.2 | 91.5 | 86.9 [69, 97] |
| Claude agent, prompt v1, Opus 5.5, 3 runs identical | 78.0 | 91.5 | 84.8 [66, 95] |
| Hybrid rules + Opus agent (pre-registered v2) | 78.0 | 91.5 | 84.8 [66, 95] |

**How to read the 89.0.** The physics-first rules and the agent prompt v1 add one declared principle (a beam-sensitive specimen that received at least half its critical dose, or graphene above the knock-on threshold, is called `beam` unless an instrument signature is found). It was added **after seeing the dev errors** of the null-test-first rules (pre-registration v1 amendment). So 89.0 is optimistic; the same rules without the principle score **69.6** (78.9 when calibrated on v1 synthetic only). The principle itself comes from the literature (cryo-EM critical dose ~15-20 e⁻/Å², graphene knock-on threshold ~86 kV; see `docs/literature.md`), not from fitting; its thresholds are not tuned on dev.

Remaining dev errors of the submitted rules: three crystal `sample` cases called instrument (au case-009, sto case-070/077: sub-pixel registration of aliased lattices leaves a χ² floor that varies more than our synthetic calibration) and one unlogged drift on graphene called sample (case-011; 3.4 px ≈ 3σ of the stage readout error at 0.27 Å/px).

## 5. Claude agent (`agent/`)
- Manual tool-use loop on the Messages API, adaptive thinking, effort medium, prompt caching, a strict `submit_verdict` tool (label, confidence, onset frame, artifact kind, rationale), server-side refusal fallback. Tools wrap the same features as the rules: get_metadata, register_to_stage, null_test, frame_of_reference_test, spectral_summary, temporal_model, physics_prior, literature, look (PNG panel for vision). Reference numbers given to the agent are per-specimen quantiles of synthetic sample-only series (`agent/reference_stats.json`); no dev labels, no few-shot examples. Full JSON traces per case in `results/agent_traces/`.
- Ablations (Sonnet v1, 1 run each, dev final): full 86.9; no `look` 86.9; no literature 84.8; **no physics priors 70.3**. The agent almost never asks to look at the images; the priors carry the beam class.
- Agreement with the rules on dev 25/30. Agent right where rules wrong: case-011 (drift), case-077 (sto). Rules right where agent wrong: case-004, case-014, case-076.
- Cost: Sonnet $0.25-0.61 per 30 dev cases; Opus $0.67-1.37 per 30 dev cases; Opus on the 60 test cases ×3: $5.63. Opus is not better than Sonnet here (one case worse, within noise).
- On test, the Opus majority agrees with the submitted rules on 56/60 cases (`submission/alt_predictions_agent_opus.csv`; not the submission).
- **Verdict: the agent does not beat the rules on dev (86.9 vs 89.0, CIs overlapping almost entirely).** Its value is an explanation in words per case and a second opinion that disagrees on 5/30 cases.
- `agent/literature_cache.json` is seeded from `docs/literature.md`; the Valency refresh is pending.

## 6. Hybrid rules + agent (pre-registered, negative)
Rule committed and pushed (027ce57) before evaluation: if the rules' margin (minimum |log ratio| of any statistic to its threshold) is below log 1.5, use the Opus majority of 3. On dev it defers 24/30 cases and scores 84.8 (= agent alone) vs 89.0 for the rules; τ = log 1.25 → 83.1, log 2 → 84.8. The margin does not separate the rules' errors from their correct calls. Under the selection rule the rules stay the candidate. A useful deferral signal would need calibration on synthetic; not pursued to avoid tuning on dev.

## 7. Honest "not sure": conformal prediction sets
Split-conformal on synthetic (train ½ / calibrate ¼ / held-out ¼) with the synthetic-trained logistic (`python eval/conformal.py` → `results/conformal.json`). At α = 0.1: synthetic held-out coverage 0.895 (mean set size 1.22); **dev coverage 0.900, set size 1.27, 27% of cases "not sure" (more than one label), accuracy 0.86 when the set is a single label.** α = 0.05: dev 0.933 / 1.50 / 43%. α = 0.2: dev 0.767 / 1.00. Coverage transfers from synthetic to dev within the ±0.06 resolution of 30 cases.

## 8. How many frames does a decision need?
Features re-extracted on the first n frames, rules recalibrated per n on synthetic (`python eval/frames_needed.py` → `results/frames_needed.csv`, `figures/frames_needed.png`).

| frames (dose saved) | rules physics-first, dev | logistic, dev | rules physics-first, synthetic | logistic, synthetic |
|---|---|---|---|---|
| 2 (75%) | 63.9 [54, 73] | 52.1 | 45.2 | 46.9 |
| 3 (50%) | 58.2 [44, 70] | 43.0 | 52.8 | 53.2 |
| 4 (25%) | 67.3 [49, 84] | 72.0 | 60.1 | 64.6 |
| 5 (0%) | 89.0 [73, 98] | 78.7 | 67.2 | 71.8 |

**There is no early decision to be had on this data, except where the physics prior decides.** Instrument and beam events start at a random step; with n frames a later change does not exist yet (instrument accuracy on synthetic 0.24 at 2 frames, 0.80 at 5). Two frames already settle the dose-critical cases (beam accuracy 1.00 on dev at n = 2), because the prior uses the planned dose. Caveat: the prior uses the planned 5-frame dose, as a microscope that knows its exposure plan would. A sequential test (SPRT) cannot beat the arrival time of the event, so we did not build it.

## 9. Dead ends (time-boxed)
- Overlap-restricted spectra to remove crystal false alarms: no gain on dev.
- Gradient boosting on synthetic: overfits the simulator (63.9 on dev vs 78.7 for logistic on the same features).
- Hybrid deferral on the raw rules margin (section 6).
- Frame-mean vs `counts_per_px` separates the two dev detector-defect cases perfectly, but it is a data-generation artifact; kept out of every model (ablation only).

## 10. Feature ablations (synthetic-trained models, dev final)
`python eval/evaluate.py --sim results/raw/feat_v1.csv --sim results/raw/feat_v2.csv --out results/eval_v1v2.json`

| features | logistic | gradient boosting |
|---|---|---|
| all 20 | 78.7 | 63.9 |
| without dose priors (knock-on p, radiolysis q, dose rate) | 78.7 | 63.9 |
| without detector test | 78.0 | 70.1 |
| without spectral features | 58.6 | 71.7 |
| without registration / χ² | 68.0 | 54.3 |

Removing the dose priors changes nothing: the synthetic-trained models give them no weight, because our generator turns the beam on at any dose, so on synthetic data dose does not predict damage. The dose physics enters only through the rules and the agent prompt (declared). Registration/χ² and spectral features carry the image evidence for the logistic. Gradient boosting moves by ±8 points between ablations: it is unstable on the domain gap, so we draw no conclusion from it.
