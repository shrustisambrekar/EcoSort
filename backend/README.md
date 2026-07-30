# EcoSort — Backend

Flask + Supabase (PostgreSQL) backend for the EcoSort Smart Biodegradable
Waste Management System. This is **Phase 3** of the project: it replaces the
mock data layer in the already-completed frontend (Phase 2) with a real API.

**Phase 4 update:** the AI classifier is now integrated — see
[`AI_SETUP.md`](AI_SETUP.md) for how it works, how to train/replace the
model, and what's a real trained model vs. the fallback heuristic used
until you supply one; see [`TESTING_GUIDE.md`](TESTING_GUIDE.md) for
sample images and verified test results. The rest of this README
(Sections 1-9) describes the Phase 3 backend, which is unchanged.

The AI waste classifier endpoint (`POST /api/classify`) currently returns a
**random placeholder result** rather than a real model prediction — real
model inference (Teachable Machine / TensorFlow.js) is planned for Phase 4,
kept deliberately separate so the project stays modular. See the comment
block in `controllers/classifier_controller.py`.

---

## 1. Requirements

- Python 3.10+
- A free [Supabase](https://supabase.com) project

---

## 2. Supabase setup

1. Create a project at [supabase.com](https://supabase.com).
2. Go to **SQL Editor** in your project dashboard, open a new query, paste
   the entire contents of `database/schema.sql`, and run it. This creates
   every table and seeds the waste categories, achievements, and a few
   Learning Center articles so the app has real data to show immediately.
3. Run `database/migration_phase4_ai.sql` too (Phase 4) — it adds a few
   nullable AI-related columns to `waste_classifications` (detailed
   category, biodegradable, compostable, estimated compost time, disposal
   instruction, image filename) without touching anything Phase 3 already
   uses.
4. Go to **Settings > API** and copy:
   - **Project URL** → `SUPABASE_URL`
   - **`service_role` key** (not the `anon` key) → `SUPABASE_KEY`

   The `service_role` key is a server-only secret with full database
   access — it must never be shipped to the frontend or committed to git.

---

## 3. Install & run

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# now edit .env and fill in SUPABASE_URL, SUPABASE_KEY, SECRET_KEY, JWT_SECRET

python app.py
```

The API is now running at `http://localhost:5000`. Check it's alive:

```bash
curl http://localhost:5000/api/health
```

### Creating an admin account

There's no separate admin signup flow. Register a normal account through
`POST /api/auth/register` (or the frontend's Register page), then promote it
in the Supabase SQL Editor:

```sql
update users set role = 'admin' where email = 'you@example.com';
```

Log in again after promoting — the JWT is issued at login time and bakes in
the role, so an existing token won't pick up the change until you get a new
one.

### Connecting the frontend

Open `frontend/js/mockData.js` (Phase 2) — it has already been updated in
this delivery to call this backend via `fetch()` instead of returning mock
data. It points at `http://localhost:5000` by default; change the
`API_BASE_URL` constant at the top of that file if you run the backend
somewhere else.

---

## 4. Project structure

```
backend/
├── app.py                  # Flask app factory, CORS, blueprint registration, error handlers
├── config.py                # All environment-driven settings in one place
├── requirements.txt
├── .env.example
├── database/
│   └── schema.sql            # Full Postgres DDL + seed data — run in Supabase SQL Editor
├── models/                   # Data access only — one file per table, wraps supabase-py calls
├── controllers/               # Business logic — validation, orchestration, response shaping
├── routes/                   # Flask Blueprints — URL rules, calls controllers
├── services/
│   ├── supabase_client.py     # Shared Supabase client singleton
│   ├── auth_service.py        # Password hashing + JWT issuing
│   ├── file_service.py        # Image upload validation/storage
│   └── points_service.py      # Points, streaks, achievement-checking logic
├── middleware/
│   └── auth_middleware.py     # @token_required / @admin_required route decorators
├── utils/
│   ├── response.py            # success()/error() JSON envelope helpers
│   └── validators.py          # Small input validation helpers
├── uploads/                   # Uploaded waste-item photos (served at /uploads/<file>)
├── templates/, static/        # Reserved, unused — this is a pure JSON API, no server-rendered pages
```

**Layering:** routes parse the request and call a controller → controllers
hold business logic and call one or more models → models are the only
layer that talks to Supabase. `services/` holds logic that's reused across
controllers (auth, points/streaks/achievements, file handling).

---

## 5. Authentication

- **JWT bearer tokens**, not Flask server-side sessions — the frontend is a
  set of static pages calling this API with `fetch()`, so a token in an
  `Authorization: Bearer <token>` header is simpler than cookie-based
  sessions here (no same-origin/credentialed-CORS complexity).
- Passwords are hashed with Werkzeug's `generate_password_hash`
  (scrypt-based) — no extra dependency needed since Werkzeug already ships
  with Flask.
- `middleware/auth_middleware.py` provides two decorators:
  - `@token_required` — any logged-in user
  - `@admin_required` — logged-in **and** `role == 'admin'`
- Tokens expire after `JWT_EXP_HOURS` (default 24h, see `.env`).

---

## 6. API reference

All responses use the same envelope:

```json
{ "status": "success" | "error", "message": "...", "data": { ... }, "errors": null }
```

Endpoints marked 🔒 require `Authorization: Bearer <token>`. Endpoints marked
🔒👑 additionally require `role: admin`.

### Auth
| Method | Endpoint | Body | Notes |
|---|---|---|---|
| POST | `/api/auth/register` | `name, email, password` | Returns `{token, user}` |
| POST | `/api/auth/login` | `email, password` | Returns `{token, user}` |
| POST | `/api/auth/forgot-password` | `email` | Demo implementation — doesn't send a real email |

### Dashboard
| Method | Endpoint | Notes |
|---|---|---|
| GET 🔒 | `/api/dashboard/stats` | Totals, weekly chart data, category breakdown, recent activity |

### Waste Classifier
| Method | Endpoint | Body | Notes |
|---|---|---|---|
| POST 🔒 | `/api/upload-image` | multipart `image` file | Returns `{filename, imageUrl}` |
| POST 🔒 | `/api/classify` | `{imageUrl}` | **Phase 4:** now runs real AI inference (or the fallback heuristic — see AI_SETUP.md) instead of a random placeholder. Response shape unchanged from Phase 3, plus new optional fields: `detailedCategory`, `biodegradable`, `estimatedCompostTime`, `modelSource` |
| GET 🔒 | `/api/classify/history` | | List of past classifications |
| DELETE 🔒 | `/api/classify/history/<id>` | | |
| POST 🔒 | `/api/ai/classify` | multipart `image` file | **New in Phase 4.** Dedicated AI endpoint matching the exact contract from the Phase 4 spec — returns `{"status":"success","prediction":{category, confidence, biodegradable, compostable, estimated_compost_time, disposal_instruction}}` (a different, simpler envelope than the rest of this API, by design — see `controllers/ai_controller.py`) |

### Compost Tracker
| Method | Endpoint | Body |
|---|---|---|
| GET 🔒 | `/api/compost` | Returns `{entries, progress}` |
| POST 🔒 | `/api/compost` | `description, quantity_kg, entry_date` |
| PUT 🔒 | `/api/compost/<id>` | any of the above fields |
| DELETE 🔒 | `/api/compost/<id>` | |

### Segregation Guide
| Method | Endpoint | Notes |
|---|---|---|
| GET | `/api/segregation-guide?search=&type=` | Public — no auth required |
| POST 🔒👑 | `/api/segregation-guide` | `name, type, description, instructions, examples[]` |
| PUT 🔒👑 | `/api/segregation-guide/<id>` | |

### Rewards
| Method | Endpoint | Notes |
|---|---|---|
| GET 🔒 | `/api/rewards` | Returns `{rewards: {points, nextRewardAt, badges}, leaderboard}` |

### Learning Center
| Method | Endpoint | Notes |
|---|---|---|
| GET | `/api/education?category=&search=` | Public |
| GET | `/api/education/<id>` | Public |

### Profile
| Method | Endpoint | Body |
|---|---|---|
| GET 🔒 | `/api/profile` | |
| PUT 🔒 | `/api/profile` | `name, location` |

### Admin
| Method | Endpoint | Notes |
|---|---|---|
| GET 🔒👑 | `/api/admin/analytics` | Platform-wide stats |
| GET 🔒👑 | `/api/admin/users` | |
| PATCH 🔒👑 | `/api/admin/users/<id>` | `{status: "active"\|"suspended"}` |
| GET 🔒👑 | `/api/admin/education` | All articles, including drafts |
| POST 🔒👑 | `/api/admin/education` | `title, category, body, excerpt, minutes, status` |
| PUT 🔒👑 | `/api/admin/education/<id>` | |
| DELETE 🔒👑 | `/api/admin/education/<id>` | |
| GET 🔒👑 | `/api/admin/categories` | |

### Files
| Method | Endpoint |
|---|---|
| GET | `/uploads/<filename>` — serves an uploaded image |
| GET | `/api/health` — health check |

---

## 7. Gamification logic (points, streaks, achievements)

- **Points:** +10 per classification, +15 per compost entry, +20 per
  learning article completed (the last one isn't wired to a route yet —
  there's no quiz-completion endpoint in this phase; see
  `services/points_service.POINTS`).
- **Streak:** recalculated after every compost add/edit/delete —
  consecutive days (ending today or yesterday) with at least one entry.
- **Achievements:** checked after every classification and compost entry.
  Criteria the backend can compute automatically: `streak_days`,
  `classifications_count`, `compost_entries_count`. Two seeded achievements
  (`Quiz Whiz`, `Community Leader`) use criteria types that aren't wired up
  yet (no quiz feature, no rank-triggered check) — they're seeded for the
  roadmap and simply won't auto-award until that logic is added.
- All of the above formulas (CO₂-saved conversion factor, monthly compost
  goal, points values, next-milestone step) are simplified,
  clearly-commented placeholders reasonable for a hackathon demo — tune
  them in `controllers/dashboard_controller.py`,
  `controllers/compost_controller.py`, `services/points_service.py`, and
  `controllers/rewards_controller.py`.

---

## 8. Security notes

- Passwords are hashed, never stored or returned in plaintext.
- All mutating routes for other users' data require `@token_required` /
  `@admin_required`; compost/classification queries always filter by the
  authenticated user's ID, not a client-supplied one.
- File uploads are validated by both extension and by actually decoding the
  file as an image (via Pillow), and capped at 10MB
  (`Config.MAX_CONTENT_LENGTH`).
- The Supabase `service_role` key and JWT secret are server-only — keep
  `.env` out of version control (add it to `.gitignore`).
- CORS is wide open (`*`) by default for local development — set
  `CORS_ORIGINS` to your real frontend origin before deploying.

---

## 9. Running in production

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Set `FLASK_DEBUG=False` in `.env` before doing this.
