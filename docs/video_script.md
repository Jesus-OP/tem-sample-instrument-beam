# Video script (~2 min, ~280 words of narration)

| Time | On screen | Narration |
|---|---|---|
| 0:00-0:15 | Five graphene frames playing as a loop; title "Sample, instrument or beam?" | Five frames, two seconds apart. Something changed. Was it the specimen moving, the microscope, or the beam destroying what we look at? An autonomous microscope has to answer this before it trusts any image. |
| 0:15-0:35 | `figures/decision_moves.png`, boxes lighting up one by one | We answer it the way a microscopist would, with six checks. Material facts first. Then: does the defect stay fixed on the detector while the specimen moves? Does the logged stage move explain the shift? Did the specimen get a damaging dose? And after undoing the motion, are the frames the same up to shot noise? |
| 0:35-0:55 | `figures/chi2_per_step.png`, zoom on the graphene spike | This is the Poisson null test. For a specimen that only moved, chi-squared sits at one. Here a focus step makes it jump forty-fold at frame three. That step also gives us the onset frame and the artifact kind. |
| 0:55-1:10 | TEM-view screenshot, then a grid of simulated series | Every threshold comes from seven thousand series we simulated with TEM-view, the digital twin behind the data. No dev label touches the rules. |
| 1:10-1:30 | `figures/scoreboard_dev.png` | On the thirty labelled cases: public baseline 51, our blind rules 70, rules with a dose principle from the literature 89. We added that principle after seeing dev errors, so 89 is optimistic, and we say so. |
| 1:30-1:45 | An agent trace scrolling: tool calls, then the verdict JSON | We also gave Claude the same tools. It reasons case by case and writes a rationale. It scores 87, so it does not beat the rules. Its strength is explaining each case, and it disagrees with the rules on five of thirty. |
| 1:45-1:58 | `figures/frames_needed.png`, then conformal numbers | Honest limits: early frames often haven't seen the change yet, so only dose-critical cases can stop after two frames. When unsure, we say so: conformal sets keep 90% coverage. |
| 1:58-2:00 | Repository URL | Code, traces and pre-registration are public. |

Recording notes: screen capture at 1080p; narration recorded separately; figures shown full-screen for at least 4 s each. Numbers must match `results/scoreboard_dev.csv` at recording time.
