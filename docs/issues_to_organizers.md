# Notes filed to the organizers (GitHub issues on Advanced-EM/TEM-view-hackathon-2026)

Filed on 17 Dec 2026 at the team's request. Copies are kept here for the record.

---

## Issue 1 · Challenge 05: every `bio` series changes between frames 1 and 2, in every class

Thanks for the challenge and the simulator. While building a Poisson null test (registering each frame to the logged stage move, then χ²/pixel between consecutive frames), we found one pattern that looks like a generation artifact rather than physics:

- Every `bio` series we examined (all 7 labelled dev series, in all three classes, and the unlabelled ones as per-series statistics) shows a jump between frame 1 and frame 2 (0-based). High-frequency power rises ×2-10 (spectral change 70-220 against ~1-5 for other steps), and χ² jumps to 7-15.
- After that step everything is flat again (χ² between frames 2 and 3 is ~2.7), so the specimen changes once rather than getting noisier.
- It follows the specimen (it registers with the stage moves), so it is not a detector effect.
- We cannot reproduce it with TEM-view at the pinned commit (54f8bba) using the series' metadata. Our simulated apoferritin series show no such step.

Since it appears in `sample` and `instrument` series too, it cannot be dose damage as the classes are defined. Our guess is a re-initialisation of the ice/particle field after the first acquisition, but we have not checked this. We handled it by excluding that step from all `bio` step statistics (declared in our write-up). A real focus or damage step at exactly that frame would therefore be invisible to us. It might be worth a note in the README or a fix in a future version.

---

## Issue 2 · Challenge 05: frame mean equals `counts_per_px` except in detector-defect series

A second data-generation property we noticed and chose **not** to use:

- In the labelled dev series, the mean of every frame equals `counts_per_px` to Poisson precision (|z| ≤ 2.8).
- The two exceptions are the two detector-defect `instrument` series (z = 121 and 47). This is consistent with each clean frame being normalised to `counts_per_px` before Poisson sampling, and the defects being added afterwards.

On a real microscope, beam current and gain drift make the frame mean fluctuate, so this is not a physical cue, and it can act as a label shortcut for the detector-defect subtype. We kept it out of every model and report it only as an ablation. For a future version, one possible fix is to renormalise after adding the defects, or to add a small frame-to-frame intensity jitter to every class.
