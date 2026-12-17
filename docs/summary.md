# Sample, instrument or beam? Physics decides what the images cannot

MicHackathon 3 · Challenge 1.10 · https://github.com/Jesus-OP/tem-sample-instrument-beam

**Task.** Each case has five 112×112 TEM frames (Poisson counts, 2 s apart), the stage log and the metadata. The question is whether the change between frames comes from the **sample** (only the logged stage moves), the **instrument** (focus or astigmatism step, unlogged drift, detector defect) or the **beam** (radiolysis, knock-on). The score is the mean of macro-F1 on all 60 test cases and on the contested specimens (graphene and apoferritin, which occur in all classes). Only 30 labelled dev cases exist, so one case moves the score by 3-7 points.

## Main finding
**At these signal-to-noise levels, the beam class is set by a dose convention, not by anything visible in the frames.**
1. No model trained only on images (with no dose prior) exceeds ~82 on dev.
2. We regenerated training data (v3) in which a series is labelled `beam` when TEM-view's own damage model produces damage detectable at 5σ. This rule was fixed in advance from the noise statistics. A classifier trained this way does learn dose (standardised weight 2.4, against 0.05 before), but it places the apoferritin boundary at ~0.45 e⁻/Å²/s. The challenge labels call 0.9 "not beam" and 1.5 "beam".
3. The labels follow the literature instead: cryo-EM critical dose (beam once the dose reaches Dc/2, with Dc ≈ 15-20 e⁻/Å² for cold proteins; Grant & Grigorieff 2015) and the graphene knock-on threshold (~86 kV; Meyer et al. 2012).

Rules combining simulator-calibrated image tests with this prior score **89.0** on dev, against 51.2 for the public baseline. The score is identical for every critical dose in the literature range and for knock-on thresholds from 82 to 94 kV. **Disclosure:** we adopted the principle after seeing the dev errors of the image-only rules, which score 69.6. The pre-registration and every amendment were committed before evaluation.

## Method: the microscopist's moves (each prediction carries its reason)
1. Material facts from the challenge README.
2. **Frame of reference.** Defects that stay fixed in detector coordinates while the specimen moves are detector defects. This fixes the public baseline's atoms-as-hot-pixels failure.
3. **Undo the stage log** with sub-pixel registration. If another shift fits much better, there is drift the log does not show.
4. **Dose physics** as declared priors: knock-on logistic in kV, and D/Dc with Dc ∝ β² (Egerton), using constants from the literature and from TEM-view's public source.
5. **Poisson null test.** χ²/pixel of registered consecutive frames, using the known counts, plus changes in the power spectrum (Thon rings, astigmatism). Thresholds are 99% quantiles of *simulated sample-only* series of the same specimen, so no dev label enters the rules.
6. Otherwise the change is an instrument change. A one-step change versus a trend gives the onset frame and the kind.

**Digital twin.** We generated about 14,000 labelled series (3000 + 4000 + 3540 + 3537) with TEM-view, the public simulator behind the data. They cover dev metadata ranges widened, stage moves resampled from the 90 public logs, randomised thickness and defocus, our own detector-defect model and, in v3, dose-dependent damage. We never searched for seeds or tried to match test series. The simulator taught us three things. Aliased crystal lattices leave a sub-pixel χ² floor of 3-160. The stage log is relative to frame 0 with a 0.02 nm readout error. And every apoferritin series in the challenge changes at frame 1→2 in every class, which we filed as issue 1 to the organizers.

## Results (dev, 95% bootstrap CIs)
| Method | final |
|---|---|
| Public baseline | 51.2 [30, 70] |
| Rules, null test first (no dose prior) | 69.6 [49, 86] |
| Logistic on 20 physics features, trained on simulation | 78.7 [58, 94] |
| Student CNN distilled from a physics-feature teacher (simulation only) | 82.1 [62, 98] |
| **Rules, physics first (submitted)** | **89.0 [72, 98]** |
| Claude agent with the same tools (Sonnet 5.5 / Opus 5.5) | 86.9 / 84.8 |
| Claude agent + digital-twin experiments | 86.9 (runs: 84.8, 86.9, 88.8) |
| Pre-registered hybrid (low-margin rule calls deferred to the agent) | 84.8 (negative) |

**Distillation (P3b).** A logistic teacher on the physics features soft-labels 3537 new simulated series. A small CNN student learns from them, using registered stacks (Poisson z-maps of consecutive differences) plus the prior scalars. The student reaches 82.1 (median single seed 81.9 over 10 seeds; range 67.5-87.8). It beats its teacher (71.7) and the same CNN trained on the simulator's own labels (66.7). It gets all six dev crystal `sample` cases right; the rules' scalar χ² misses three of them. Its remaining errors are exactly the three apoferritin dose-boundary cases from the main finding. Adding the dose principle afterwards gives 98.3, but that combination was chosen after seeing dev, so it is reported and not submitted. No test series was used in any training, not even unlabelled.

## Claude agent (Anthropic track)
Claude runs a tool-use loop with adaptive thinking and a strict verdict tool (label, confidence, onset, kind, rationale). It calls the same measurements as tools, can look at a PNG panel, and keeps full traces per case. It scores 86.9, so **it does not beat the rules**. Ablations: without the priors 70.3; without images 86.9; without literature 84.8.

We also gave it a digital-twin tool (P4b). Claude proposes a cause, onset and magnitude, simulates the series in TEM-view with the case's metadata and stage log, and compares the per-step statistics. This did not help (86.8 on average). Choosing the hypothesis whose simulation matched best would be right in only 49% of cases, because real series contain differences the twin lacks, so any added change fits better than "nothing changed". A calibrated likelihood would need ~10× more simulations per case.

What the agent does provide is an explanation in words for each case and **a confidence that works as an honest "not sure"**: AUROC 0.66-0.84 for correctness, and 88-100% accuracy when its confidence is at least 0.8. On test, the Opus agent agrees with the submitted rules on 56 of 60 cases. Cost: $0.25-1.37 per 30 cases.

## Honest uncertainty and early stopping
- **Conformal sets** calibrated on simulation keep 0.90 coverage on dev at a 90% target. 27% of cases get two labels; accuracy on the rest is 0.86.
- **Frames needed.** With 2/3/4 frames the dev scores are 63.9/58.2/67.3 (5 frames: 89.0). Events start at a random step, so only dose-critical cases can stop early, and the prior decides those.

## Limits
- 30 dev cases give CIs of ±15 points.
- One principle was adopted after seeing dev. Higher post-hoc configurations (92-98) are reported but not submitted.
- The submitted rules still miss crystal `sample` cases with sub-pixel moves; the student fixes these.
- Two data-generation artifacts were filed with the organizers: the apoferritin step at frame 1→2, and a possible label leak through a simple per-frame statistic (details only shared privately). We never used the second. We never used the second.
