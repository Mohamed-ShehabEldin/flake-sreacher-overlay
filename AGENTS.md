# Flake Searcher • handoff for the next developer

This repository is the provider-independent microscope app. Keep its runtime
usable offline after setup. Here “AI” means local detection and training.
The conversational assistant lives in the
[Agentic repository](https://github.com/Mohamed-ShehabEldin/agentic-flake-searhcer-overlay/blob/main/AGENTS.md).
Do not assume voice, chat history, auto-calibration or Agent motor mappings
exist here. Standalone Scan uses raw motor axes. Check the [smart scan guide](docs/SMART_SCAN.md).

## What we are building

A lab operator should be able to place a transparent overlay on an optical
microscope window, identify promising exfoliated flakes and return to them
with an XY stage. The operator cares about material, thickness, size and
intended use, such as a graphene gate or thin hBN. A colour match is a
candidate. It cannot establish layer count or device suitability. Preserve
the raw photos so a scientist can check both hits and misses.

**Design for someone new to the microscope.** Keep the ordinary workflow
short, in task order, with plain names, units, suggested defaults and an
obvious next step. Show choices when needed. Keep advanced parameters,
manual collection and checkpoints in Expert. Never hide Stop, travel limits,
the active detector, output location or a failed check. Check small capture
frames and Windows font metrics. A UI improvement must preserve overlay
origin and pixel dimensions. Keep double-click launchers and first-run
environment setup usable without a Python editor.

## Project map and invariants

- `main.py` launches `flake_searcher/main_window.py`. The overlay captures
  a trimmed screen rectangle via `image_frame_manager.py`. It is sensitive
  to monitor scale, occlusion, camera lag, exposure and white balance.
- **Stage** uses `manual_tab.py`, `motion_controller.py` and the stage firmware
  under `firmware/`. A port name or USB vendor is insufficient evidence of a
  compatible controller. Arduino and ESP hardware still need a compatible
  protocol. Coordinates count acknowledged steps, with no inherent conversion
  to microns, homing guarantee or obstacle sensing. Do not guess position
  after a disconnect or failed command.
- **Find** uses `a_eye_tab.py`, `library.py` and `pipeline.py`. Keep both
  detector slots pinned. A running worker retains the detector selection it
  started with. Check objective compatibility and preserve A/B overlap.
  `local_detector.py` handles JSON colour/contrast/contour formats.
  `detector.py` preserves the historical neural grid and class handling.
  Read [detector evidence](docs/DETECTORS.md) before claiming a winner.
  [Evaluation](docs/EVALUATION.md) explains the legacy nonzero-class caveat.
- **Scan** uses `autoscan_tab.py`, `chip_dialog.py` and `chip_scan.py`.
  Capture the starting field before motion. Smart zigzag defaults to one
  full base frame (under 2% chip). Edge mode turns earlier. Use independent
  X/Y travel caps. Clicking bare substrate sets a temporary colour reference.
  It never trains a detector. A frozen feed can defeat any vision loop.
  Three identical smart frames stop further travel, but compression noise
  can defeat this guard. Hardware disconnect must stay accessible.
- **Train** uses `training_tab.py`, `review_dialog.py` and `training/`.
  A review is per target and objective. Multiple positives on one photo
  remain together in validation. Adaptive suggestions use confirmed examples.
  No automatic relabelling, overwriting, retraining or detector switching.
  Guided neural training needs both classes. SAM 2 is optional for expert
  sample collection. Preserve [the training workflow](docs/TRAINING.md).
- Preserve private reviews, capture folders and model versions across upgrades.
  Never commit personal photos, local labels, trained experiments, checkpoints,
  API keys, auth sessions or hardware profiles. Keep benchmark output aggregate.
  For third-party assets check provenance, compatibility and reuse terms.
  The public Flinder classifier is a separate experiment in
  `tools/compare_methods.py`. No external weights ship with this app.

## How to finish a change

1. Read `git status`, recent commits, the relevant guide and tests before
   editing. Preserve unrelated work. Keep the other project independent.
   Update this handoff if behavior or assumptions change.
2. Reproduce failures with synthetic images and simulated serial responses.
   Include reversed axes, stop, disconnected or uncertain position, stale
   approvals, missing capture and unwritable output when applicable.
   Run `python -m unittest discover -s tests -v` in the project environment
   with `QT_QPA_PLATFORM=offscreen`. See [development](docs/DEVELOPMENT.md).
3. Inspect the actual Qt workflow at desktop and small overlay sizes. Follow
   the operator from first launch through review, cancellation and retry.
   Validate packaged assets with the native Windows workflow. The established
   test branch is `codex/windows-compatibility`. Compare the tested commit
   with the intended main commit. A source preview, a release tag and the
   installed launcher version are distinct.
4. Keep bench validation separate from simulation. First use an unseen known
   target and blank field. Check exposure, actual objective, overlay alignment
   and live refresh. Then verify tiny signed moves with clearance and a
   physical stop. Try a 2 × 2 scan, check overlap, model, output and stop
   response. Only then try a short bounded smart run on one chip. Record
   stage, OS, camera, objective, pitch, detector version and observed failures
   locally. Never claim hardware validation based on CI alone.

## Local setup

Personal versions live under the home folder `Flake Searcher`. Run
`Start Flake Searcher Preview.cmd` or the corresponding Mac `.command`
from the full source checkout to test main. A separate deployment package
targets published releases. Keep both entry points working. The next
milestone is supervised testing on the actual Windows microscope.
