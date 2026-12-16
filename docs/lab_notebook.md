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

## 4. Results on dev (external test for synthetic-trained models)
| Model | all | contested | final [95% CI] |
|---|---|---|---|
| Public baseline | 50.0 | 52.4 | 51.2 [30, 70] |
| Synthetic-trained HGB, 20 features (v1+v2) | 64.0 | 63.9 | 63.9 [42, 81] |
| Synthetic-trained logistic, 20 features (v1+v2) | 79.9 | 77.5 | 78.7 [58, 94] |
| Dev-only logistic, CV 5×20 | 80.4 | 63.1 | 71.8 [58, 86] (repeat range) |
| Rules, null test first, q = 0.99 (v1+v2) | 73.5 | 65.8 | 69.6 [49, 86] |
| **Rules, physics first, q = 0.99 (v1+v2)** | 86.5 | 91.5 | **89.0 [72, 98]** (optimistic, see pre-registration v1) |

Remaining dev errors of the physics-first rules: three crystal `sample` cases called instrument (au case-009, sto case-070/077) and one unlogged drift on graphene called sample (case-011; 3.4 px ≈ 3σ of the readout error at 0.27 Å/px).
