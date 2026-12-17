# Sample, instrument or beam?

MicHackathon 3 · Challenge 1.10. Given five TEM frames taken 2 s apart, the stage log and the acquisition metadata, decide whether the change between frames comes from the **sample** (only the logged stage moves), the **instrument** (focus or astigmatism step, unlogged drift, a detector defect) or the **beam** (radiolysis or knock-on damage).

**Submission:** `submission/predictions.csv` (60 test cases, columns `case,origin`), made by pre-registered, physics-first rules calibrated only on our own simulated series. `submission/predictions_explained.csv` gives every test case a reason, an artifact kind and an onset frame.

## Results on the 30 labelled dev cases

Official metric = mean of macro-F1 on all cases and on the contested specimens (graphene, apoferritin). 95% stratified bootstrap CIs. **One dev case moves the score by 3-7 points.**

| Method | final [95% CI] |
|---|---|
| Public baseline | 51.2 [30, 70] |
| Our rules, Poisson null test first (before the dose principle) | 69.6 [49, 86] |
| **Our rules, physics first (submitted)** | **89.0 [72, 98]** (optimistic: the dose principle was added after seeing dev errors) |
| Logistic regression trained on 7000 simulated series | 78.7 [58, 94] |
| Claude agent with our tools (Sonnet 5.5, 3 identical runs) | 86.9 [69, 97] |
| Claude agent (Opus 5.5, 3 identical runs) | 84.8 [66, 95] |
| Hybrid rules + agent (pre-registered) | 84.8 [66, 95] (negative result) |

![scoreboard](figures/scoreboard_dev.png)

The rules never see dev labels: every threshold is a quantile of **simulated sample-only series** of the same specimen, made with the TEM-view digital twin. So dev is close to an external test for them, apart from one declared principle added after looking at the dev errors (see `docs/preregistration.md`, v1 amendment). Without it the same rules score 69.6.

## The method: the microscopist's moves

![moves](figures/decision_moves.png)

1. **Material facts** from the challenge README (UiO-66 only occurs as beam damage; Au, Si, SrTiO₃ never do).
2. **Frame of reference.** A hot pixel or a column with different gain stays fixed in detector coordinates while the specimen moves with the stage. We test residual outliers in detector coordinates, so atomic columns that follow the specimen are not flagged (the public baseline flags 669 "hot pixels" on a Si `sample`).
3. **Undo the stage log.** Sub-pixel registration of each frame to the logged move. If a different shift explains the frames much better than the logged one, the drift is not in the log → instrument.
4. **Dose physics** (declared priors, `src/sib/physics_priors.py`): knock-on threshold of graphene ≈ 86 kV (Meyer et al., PRL 2012), radiolysis critical dose scaling as 1/β² (Egerton 2012, 2019), cryo-EM critical dose ≈ 15-20 e⁻/Å² (Grant & Grigorieff, eLife 2015). A beam-sensitive specimen that received at least half its critical dose, or graphene above threshold, is called beam unless an instrument signature appears.
5. **Poisson null test.** After registration, are consecutive frames the same specimen up to shot noise? χ²/pixel with the known counts, plus changes of the power spectrum (Thon rings, anisotropy). Thresholds per specimen from simulated sample-only series (crystals have an aliasing floor that the simulator reproduces).
6. **Otherwise** a change in a beam-resistant specimen, or at a harmless dose, is the instrument; a one-step change versus a dose-proportional trend gives the onset frame and the kind.

![chi2](figures/chi2_per_step.png)

## The Claude agent

`agent/run_agent.py` gives Claude the same measurements as tools (`register_to_stage`, `null_test`, `frame_of_reference_test`, `spectral_summary`, `temporal_model`, `physics_prior`, `literature`, `look` for a PNG panel) and asks for a verdict with confidence, onset frame, artifact kind and rationale. Full traces per case are in `results/agent_traces/`. Reference values are quantiles from simulated series; no dev labels or examples are given.

Honest verdict: **the agent does not beat the rules** (86.9 vs 89.0, nearly identical CIs). Ablations show the physics priors carry it (70.3 without them) and that it almost never needs the images. It disagrees with the rules on 5/30 dev cases and is right on 2 of them; a pre-registered hybrid that defers low-margin cases to the agent scored 84.8, so we did not submit it. Cost: $0.25-0.61 (Sonnet) and $0.67-1.37 (Opus) per 30 cases.

## Not sure, and how many frames

- **Conformal prediction sets** (calibrated on simulated series): at 90% target coverage, dev coverage is 0.90, with 27% of cases "not sure" (two labels) and 86% accuracy on the rest.
- **Frames needed:** with 2, 3 or 4 frames the score drops (89.0 → 67.3 → 58.2 → 63.9 on dev; 67 → 45 on held-out simulated series). Instrument and beam events start at a random step, so early frames often do not contain the change yet. Only dose-critical cases are settled after two frames, by the prior.

![frames](figures/frames_needed.png)

## Reproduce

```powershell
conda env create -f environment.yml; conda activate mic110
git clone https://github.com/Advanced-EM/TEM-view-hackathon-2026 external/TEM-view-hackathon-2026   # kit + data (not redistributed)
git clone https://github.com/Advanced-EM/TEM-view external/TEM-view
git -C external/TEM-view checkout 54f8bba11a448ea0872020695580ede2923d27b8   # = kit TEMVIEW_COMMIT; needs Node.js >= 20
python eval/score_dev.py --baseline                      # kit baseline on dev: 51.2
# digital-twin series (~1 s each). v1 was made with the generator at commit f845723 (default optics),
# v2 with the current generator (thickness/defocus randomised).
git show f845723:sim/generate.py | Out-File -Encoding utf8 sim/generate_v1_f845723.py
python -X utf8 sim/generate_v1_f845723.py --out sim_data/v1 --n 3000 --workers 10 --seed 1000
python -X utf8 sim/generate.py --out sim_data/v2 --n 4000 --workers 8 --seed 200000
python scripts/extract_features.py --set challenge --out results/raw/feat_challenge.csv
python scripts/extract_features.py --set sim_data/v1 --out results/raw/feat_v1.csv
python scripts/extract_features.py --set sim_data/v2 --out results/raw/feat_v2.csv
python scripts/make_predictions.py --sim results/raw/feat_v1.csv --sim results/raw/feat_v2.csv   # submission
python eval/evaluate.py --sim results/raw/feat_v1.csv --sim results/raw/feat_v2.csv --out results/eval_v1v2.json
python eval/scoreboard.py; python eval/conformal.py; python eval/frames_needed.py; python scripts/make_figures.py
```
Frames-needed needs features on the first n frames: `python scripts/extract_features.py --set <set> --out results/raw/feat_<set>_n<n>.csv --n-frames <n>` for n = 2, 3, 4.
```
The agent reads an API key from a file outside the repo (`agent/run_agent.py:client`).

## Documents
- `docs/summary.md`: two-page summary.
- `docs/lab_notebook.md`: decisions, results, dead ends.
- `docs/preregistration.md`: features, models, selection rule and amendments, committed before evaluation.
- `docs/literature.md`: literature review and how it changed decisions.
- `docs/video_script.md`: two-minute video script.

## Limits
- 30 dev cases: CIs of ±15 points. The 89.0 includes one principle chosen after seeing dev errors.
- Crystal `sample` cases with sub-pixel moves remain our main error (3 of the 4 dev errors).
- Two properties of the challenge data are artifacts, not physics: every apoferritin series changes at step 1→2, and frame means equal `counts_per_px` except in detector-defect cases. We masked the first and never used the second.

Code under MIT (our code only). The challenge kit and TEM-view are not redistributed here.
