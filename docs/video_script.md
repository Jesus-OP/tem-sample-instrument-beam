# Video script (~2 min, ~290 words of narration)

**Final material:** slides `docs/video/slides.pdf` (8 slides; `slides.html` has the animated slide 1), timed narration `docs/video/narration.md` (this table is the planning version), animation `figures/series_animation.mp4` / `.gif` (our own simulated series, one per class). Rebuild: `python scripts/make_video_assets.py; python scripts/make_figures.py; python scripts/make_slides.py`.

| Time | On screen | Narration |
|---|---|---|
| 0:00-0:12 | Five apoferritin frames looping; title "Sample, instrument or beam?" | Five frames, two seconds apart. Did the specimen move, did the microscope change, or did the beam destroy what we are looking at? An autonomous microscope has to answer this before it trusts an image. |
| 0:12-0:35 | `figures/dose_boundary.png`, orange curve first, then the dev labels, then the dashed line | Our main finding: in these images, beam damage is decided by the dose, not by what you can see. We rebuilt the training data with the simulator's own damage physics. It says damage becomes detectable at 0.45 electrons per square angstrom per second. The labels disagree, and they follow the literature instead: damage counts once the dose reaches half the critical dose of a frozen protein. |
| 0:35-0:55 | `figures/decision_moves.png`, boxes lighting up | So we decide the way a microscopist does. Material facts first. Does a defect stay fixed on the detector while the specimen moves? Does the stage log explain the motion? Was the dose damaging? And after undoing the motion, are the frames the same up to shot noise? |
| 0:55-1:08 | `figures/chi2_per_step.png`, zoom on the graphene spike | That last check is a Poisson null test, calibrated on 14,000 series we simulated with TEM-view. Here a focus step makes chi-squared jump forty-fold at frame three. That gives us the onset and the kind of artifact. |
| 1:08-1:25 | `figures/scoreboard_dev.png` | On the thirty labelled cases: public baseline 51, our rules 89, and that holds across the whole literature range of critical doses. We adopted the dose principle after seeing errors, and we say so: without it the rules score 70. |
| 1:25-1:40 | Agent trace scrolling: tool calls, a simulate_hypothesis call, the verdict JSON | We gave Claude the same tools, and even the simulator, to test hypotheses. It scores 87 and explains every case, and its confidence is an honest "not sure". But it does not beat the rules, and the simulator experiments did not help. |
| 1:40-1:55 | Student CNN result: crystals panel, 82 vs 72 | A small network distilled from our physics teacher, trained only on simulation, reaches 82 without any dose rule and fixes our crystal errors. |
| 1:55-2:00 | Repository URL | Code, traces, pre-registration and two issues for the organizers are public. |

Recording notes: screen capture at 1080p, narration recorded separately, each figure full-screen for at least 4 s. Numbers must match `results/scoreboard_dev.csv` at recording time.
