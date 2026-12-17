# Final narration (English), timed per slide · total 2:00

Pace: about 150 words per minute. Slides: `docs/video/slides.pdf` (or `slides.html`, whose slide 1 is animated). On slide 1, play `figures/series_animation.mp4` full-screen for the first 8 s.

| Slide | Time | Words | Narration |
|---|---|---|---|
| 1 · Sample, instrument or beam? | 0:00-0:14 | 37 | Five frames of a frozen protein, two seconds apart. On the left, only the stage moved. In the middle, the microscope's astigmatism changed. On the right, the beam is destroying the specimen. Our job: tell which, automatically. |
| 2 · Dose, not image | 0:14-0:34 | 53 | Our main finding: in these images, beam damage is decided by the dose, not by what you can see. When we label damage by what the simulator can detect, the boundary falls here. The labels sit much further right. They follow the literature: damage counts once the dose reaches half the critical dose. |
| 3 · Decide like a microscopist | 0:34-0:49 | 36 | So we decide like a microscopist. Material facts. Does a defect stay fixed on the detector? Does the stage log explain the motion? Was the dose damaging? Are the frames the same up to shot noise? |
| 4 · Poisson null test | 0:49-1:01 | 31 | We undo each stage move and run a Poisson null test, calibrated only on fourteen thousand simulated series. A focus step makes chi-squared jump forty-fold, and gives us the onset frame. |
| 5 · Results | 1:01-1:17 | 38 | On the thirty labelled cases, the public baseline scores fifty-one and our rules eighty-nine, stable across the whole literature range of critical doses. We adopted the dose principle after seeing errors, and we say so. Without it, seventy. |
| 6 · Claude agent | 1:17-1:35 | 44 | We gave Claude the same tools, and the simulator. Here it tests two hypotheses, keeps the drift that matches, and catches a case our rules missed. Overall it scores eighty-seven, explains every case, and its confidence is honest. It does not beat the rules. |
| 7 · Distillation | 1:35-1:49 | 30 | A small network, trained only on simulation and taught by our physics teacher, beats that teacher, eighty-two to seventy-two. It also fixes our crystal false alarms, without any dose rule. |
| 8 · Limits, open science | 1:49-2:00 | 26 | Thirty cases means wide error bars, and we report every number with them. Code, traces, pre-registration, and two notes for the organizers are public. Thank you. |

Total ≈ 295 words. If the recording runs long, cut the last sentence of slides 3 and 6 first.
