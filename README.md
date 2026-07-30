# EcoSort — Smart Biodegradable Waste Management System

AI-powered waste classification, composting, and sustainability tracking —
built across a structured, phased hackathon timeline.

## Status

| Phase | Scope | Status |
|---|---|---|
| 1 | Planning & Documentation | ✅ |
| 2 | Frontend | ✅ |
| 3 | Backend (Flask + Supabase) | ✅ |
| 4 | AI Integration | ✅ |
| 5 | Final Integration, Testing & Deployment Prep | ✅ |

## Quick links

- **New here? Start with `docs/INSTALLATION.md`** — local setup for both frontend and backend.
- **Deploying live?** → `docs/DEPLOYMENT_GUIDE.md`
- **How it's built** → `docs/ARCHITECTURE.md`
- **Every endpoint** → `docs/API_DOCUMENTATION.md`
- **Where everything lives** → `docs/FOLDER_STRUCTURE.md`
- **AI model setup / training / Teachable Machine** → `backend/AI_SETUP.md`
- **Testing the AI endpoint** → `backend/TESTING_GUIDE.md`
- **Presenting this project** → `PPT/EcoSort_AI_Presentation.pptx`, `Demo/DEMO_SCRIPT.md`
- **Full write-up** → `Final_Project_Report.pdf`

## What it does

Photograph a waste item and get an instant category, confidence score,
biodegradability/compostability flags, estimated compost time, and
disposal instructions. Log compostable items to a tracked, gamified
habit (streaks, points, badges, leaderboard); browse a searchable
segregation guide and learning center; and, for admins, manage users,
content, and categories from a protected panel — all backed by a real
Flask API and Supabase database, not mock data.

## 60-second start

```bash
# 1. Database — run backend/database/schema.sql then migration_phase4_ai.sql
#    in your Supabase project's SQL Editor.

# 2. Backend
cd backend
pip install -r requirements.txt
cp .env.example .env   # fill in SUPABASE_URL, SUPABASE_KEY, SECRET_KEY, JWT_SECRET
python app.py

# 3. Frontend — just open frontend/index.html in a browser
#    (update API_BASE_URL in frontend/js/mockData.js if your backend
#     isn't at localhost:5000)
```

Full details, including how to promote an account to admin and verify
everything's connected: `docs/INSTALLATION.md`.

## An honest note on the AI model

This build includes real, complete AI integration code and a training
script — but no internet access was available while building it, so no
genuine trained model weights could be produced here. The app runs
immediately on a clearly-labeled, deterministic fallback classifier, with
a documented five-minute path to drop in a real trained model (via the
included training script or a Google Teachable Machine export). See
`backend/AI_SETUP.md` for the full explanation and both paths.

## License

MIT — see `LICENSE`.
