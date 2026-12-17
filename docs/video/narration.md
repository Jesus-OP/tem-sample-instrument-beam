# Final narration (English), timed per slide · total 2:00

Pace: about 150 words per minute. Slides: `docs/video/slides.pdf` (or `slides.html`, whose slide 1 is animated). On slide 1, play `figures/series_animation.mp4` full-screen for the first 8 s.

| Slide | Time | Narration |
|---|---|---|
| 1 · Sample, instrument or beam? | 0:00-0:15 | Five images of a frozen protein, two seconds apart. On the left, only the stage moved. In the middle, the microscope's astigmatism changed. On the right, the beam is damaging the specimen. Our job: tell which, automatically. |
| 2 · Voltage and dose | 0:15-0:36 | Our main finding: in this benchmark, the specimen, the voltage and the dose already identify every labelled beam case. Ten out of ten, without reading a pixel. Look at the gap: no protein case lies between low and high dose. So the images matter for the harder question: sample or instrument? |
| 3 · Decide like a microscopist | 0:36-0:51 | There we decide like a microscopist. Does a defect stay fixed on the detector? Does the stage log explain the motion? Was the dose damaging? Are the frames the same, up to counting noise? |
| 4 · Poisson null test | 0:51-1:03 | We undo each stage move and compare the frames, with limits set on seven thousand simulated series. Here, a focus step makes the difference jump forty-fold, and gives us the onset frame. |
| 5 · Results | 1:03-1:20 | On the thirty labelled cases, the public baseline scores fifty-one and our rules eighty-nine. We added the dose principle after seeing errors; without it, seventy. Between sample and instrument, we get sixteen of twenty. |
| 6 · Claude agent | 1:20-1:37 | We gave Claude the same measurements, and the simulator. Here it tests two hypotheses and catches a drift our rules missed. Overall it scores eighty-seven: with thirty cases, we cannot tell it from the rules. But it explains every case. |
| 7 · Distillation | 1:37-1:48 | A small network, trained only on simulation, reaches eighty-two, and fixes our crystal errors. Promising, but only a few cases apart from its teacher. |
| 8 · Limits, open science | 1:48-2:00 | Thirty cases means wide error bars, and we expect a lower score on the hidden test. Code, traces and pre-registration are public. Thank you. |

If the recording runs long, cut the last sentence of slides 6 and 7 first.
