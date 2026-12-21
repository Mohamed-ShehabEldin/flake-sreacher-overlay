# Flake Searcher Overlay

Flake Searcher Overlay is a transparent PyQt5 overlay for a manual microscope.
It controls an Arduino-driven X/Y stage, captures the microscope view, runs a
local colour or TensorFlow detector, and supports normal or zigzag raster scans.

> Work in progress. Test motion with the stage clear of obstructions and keep
> the physical power/disconnect control accessible.

## Install on a lab PC

**[Download the launcher ZIP](https://github.com/Mohamed-ShehabEldin/flake-sreacher-overlay/releases/latest/download/Flake-Searcher-Deploy.zip)**

1. Install Miniconda if needed. Extract the ZIP.
2. In **deploy**, open **Start Flake Searcher.cmd** on Windows x64 or
   **Start Flake Searcher.command** on Apple Silicon macOS.
3. The launcher downloads the stable release, verifies it, prepares a
   version-specific Conda environment and opens the app. Use the same file
   next time. The selected version works offline.

Already using v0.3.0? Open **Choose version.cmd** and select **v0.4.0**.
After setup, close the app and run **Check Windows.cmd** in the new deploy
folder to check the installed software without moving the stage.

Use **Choose version.cmd** on Windows or `python launcher.py --choose` to
switch releases. See [Launcher instructions](deploy/README.md) for options.

## Run from a source checkout

Install Miniconda, select its base Python in VS Code, and run

```text
python deploy_flake_searcher.py
```

Choose **microscope runtime only** for guided colour and neural training,
stage control, capture, Auto Scan and inference. Choose **full installation**
to also collect samples manually with SAM2.
The deployer creates or updates an isolated Conda environment named
`flake-searcher`, installs the locked packages automatically, downloads and
verifies SAM2 assets when needed, and displays the exact interpreter to select
in VS Code. Its Launch option always uses that environment.

Noninteractive commands are also available:

```text
python deploy_flake_searcher.py --setup full
python deploy_flake_searcher.py --setup runtime
python deploy_flake_searcher.py --verify
python deploy_flake_searcher.py --launch
python deploy_flake_searcher.py --setup full --preview
```

See [Installation](docs/INSTALLATION.md) for platform requirements and
troubleshooting.

## Local review and fixed models

No AI service account, API key or cloud upload is needed. The app starts in
beginner mode.

- **Stage** connects and positions the microscope. Skip this for saved photos.
- **Find** lets you choose a named model and test a photo or microscope view.
  Use **Open file (.flake.json or .h5)** for a trusted model stored elsewhere.
- **Scan** keeps the model or pair chosen at the start for the entire scan.
- **Train** is optional. Choose a colour model or neural network, then open
  photos or resume a review. After two confirmed flakes the app uses those
  examples to suggest similar patches. For a neural network also confirm
  non-target patches. **Train and save** writes a new version. Only **Use in
  Find** activates it from the review.

For a first test, select **Graphene monolayer · 5×** in **Find**, then
**Add second model (optional) → Graphene gate · 5×**. Select **Test photo**.
Green marks A, magenta marks B and yellow marks overlap. Either target can
trigger a save. Start with **Save all frames** to check for misses.

The [eight experimental starters](models/starters/README.md) cover graphene
monolayer, graphene gate, thin hBN and hBN gate at 5× and 100×. Check the
candidates yourself. These colours cannot verify thickness or gate suitability.

Turn on **Expert** in the header for detector parameters, extra stage controls
and model comparisons. **Expert → Train → Manual samples + SAM2 (.h5)**
opens the original collection workflow.
The app never retrains or switches models automatically.

See [Local training and transfer](docs/TRAINING.md) for instructions and limitations.

## Stage behavior

- Select the serial port and connect from the Stage tab before moving.
- X/Y speed and motion commands execute as one serialized transaction.
- Software coordinates change only after an exact firmware acknowledgement.
- A timeout, malformed reply, disconnect, or serial error makes the displayed
  position unknown and aborts an active scan.
- Manual and Auto jogging are disabled while Auto Scan owns the stage; Stop and
  the safety disconnect remain available.
- Axis availability is controller-capability driven. The current firmware
  advertises X/Y only, so Z controls are disabled and no Z command is sent.

Normal and zigzag raster geometry, direction conventions, first-frame capture,
capture behavior, saving modes, and single-model filenames are unchanged from the stabilized
application.

## Hardware

- Arduino Nano
- Two TB6600 stepper drivers
- Two NEMA 17 motors for X and Y
- Serial baud rate: 2,000,000

| Axis | ENA+ | DIR+ | PUL+ |
|---|---:|---:|---:|
| X | D13 | D11 | D12 |
| Y | D5 | D4 | D3 |

The unchanged sketch is at
`firmware/stage_controller/stage_controller.ino`.

## Project map

- `flake_searcher/`: runtime application and UI resources.
- `flake_searcher/training/`: lazily imported training and SAM2 helpers.
- `models/detector/` contains the six original Keras detectors.
- `models/starters/` contains eight portable colour detectors.
- `firmware/stage_controller/`: current X/Y controller firmware.
- `research/`: preserved historical code, experiments, and reference data.
- `tests/`: hardware-independent stage, scan, packaging, detector, and deployer tests.

Training instructions are in [Training](docs/TRAINING.md). Development and test
commands are in [Development](docs/DEVELOPMENT.md).

The read-only detector benchmark and future scientific annotation protocol are
documented in [Detector evaluation](docs/EVALUATION.md).
