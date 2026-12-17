# Video script

The final script is [`docs/video/narration.md`](video/narration.md), timed slide by slide for `docs/video/slides.pdf`. An earlier planning version of this page was replaced on 17 Dec 2026 because it carried claims that were later corrected (`docs/lab_notebook.md`, section 17); it remains in the git history.

Rebuild the material: `python scripts/make_video_assets.py; python scripts/make_figures.py; python scripts/make_slides.py; python scripts/make_video.py`. With the voice recording: `python scripts/make_video.py --audio <file>`.

Numbers must match `results/scoreboard_dev.csv` and `results/metadata_only.json` at recording time.
