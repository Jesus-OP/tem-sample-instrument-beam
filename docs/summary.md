# Sample, instrument or beam? Physics-first change attribution in TEM series, with a digital twin and a Claude agent

MicHackathon 3 · Challenge 1.10 · Repository: https://github.com/Jesus-OP/tem-sample-instrument-beam

## Problem
Each case is five 112×112 TEM frames (Poisson counts, 2 s apart), the logged stage position and the acquisition metadata (specimen, kV, pixel size, dose rate, counts per pixel). The task is to say whether what changes between frames is the **sample** (only the logged stage moves), the **instrument** (focus or astigmatism step, drift missing from the stage log, a detector defect) or the **beam** (radiolysis or knock-on damage). Score: mean of macro-F1 on all 60 test cases and on the contested specimens (graphene and apoferritin, which occur in all three classes). Only 30 labelled dev cases exist.

## Approach
**1. Physics features, the way a microscopist checks a series.**
- *Undo the stage log:* sub-pixel registration of every frame pair, searched around the logged move. When another shift explains the frames much better than the logged one, the drift is not in the log.
- *Poisson null test:* after registration, χ²/pixel of the overlap computed with the known counts. A specimen that only moved gives χ² ≈ 1 on amorphous specimens. On graphene, an instrument case jumps from about 1 to about 40 at the step where the optics changed (figure `chi2_per_step.png`).
- *Spectral changes:* moving Thon-ring zeros and angular anisotropy (focus and astigmatism), and loss of high-frequency power (damage).
- *Frame of reference:* hot pixels and gain columns stay fixed in detector coordinates while the specimen moves. Testing outliers in detector coordinates fixes the public baseline's main failure (atomic columns flagged as hot pixels).
- *Temporal shape:* a one-step change (a knob turned) against a trend that keeps going with dose. This gives the onset frame and the artifact kind for every case.

**2. Declared physics priors** (`src/sib/physics_priors.py`, every constant cited): graphene knock-on threshold ≈ 86 kV (Meyer et al. 2012), radiolysis critical dose scaling as 1/β² (Egerton 2012, 2019), cryo-EM critical dose ≈ 15-20 e⁻/Å² (Grant & Grigorieff 2015), and the material facts in the challenge README.

**3. Digital twin.** We generated 7000 labelled series with TEM-view, the public simulator behind the data (two sets; the second randomises thickness and defocus to match dev contrast). Generation used dev metadata ranges widened and stage moves resampled from the 90 public logs, with our own detector-defect model. We never searched for seeds or tried to reproduce test series. The simulator taught us three things we then relied on. Sub-pixel moves of aliased crystal lattices leave a χ² floor of 3-160 that no interpolation removes. The stage log is relative to frame 0 with a 0.02 nm readout error. And every apoferritin series in the challenge changes at step 1→2 in every class, which we masked as a nuisance.

**4. Rules calibrated only on simulation.** Each threshold is the 99% quantile of simulated *sample-only* series of the same specimen, so no dev label enters the rules. Order of checks: material facts → detector frame of reference → unlogged drift → dose physics → null test → otherwise instrument. Every prediction carries its reason.

## Results (dev, 30 cases; 95% stratified bootstrap CIs; one case moves the score 3-7 points)
| Method | final |
|---|---|
| Public baseline | 51.2 [30, 70] |
| Rules, null test first (before the dose principle) | 69.6 [49, 86] |
| **Rules, physics first (submitted)** | **89.0 [72, 98]** |
| Logistic regression trained on simulation only | 78.7 [58, 94] |
| Claude agent with the same tools, Sonnet 5.5 / Opus 5.5 | 86.9 [69, 97] / 84.8 [66, 95] |
| Pre-registered hybrid (low-margin rule calls deferred to the agent) | 84.8 [66, 95] |

**Disclosure.** The dose principle (call beam when a beam-sensitive specimen received ≥ ½ its critical dose, or graphene is above threshold, unless an instrument signature appears) comes from the literature, but we added it **after** seeing the dev errors of the null-test-first rules. The 89.0 is therefore optimistic; 69.6 is the blind figure. Our selection rule, the amendments and the hybrid rule were committed before evaluation (`docs/preregistration.md`). Remaining dev errors: three crystal `sample` cases called instrument, and one unlogged graphene drift of 3 σ called sample.

**Why the dose principle is needed.** At these counts, a null test cannot prove that a damaging dose did nothing: apoferritin beam cases look almost static frame to frame. Classifiers trained on simulation give zero weight to the dose features (removing them changes nothing, 78.7 → 78.7), because our generator produced damage at every dose. So the physics has to be imposed, not learned.

## Claude agent (Anthropic prize track)
Claude (manual tool-use loop, adaptive thinking, strict verdict tool) calls the same measurements as tools, and can also look at a PNG panel or consult a literature cache. It returns label, confidence, onset, kind and rationale. Full traces are saved for every case. It scores 86.9 (Sonnet, 3 identical runs) against 89.0 for the rules, so **it does not beat them**. Ablations: without priors 70.3, without images 86.9, without literature 84.8. The agent reasons mostly from the priors and the numbers and almost never asks for the image. It disagrees with the rules on 5/30 dev cases and is right on 2 of them. Our pre-registered deferral rule could not exploit this (84.8, a negative result). On test, the Opus agent agrees with the submitted rules on 56/60 cases. Cost: $0.25-1.37 per 30 cases.

## Honest uncertainty and early stopping
- **Conformal sets** calibrated on simulation keep their coverage on dev: at a 90% target, coverage is 0.90, 27% of cases get two labels ("not sure"), and accuracy is 0.86 on the rest.
- **Frames needed:** using only the first 2/3/4 frames gives 63.9/58.2/67.3 on dev, and 45/53/60 on held-out simulation, against 89.0/67 with all 5. Events start at a random step, so early frames often have not seen the change yet. Only dose-critical cases are settled after two frames, by the prior. For autonomous microscopy, this means a dose-aware prior can stop irradiating sensitive specimens early, while other cases need the full series.

## Limits and next steps
The 30 dev cases give ±15-point CIs, and one principle was chosen after seeing dev. Crystal registration at sub-pixel moves needs a lattice-aware model. The deferral signal for the agent should be calibrated on simulation. Two challenge-data artifacts are documented for the organizers: the apoferritin step 1→2 change, and frame means equal to `counts_per_px` except in detector-defect cases (never used).
