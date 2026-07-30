# ai_model/ (submission reference copy)

This is a curated copy for reviewers browsing the AI assets directly.
The functional copy Flask actually imports and runs lives at
`backend/ai_model/` — Python's import structure requires it to sit there
(`services/ai_service.py` does `from ai_model.category_reference import ...`,
which needs `ai_model/` as a sibling of `services/` inside `backend/`).

If you retrain the model, update `backend/ai_model/` (the functional one)
and copy the new files here afterward if you'd like this copy to match.

See `backend/AI_SETUP.md` for the full guide.
