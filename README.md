# Sample, instrument or beam?

MicHackathon 3 · Challenge 1.10. Five TEM frames taken 2 s apart, the stage log and the acquisition metadata. Is the change between frames the **sample** (only the logged stage moves), the **instrument** (focus or astigmatism step, unlogged drift, detector defect) or the **beam** (radiolysis, knock-on)?

**Submission:** `submission/predictions.csv` (60 test cases). It comes from pre-registered, physics-first rules calibrated only on simulated series. `submission/predictions_explained.csv` gives every test case a reason, an artifact kind and an onset frame.

## Main finding: the beam class is set by the dose, not by what the image shows

At these signal-to-noise levels, frames do not reveal whether a damaging dose did anything. We tested this in three ways:
- **Image evidence alone tops out near 80.** Every model trained only on simulated images, without a dose prior, scores at most 82 on dev (best: a distilled CNN).
- **The simulator puts the boundary somewhere else.** We regenerated training data with TEM-view's own damage physics and labelled a series `beam` when its damage was detectable at 5σ. For apoferritin, that boundary falls at ~0.45 e⁻/Å²/s. The challenge labels call 0.9 "not beam" and 1.5 "beam".
- **The labels follow the literature.** They match the cryo-EM critical-dose convention (dose ≥ Dc/2, Dc ≈ 20 e⁻/Å² for cold proteins; Grant & Grigorieff 2015) and the graphene knock-on threshold (~86 kV; Meyer et al. 2012).

![dose boundary](figures/dose_boundary.png)

Rules that combine simulator-calibrated image tests with this literature prior score **89.0** on dev. The score is the same for every critical dose in the literature range (15-20 e⁻/Å²) and for knock-on thresholds of 82-94 kV (`results/sensitivity.csv`), so it does not depend on a finely tuned constant. Caveat: we added the dose principle after seeing the dev errors of the image-only rules (69.6). We disclose this everywhere.

## Results on the 30 labelled dev cases

Official metric: the mean of macro-F1 on all cases and on the contested specimens (graphene and apoferritin). Brackets are 95% stratified bootstrap CIs. **One dev case moves the score by 3-7 points.**

| Method | Dose prior | final [95% CI] |
|---|---|---|
| Public baseline | no | 51.2 [30, 70] |
| Rules, Poisson null test first | no | 69.6 [49, 86] |
| Logistic regression, trained on 7000 simulated series | no | 78.7 [58, 94] |
| Student CNN distilled from a physics-feature teacher (simulated data only) | no | **82.1** [62, 98] |
| **Rules, physics first (submitted)** | yes* | **89.0** [72, 98] |
| Claude agent with our tools (Sonnet 5.5, 3 runs) | yes* | 86.9 [69, 97] |
| Claude agent + digital-twin experiments (3 runs) | yes* | 86.9 [69, 97] |
| Hybrid rules + agent (pre-registered) | yes* | 84.8 [66, 95] |
| Student CNN + dose principle (post-hoc, not a candidate) | yes** | 98.3 [95, 100] |

\* principle added after seeing the dev errors. \*\* combination chosen after seeing dev errors.

![scoreboard](figures/scoreboard_dev.png)

## The method: the microscopist's moves

![moves](figures/decision_moves.png)

1. **Material facts** from the challenge README: UiO-66 only occurs as beam damage; Au, Si and SrTiO₃ never do.
2. **Frame of reference.** Hot pixels and gain columns stay fixed in detector coordinates while the specimen moves with the stage. The public baseline counts atomic columns as hot pixels (669 on one Si `sample`). Testing in detector coordinates avoids that.
3. **Undo the stage log.** We register each frame to the logged move with sub-pixel precision. If a different shift explains the frames much better, the drift is not in the log.
4. **Dose physics** (declared priors, `src/sib/physics_priors.py`; constants from the literature and from TEM-view's public source).
5. **Poisson null test.** After registration, are consecutive frames the same specimen up to shot noise? We check χ²/pixel and changes in the power spectrum (Thon rings, anisotropy). Thresholds come from simulated sample-only series of the same specimen.
6. **Otherwise: instrument.** A change in a beam-resistant specimen, or at a harmless dose, is an instrument change. Whether it is one step or a trend gives the onset frame and the kind.

![chi2](figures/chi2_per_step.png)

## Digital twin and distillation
- **7000 simulated series (v1, v2)** from TEM-view, the public simulator behind the data, plus our own detector-defect model, metadata ranges taken from the 90 public cases, and thickness and defocus randomised. We never searched for seeds or reproduced test series.
- **v3 (3540 + 3537 series).** The beam is on in every class, and the label `beam` comes from the simulator's own dose-dependent damage, using a 5σ detectability rule fixed in advance. A classifier trained on v3 learns dose (standardised weight 2.4, against 0.05 on v1+v2), but it learns the simulator's boundary, not the labels' (figure above).
- **Teacher-student (P3b).** A logistic teacher on the physics features soft-labels a new pool of v3 series. A small CNN student learns from those labels, using registered stacks (Poisson z-maps of consecutive differences) plus the prior scalars. The student scores 82.1 (median single seed 81.9, range 67.5-87.8). That beats its teacher (71.7) and the same CNN trained on the simulator's true labels (66.7). It gets all six dev crystal `sample` cases right, which are exactly the failures of the scalar χ² rules. The 60 test series were never used, not even unlabelled.

## The Claude agent (`agent/`)
Claude gets the same measurements as tools (`register_to_stage`, `null_test`, `frame_of_reference_test`, `spectral_summary`, `temporal_model`, `physics_prior`, `literature`, `look`). It returns a label, confidence, onset frame, artifact kind and rationale. Full traces are in `results/agent_traces/`.
- **It does not beat the rules** (86.9 vs 89.0). Without the priors it scores 70.3; without images, 86.9. It reasons from the physics and the numbers.
- **Digital-twin experiments (P4b).** With `simulate_hypothesis`, Claude proposes a cause, onset and magnitude, simulates the series in TEM-view with the case's metadata and stage log, and compares. This gave 84.8 / 86.9 / 88.8 over three runs: no gain. Picking the hypothesis whose simulation matched best would be right only 49% of the time. Real series contain differences the twin lacks, so hypotheses that add a change always fit better. A calibrated likelihood would need ~10× more simulations.
- **Its confidence is an honest "not sure".** AUROC of confidence for correctness is 0.66-0.84 across runs. With confidence ≥ 0.8 it is right 88-100% of the time (`results/agent_confidence.csv`).
- Cost: $0.25-0.82 per 30 cases (Sonnet), $0.67-1.37 (Opus).

## Honest uncertainty and early stopping
- **Conformal sets** calibrated on simulation keep 90% coverage on dev. 27% of cases get two labels ("not sure"), and accuracy on the remaining single-label cases is 86%.
- **Frames needed.** With 2/3/4 frames the dev scores are 63.9/58.2/67.3 (89.0 with 5). Changes start at a random step, so only the dose-critical cases can stop early, decided by the prior.

![frames](figures/frames_needed.png)

## Reproduce

```powershell
conda env create -f environment.yml; conda activate mic110
git clone https://github.com/Advanced-EM/TEM-view-hackathon-2026 external/TEM-view-hackathon-2026   # kit + data (not redistributed)
git clone https://github.com/Advanced-EM/TEM-view external/TEM-view
git -C external/TEM-view checkout 54f8bba11a448ea0872020695580ede2923d27b8   # = kit TEMVIEW_COMMIT; needs Node.js >= 20
python -m pytest tests -q                                # registration and null-test unit tests
python eval/score_dev.py --baseline                      # kit baseline on dev: 51.2
# simulated series (~1 s each). v1: generator at commit f845723 (default optics); v2/v3: current generator.
git show f845723:sim/generate.py | Out-File -Encoding utf8 sim/generate_v1_f845723.py
python -X utf8 sim/generate_v1_f845723.py --out sim_data/v1 --n 3000 --workers 10 --seed 1000
python -X utf8 sim/generate.py --out sim_data/v2 --n 4000 --workers 8 --seed 200000
python -X utf8 sim/generate.py --out sim_data/v3 --n 4000 --workers 10 --seed 400000 --version v3
python -X utf8 sim/generate.py --out sim_data/v3pool --n 4000 --workers 8 --seed 600000 --version v3
foreach ($s in "v1","v2","v3","v3pool") { python scripts/extract_features.py --set sim_data/$s --out results/raw/feat_$s.csv }
python scripts/extract_features.py --set challenge --out results/raw/feat_challenge.csv
python scripts/make_predictions.py --sim results/raw/feat_v1.csv --sim results/raw/feat_v2.csv   # the submission
python eval/evaluate.py --sim results/raw/feat_v1.csv --sim results/raw/feat_v2.csv --out results/eval_v1v2.json
python eval/v3_eval.py; python eval/sensitivity.py
python scripts/make_stacks.py --feat results/raw/feat_challenge.csv --dev --out results/raw/stack_dev.npz
python scripts/make_stacks.py --feat results/raw/feat_v3pool.csv --series sim_data/v3pool/series --out results/raw/stack_v3pool.npz
python eval/teacher_student.py --teacher-sets v3 --pool v3pool --epochs 25 --extra-seeds 7
python eval/scoreboard.py; python eval/conformal.py; python eval/frames_needed.py; python scripts/make_figures.py
```
The frames-needed analysis needs features on the first n frames: `python scripts/extract_features.py --set <set> --out results/raw/feat_<set>_n<n>.csv --n-frames <n>` for n = 2, 3, 4. Agent runs: `python -X utf8 agent/run_agent.py --split dev --model claude-sonnet-5-5 --prompt v1` (add `--prompt v2sim --sim` for the digital-twin agent). The agent reads the API key from a file outside the repo.

## Documents
- `docs/summary.md`: two-page summary.
- `docs/lab_notebook.md`: decisions, results, dead ends.
- `docs/preregistration.md`: features, models, selection rule and amendments, committed before evaluation.
- `docs/literature.md`: literature review.
- `docs/video_script.md`: two-minute video script.
- `docs/issues_to_organizers.md`: two data-generation artifacts, filed as [issue 1](https://github.com/Advanced-EM/TEM-view-hackathon-2026/issues/1) and [issue 2](https://github.com/Advanced-EM/TEM-view-hackathon-2026/issues/2).

## Limits
- With 30 dev cases the CIs are ±15 points. The submitted 89.0 includes a principle adopted after seeing dev errors. Several later configurations score higher (92-98), but they were chosen after seeing dev, so we report them and do not submit them.
- The submitted rules still call crystal `sample` cases with sub-pixel moves "instrument" (3 of their 4 dev errors). The distilled CNN fixes these, but it was not pre-registered.
- Per-case uncertainty: `submission/predictions_explained.csv` has a pre-registered `not_sure` flag (conformal set or agent disagreement). On dev it is only weakly informative: it flags 12/30 and catches 2 of the 4 rule errors.
- Two properties of the challenge data are generation artifacts: every apoferritin series changes at step 1→2, and a simple per-frame statistic leaks one instrument subtype (details shared only privately with the organizers). We masked the first and never used the second.

Code under MIT (our code only). The challenge kit and TEM-view are not redistributed.
