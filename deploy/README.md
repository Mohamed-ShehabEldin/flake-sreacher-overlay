# Flake Searcher launcher

[Download the small launcher ZIP](https://github.com/Mohamed-ShehabEldin/flake-sreacher-overlay/releases/latest/download/Flake-Searcher-Deploy.zip)

## First use

1. Install [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install) if this PC has no Conda installation. Anaconda and Miniforge also work. Use a distribution with Python 3.10 or newer.
2. Extract the ZIP and keep the **deploy** folder together. On Windows 10/11 x64 double-click **Start Flake Searcher.cmd**. On an Apple Silicon Mac open **Start Flake Searcher.command**. If macOS does not open it directly, run `bash "Start Flake Searcher.command"` in Terminal from this folder.
3. Leave the console open. The first run downloads the latest stable application, builds its own Conda environment, verifies the included detectors and opens the app. Allow several minutes, a network connection and about 5 GB of free space. No Git, VS Code, manual environment creation or AI service account is needed.
4. In **Find**, select a model matching your objective and use **Test photo**. Add a second model if desired. Start with known examples and blank substrate.

Open the same Start file again to run offline. The launcher remembers your version when the app exits successfully. Your reviews and saved colour models live in **Flake Searcher** in your home folder. Each downloaded application has its own subfolder under **Flake Searcher/app** and its own environment such as `flake-searcher-v0.3.0`. The separate source checkout environment `flake-searcher` stays available.

## Changing versions

On Windows double-click **Choose version.cmd**. For other systems, run `python launcher.py --choose` from this folder using your Conda base Python. Pick a number to install or switch. The list includes packaged stable releases starting at v0.3.0. If offline, previously downloaded versions are available. You can always reopen one by tag. Earlier GitHub versions use their original setup instructions.

| Command in a Conda prompt | Action |
| --- | --- |
| `python launcher.py --version v0.3.0` | Open that exact version |
| `python launcher.py --latest` | Switch to the latest stable release |
| `python launcher.py --latest --preview` | Check the latest package listing without installing |
| `python launcher.py --install-only` | Set up the app without launching |
| `python launcher.py --full` | Add SAM2 and manual sample collection to the selected environment, about 10 GB total |
| `python launcher.py --repair` | Run setup and verification again for the selected environment |

## Troubleshooting

- If Conda is in a custom location, open its **base** prompt, navigate to this folder and run `python launcher.py`.
- Setup requires access to GitHub, conda-forge and PyPI. If GitHub rate-limits a shared network, retry later. A completed installation opens without a release check.
- If interrupted, run Start again. The launcher checks the ZIP against GitHub's SHA-256 digest and compares its embedded Git commit with the selected tag before extraction. A failed setup leaves the previous version selected.
- A `.flake.json` file is a local colour model. Use compatible, trusted Keras `.h5` detectors only. A `.review.json` file belongs in **Train**.
