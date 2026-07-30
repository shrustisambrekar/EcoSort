# AI Classifier Setup — Phase 4

## What's actually shipped in this delivery, honestly

This build environment has **no internet access and no TensorFlow
installed**, and no labeled photo dataset of real waste items. That means
I could not download pretrained ImageNet weights, could not download or
use a real waste-image dataset, and could not produce genuine trained
model weights as part of this delivery — doing so, or claiming to, would
be dishonest.

What you're getting instead is a **complete, correct integration** built
around a clean seam:

1. **Real inference code** (`services/ai_service.py`) that loads a Keras
   `.h5` model from `Config.AI_MODEL_PATH` exactly once at startup, and
   runs real predictions through it — this code is genuine and will work
   the moment a real model file is present.
2. **A real training script** (`ai_model/train.py`) using MobileNetV2
   transfer learning — correct, complete, ready to run in your own
   environment (which has internet) against your own photos.
3. **A deterministic, clearly-labeled fallback heuristic** (also in
   `ai_service.py`, `_heuristic_predict`) that analyzes actual image
   color/texture and picks a category — not random, but **not a trained
   classifier either**. It exists so `python app.py` and the full
   upload → predict → store → display pipeline work end-to-end today,
   before you've trained or supplied a real model. Its accuracy on real
   waste photos is not validated — see TESTING_GUIDE.md for exactly what
   it does and doesn't demonstrate.

You can tell which one is active at runtime: every prediction includes
`model_source: "trained_model"` or `"fallback_heuristic"`, and
`services/ai_service.load_model()` logs a clear warning on startup if
it's falling back.

---

## Getting a real trained model — two paths

### Path A: Google Teachable Machine (fastest, no code)

1. Go to [teachablemachine.withgoogle.com](https://teachablemachine.withgoogle.com/train/image) and create an **Image Project**.
2. Create one class per category you care about (a subset of the 13 in
   `ai_model/category_reference.py` is fine — anything not recognized
   falls back to the "Other" reference entry). Upload or webcam a few
   dozen images per class.
3. Click **Train Model**, then **Export Model → Tensorflow → Keras** —
   this downloads a `.h5` file and a `labels.txt`.
4. Drop both into `ai_model/` in this backend, named
   `waste_classifier_model.h5` and `labels.txt` (or point
   `AI_MODEL_PATH`/`AI_LABELS_PATH` in `.env` at wherever you put them).
5. Restart `python app.py` — `ai_service.load_model()` picks it up
   automatically, parsing Teachable Machine's `"0 Fruit Peels"`-style
   label lines.

This is genuinely the fastest path for a hackathon: no dataset wrangling,
no training code, and the exported format is exactly what
`services/ai_service.py` already expects (224×224 input, `[-1, 1]`
normalization — Teachable Machine's own convention, which `ai_service.py`
and `train.py` both match).

### Path B: `ai_model/train.py` (more control)

1. Gather images into `ai_model/dataset/<Category Name>/*.jpg` — see the
   docstring at the top of `train.py` for the expected folder names.
   Twenty to thirty phone photos per category against a plain background
   is enough to beat the fallback heuristic; a few hundred is enough for
   a solid demo.
2. In an environment with internet and `pip install tensorflow` (or
   `tensorflow-cpu`) done: `python ai_model/train.py --dataset ai_model/dataset --epochs 15`.
3. This saves `ai_model/waste_classifier_model.h5` and `ai_model/labels.txt`
   directly where `ai_service.py` looks for them.
4. Restart `python app.py`.

---

## How prediction actually flows

```
Frontend uploads photo
    -> POST /api/upload-image  (existing Phase 3 endpoint, unchanged)
    -> POST /api/classify      (existing Phase 3 endpoint — internals now
                                 call ai_service.predict() instead of the
                                 old random placeholder; response shape
                                 unchanged, with new optional fields added)

    OR, for the new dedicated endpoint from the Phase 4 spec:
    -> POST /api/ai/classify   (new — multipart image in, the exact
                                 {"status":"success","prediction":{...}}
                                 shape out, per the Phase 4 spec)
```

Both routes call the same `services/ai_service.predict()` — there's only
one place inference logic lives.

## Replacing the model later

Nothing to touch except the model file itself: drop a new `.h5` (and
matching `labels.txt` if the label set changed) at `AI_MODEL_PATH` /
`AI_LABELS_PATH` and restart the process. `ai_service.py` doesn't need
edits unless you change the input size/normalization convention — if you
do, update the two spots that hardcode it: `_predict_with_model()`'s
resize/normalize, and `train.py`'s matching `Rescaling` layer.

## Folder structure added this phase

```
backend/
├── ai_model/
│   ├── category_reference.py   # the 13 categories -> coarse type, biodegradable, compostable, compost time, disposal instructions
│   ├── train.py                # MobileNetV2 transfer-learning training script
│   ├── waste_classifier_model.h5   # NOT included — drop yours here (Path A or B above)
│   ├── labels.txt                  # NOT included — comes with the model
│   ├── dataset/                # empty — your training images go here (Path B)
│   └── sample_images/          # synthetic PIL-generated test swatches — see TESTING_GUIDE.md
├── services/ai_service.py      # model loading (once, at startup) + prediction + fallback heuristic
├── controllers/ai_controller.py  # POST /api/ai/classify business logic
├── routes/ai_routes.py            # POST /api/ai/classify route
└── database/migration_phase4_ai.sql   # adds nullable AI-related columns — run after schema.sql
```

## Required dependencies added this phase

`requirements.txt` now also lists `tensorflow-cpu` and `numpy`. Install
with the usual `pip install -r requirements.txt` in an environment with
internet access.
