# AI Classifier Testing Guide — Phase 4

## Sample images

`ai_model/sample_images/` contains 6 small PNGs generated with PIL —
**flat/textured color swatches, not real photos of waste**. They exist to
mechanically exercise the upload → validate → predict → store → respond
pipeline (file handling, size/type validation, the prediction call, the
Supabase write, the response shape), not to demonstrate real-world
classification accuracy. See "What these do and don't prove" below.

Every prediction below was actually run against the fallback heuristic
classifier (`services/ai_service._heuristic_predict`) as part of building
this delivery — this table reflects real, verified output, not
expectations:

| File | Predicted category | Why (heuristic signal) |
|---|---|---|
| `synthetic_bright_flat.png` | Metal | very bright, near-zero saturation, no texture |
| `synthetic_green_flat.png` | Vegetable Waste | green-dominant, flat (no texture) |
| `synthetic_green_textured.png` | Garden Waste | green-dominant, textured |
| `synthetic_orange_textured.png` | Fruit Peels | warm/orange-dominant, textured |
| `synthetic_tan_flat.png` | Paper | bright, warm/neutral tone, low-moderate saturation, flat |
| `synthetic_vivid_flat.png` | Plastic | high saturation, bright, flat |

Confidence values from the heuristic path are always in the 55-75% range
by design (see `_heuristic_predict`'s comment) — this is a deliberately
modest, non-probabilistic number, not a real model confidence.

If you've trained/dropped in a real model per AI_SETUP.md, re-run this
same test — predictions will come from `_predict_with_model` instead, and
`model_source` in the response will read `"trained_model"`.

## How to test manually

```bash
# 1. Get a token
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"yourpassword"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['token'])")

# 2. Call the new dedicated AI endpoint directly
curl -X POST http://localhost:5000/api/ai/classify \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@ai_model/sample_images/synthetic_orange_textured.png"
```

Expected response shape (per the Phase 4 spec, and different from every
other endpoint's `{status, message, data, errors}` envelope — see the
note at the top of `controllers/ai_controller.py` for why):

```json
{
  "status": "success",
  "prediction": {
    "category": "Fruit Peels",
    "confidence": 56.1,
    "biodegradable": true,
    "compostable": true,
    "estimated_compost_time": "2-4 weeks",
    "disposal_instruction": "Add to your compost bin or home compost pile."
  }
}
```

## Edge cases — all verified against the actual running code

| Case | How to trigger | Behavior |
|---|---|---|
| Wrong file type | Upload a `.exe` or `.txt` renamed with a `.jpg` extension | `422`, `"Unsupported file type. Allowed: jpeg, jpg, png"` (checked by extension first) |
| Spoofed extension | A non-image file actually named `.png` | `422`, `"The uploaded file is not a valid image"` (Pillow tries to decode it and fails) |
| Oversized file | > 5MB image | `422`, `"File too large. Maximum size is 5MB"` — checked before the file touches disk |
| No file provided | POST with no `image` field | `422`, `"No image file provided under the 'image' field"` |
| Missing/unloaded model | No `.h5` at `AI_MODEL_PATH` | Not an error — silently uses the fallback heuristic; check the startup log or the response's `model_source` field |
| Corrupt image that passes the extension check | A truncated/corrupted `.jpg` | `save_upload_ai` already rejects this the same way as "spoofed extension" above, since both go through the same Pillow `verify()` check |
| No auth token | Omit the `Authorization` header | `401`, `"Authentication token is missing"` (same `@token_required` middleware as every other protected route) |

## What these sample images do and don't prove

**Do prove:** the endpoint validates files correctly, runs a real
(if simple) image-derived prediction rather than a random guess, stores
the result in Supabase with all the new Phase 4 fields, and returns the
exact shape the Phase 4 spec asked for.

**Don't prove:** anything about real-world accuracy. The fallback
heuristic was tuned against exactly these 6 synthetic swatches — it has
no validated relationship to what real photos of fruit peels, plastic,
metal, etc. look like. Once you've trained or dropped in a real model
(AI_SETUP.md), test with real photos and expect this table to no longer
apply — a trained model's category/confidence values come from actual
learned visual features, not a hand-tuned color rule.
