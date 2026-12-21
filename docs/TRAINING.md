# Local review and training

The **runtime** installation includes the review window and colour detector.
After setup, review, training and inference work offline without any provider,
account or API key. Files stay on this computer unless you copy them elsewhere.

## Find flakes with an existing model

Open **Find** and choose a model by material, objective and version. Use
**Test photo** on a known image before checking the microscope view. You
can skip the Stage tab entirely when working with image files.

- `.flake.json` is a portable Flake Searcher colour detector.
- `.h5` is a neural network from the original workflow. Load trusted files only.
- `.review.json` saves decisions for **Train**. It is not a detector.

The dropdown reads local files only. It checks `Flake Searcher/models` in
your home folder, plus these project folders when present

- `models/starters`, `models/detector` and `models/pilot`
- `evaluation-results/Lab/models` and `evaluation-results/Lab/reviews/models`

**Open file (.flake.json or .h5)** loads a trusted detector from another
folder for this session. Copy the file to your personal models folder to
keep it in the list. The selected model's source and extension appear below
the dropdown. Hover over the selection for its exact path. The app sends
no model to GitHub. Saving or refreshing never changes the active detector.

A shared `.flake.json` must use the Flake Searcher colour format. A shared
`.h5` must be a compatible Keras detector. The original models take six
values (background RGB and pixel RGB divided by 255) and return three class
scores per point. Confirm the feature order and label meanings with the
sender before using a third-party model.

## Search for either of two targets

1. In **Find**, select **Graphene monolayer · 5×**. This is model A.
2. Choose **Add second model (optional) → Graphene gate · 5×** for model B.
   The second list also lets you open a file. Use matching objectives. Known
   mismatches are blocked. Check the objective yourself for unlabelled files.
3. Choose **Test photo**. Green indicates A alone, magenta B alone and
   yellow both at the same grid point. Each point counts once in the total.
   Two detectors can also match different parts of a frame.
4. **Scan → Save detected frames** saves a frame when either model finds
   a match. Start with **Save all frames** during validation. In dual mode
   scan and folder results include `_A`, `_B` or `_AB` for the models that
   fired anywhere in that frame. Saved images retain their original pixels.
5. Choose **Remove model B** from the second list to return to one detector
   or change objectives. A scan already in progress keeps both original models.

See the [starter model notes and checks](../models/starters/README.md) for
sample counts, calibration limits and possible overlap between targets.

## Example · Few-layer graphene

1. Collect independently verified examples at one magnification and under
   comparable lighting. A monolayer or gate label alone does not identify
   few-layer examples. Reserve images from different samples for testing.
2. In **Train → Choose training photos**, pick the folder containing those
   image files. Subfolders are not scanned. Name the target, for example
   `Few-layer graphene 5×`. Include the microscope name if you use more than one.
3. Check the suggested flake in both views. Click inside a better flake if
   needed. **Confirm flake** accepts one interior sample and moves to the
   next pending photo. **Skip photo** withholds the positive sample.
   **Clear photo labels** resets that photo. The outline is approximate.
4. Select **Train and save**. Beginner mode creates an RGB model without
   physical size filters. The app saves reviews under `Flake Searcher` in
   your home folder and models in its `models` subfolder. No additional
   output folder is required. Every training run creates a separate file.
5. Choose **Use in Find** to load this exact version or close the review
   to keep your current detector. Check the reserved photos. Matches are
   candidates for inspection. A colour match cannot verify layer count.

**Continue a review** lists saved work. **Open review (.review.json)** resumes a review
from another folder. Each decision is saved immediately. Moving the marker
alone does not save a label. Changes require explicit retraining.

## Expert mode

Enable **Expert** and select **Colour model (.flake.json)**. You can choose
a separate output folder for new work. Expert versions are saved in
`models` beside their review. Keep outputs outside the source images.

- **Reject this patch** adds a negative colour example and stays on the
  photo for correction. Reject only known distractors. A different confirmed
  patch is retained. Skipping a photo retains its explicit rejections.
- **Refresh folder** adds new photos. Byte-identical files count once.
  Changed or missing originals require investigation.
- **Suggest for pending** searches unreviewed frames with a specific local
  model and proposes an interior point in the largest surviving region at
  grid 5. Without a match the existing suggestion remains. Initial suggestions
  favour central contrast patches.
- **Compare methods** holds out one confirmed image at a time. A largest-region
  hit means the largest region includes the grid cell at the chosen point.
  This uses grid ratio 5 and no size filter. A minimum of two confirmed
  images is required. Correlated photos, missing negatives and incomplete
  annotations limit the interpretation.
- **Train new version** offers RGB, relative contrast and optional size filters.

## Run or transfer a particular version

In **Find**, explicitly select the desired `.flake.json` or trusted
`.h5` file at each launch. A failed selection keeps the previous detector.
A running Auto Scan uses its initial selection and settings through the last frame.
With one local colour model, the green markers show accepted grid points and a
white box surrounds the largest region. The saved scan images stay unmarked.
Use **Test photo** first and compare **Check microscope view** under the same
conditions. Use **Save all frames** during validation so misses remain available.

To run an existing model on another PC with this app version, copy just the
chosen model. To continue a review, copy the review and original images too.
If the recorded source folder is unavailable, the app asks you to locate it
and verifies the photos by hash. Use a separate writable folder for reviews.
The deployment instructions are in [Installation](INSTALLATION.md).

## What a colour model learns

This section covers the version 1 models created by **Train**. The bundled
version 2 starters use [objective-specific contrast](../models/starters/README.md).

The portable model stores median RGB samples from small interior patches.
RGB uses those colours directly. Contrast subtracts the frame border median
from each colour. A flake covering much of the border, different substrate,
camera exposure, lighting or display colour management can change the result.
The model matches all three channels within a tolerance derived from the
strongest channel difference to the border (45%, clamped to 3–42 levels).
Explicit rejected colours veto matches within four levels per channel.

The detector groups neighbouring matches with 8-connectivity and removes
regions smaller than about 1,000 square pixels (at least two grid points).
At grid 5 that is 40 samples. The optional calibration is in µm per image
pixel. Width and height filters use approximate axis-aligned bounding boxes,
not guaranteed contiguous usable areas. Match calibration to the actual
capture resolution. Leave the filters at zero without a calibration.
Prediction batch size applies only to TensorFlow models.

These are optical candidate detectors. No layer number, material, usable
area or gate suitability is certified. A new material such as MoSe₂ requires
its own verified examples. The frozen v0.2.0 evaluation CLI remains specific
to the original TensorFlow detector.

## Manual neural network training

Use the full installation and select **Expert → Train → Neural network (.h5)**.
This is a separate workflow. You do not need to complete the colour review first.

1. Choose a save directory. The application creates `datapoints/` there and
   writes a new `models/model-<version>.h5` on each successful run.
2. **Collect valid** saves flake pixels you click as positive examples.
3. **Collect invalid** uses the default `assets/checkpoints/sam2.1_hiera_small.pt`
   or a compatible checkpoint to draw a mask. Mark all targets, press Space
   and check the mask before pressing S. Sampled points **outside** the
   mask become negative examples. A missed target can be mislabeled.
4. **Label and train** uses the two saved sample sets. This step and detection
   need no SAM2 checkpoint. Reuse existing samples if both files are ready.
5. Optionally use **Export copy** to save an additional copy under a new name.

Defaults remain unchanged: 1024 maximum display width, 128 SAM2 grid samples,
100 epochs, batch size 32, test split 0.20, and patience 10.

Training and SAM2 modules are imported only when their operations are invoked.
Opening the application or using stage/capture controls does not load
TensorFlow, PyTorch, scikit-learn, or SAM2. TensorFlow is loaded when an HDF5 detector
model is selected or manual training begins. PyTorch/SAM2 load only for invalid
data collection.

Training outputs and collected data remain in the user-selected directory. The
deployer and repository cleanup never prune them.
