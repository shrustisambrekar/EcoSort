-- ============================================================
-- EcoSort — Supabase (PostgreSQL) Schema
-- ------------------------------------------------------------
-- Run this once in the Supabase SQL Editor (Project > SQL Editor
-- > New query > paste > Run) before starting the Flask backend.
--
-- Note on auth: this project issues its own Flask JWTs rather than
-- using Supabase Auth, so the backend connects with the `service_role`
-- key, which bypasses Row Level Security. That's expected here — Flask
-- is the trusted layer enforcing who can do what (see
-- middleware/auth_middleware.py) — so RLS policies are not included
-- below. If you want defense-in-depth, you can enable RLS and add
-- permissive policies later without changing the app code.
-- ============================================================

create extension if not exists pgcrypto; -- for gen_random_uuid()

-- ---------------------------------------------------------------
-- USERS
-- ---------------------------------------------------------------
create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text unique not null,
  password_hash text not null,
  role text not null default 'user' check (role in ('user', 'admin')),
  status text not null default 'active' check (status in ('active', 'suspended')),
  eco_points integer not null default 0,
  streak_days integer not null default 0,
  location text,
  created_at timestamptz not null default now(),
  last_login_at timestamptz
);

-- ---------------------------------------------------------------
-- WASTE CATEGORIES (segregation guide reference data)
-- ---------------------------------------------------------------
create table if not exists waste_categories (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  type text unique not null check (type in ('compostable', 'recyclable', 'landfill', 'hazardous')),
  description text not null,
  instructions text not null,
  examples text[] not null default '{}',
  created_at timestamptz not null default now()
);

-- ---------------------------------------------------------------
-- WASTE CLASSIFICATIONS (AI classifier history)
-- ---------------------------------------------------------------
create table if not exists waste_classifications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  image_url text,
  predicted_category text not null,
  confidence numeric(5, 2),
  created_at timestamptz not null default now()
);

create index if not exists idx_classifications_user on waste_classifications(user_id);

-- ---------------------------------------------------------------
-- COMPOST ENTRIES
-- ---------------------------------------------------------------
create table if not exists compost_entries (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  classification_id uuid references waste_classifications(id) on delete set null,
  description text not null,
  quantity_kg numeric(6, 2) not null default 0,
  entry_date date not null default current_date,
  created_at timestamptz not null default now()
);

create index if not exists idx_compost_user on compost_entries(user_id);

-- ---------------------------------------------------------------
-- EDUCATIONAL CONTENT (Learning Center)
-- `title` is unique purely so the seed data below is safe to re-run;
-- drop the constraint if you need duplicate titles later.
-- ---------------------------------------------------------------
create table if not exists educational_content (
  id uuid primary key default gen_random_uuid(),
  title text unique not null,
  body text default '',
  excerpt text default '',
  category text not null,
  minutes integer not null default 3,
  status text not null default 'draft' check (status in ('draft', 'published')),
  created_by uuid references users(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ---------------------------------------------------------------
-- ACHIEVEMENTS + USER_ACHIEVEMENTS (Rewards)
-- ---------------------------------------------------------------
create table if not exists achievements (
  id uuid primary key default gen_random_uuid(),
  name text unique not null,
  description text default '',
  icon text default 'star',
  criteria jsonb not null default '{}', -- e.g. {"type": "streak_days", "value": 7}
  points_value integer not null default 0
);

create table if not exists user_achievements (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id) on delete cascade,
  achievement_id uuid not null references achievements(id) on delete cascade,
  earned_at timestamptz not null default now(),
  unique (user_id, achievement_id)
);

-- ============================================================
-- SEED DATA
-- Matches the categories/badges/articles the frontend (Phase 2)
-- was designed around, so the UI behaves the same once this real
-- backend replaces the mock data layer.
-- ============================================================

insert into waste_categories (name, type, description, instructions, examples) values
('Compostable', 'compostable',
 'Organic matter that breaks down naturally and can be composted at home or through municipal collection.',
 'Collect in a lined bin, keep moist but not wet, and turn regularly if home composting. Avoid meat and dairy in home bins.',
 array['Fruit peels', 'Vegetable scraps', 'Coffee grounds', 'Eggshells', 'Dry leaves', 'Tea bags']),
('Recyclable', 'recyclable',
 'Materials that can be reprocessed into new products instead of going to landfill.',
 'Rinse containers before disposal. Flatten cardboard and plastic bottles to save space. Keep separate from wet waste.',
 array['Plastic bottles', 'Glass jars', 'Cardboard', 'Aluminum cans', 'Newspaper']),
('Landfill / Non-biodegradable', 'landfill',
 'Waste that cannot be composted or recycled and must go to general landfill collection.',
 'Minimize where possible. Keep dry and separate from recyclables and organics to avoid contamination.',
 array['Styrofoam', 'Multi-layer packaging', 'Broken ceramics', 'Certain plastics (#7)']),
('Hazardous', 'hazardous',
 'Items requiring special handling due to chemical, biological, or safety risk.',
 'Never mix with regular trash. Take to a designated hazardous waste collection point or scheduled pickup.',
 array['Batteries', 'Electronics', 'Paint cans', 'Medical waste', 'Light bulbs'])
on conflict (type) do nothing;

-- Achievement criteria types the backend can check automatically today:
--   streak_days, classifications_count, compost_entries_count
-- `quiz_completions` and `leaderboard_rank` are seeded for the roadmap
-- (Learning Center quizzes / live leaderboard rank aren't built yet) —
-- they simply won't auto-award until that logic exists. See
-- services/points_service.check_and_award_achievements().
insert into achievements (name, description, icon, criteria, points_value) values
('7-Day Streak', 'Log compost 7 days in a row', 'flame', '{"type": "streak_days", "value": 7}', 50),
('30-Day Streak', 'Log compost 30 days in a row', 'flame', '{"type": "streak_days", "value": 30}', 200),
('50 Items Sorted', 'Classify 50 waste items', 'leaf', '{"type": "classifications_count", "value": 50}', 100),
('200 Items Sorted', 'Classify 200 waste items', 'leaf', '{"type": "classifications_count", "value": 200}', 300),
('Compost Starter', 'Log your first compost entry', 'seedling', '{"type": "compost_entries_count", "value": 1}', 10),
('Compost Master', 'Log 100 compost entries', 'seedling', '{"type": "compost_entries_count", "value": 100}', 400),
('Quiz Whiz', 'Complete 10 Learning Center quizzes', 'book', '{"type": "quiz_completions", "value": 10}', 100),
('Community Leader', 'Reach the top 3 of the leaderboard', 'star', '{"type": "leaderboard_rank", "value": 3}', 150)
on conflict (name) do nothing;

insert into educational_content (title, category, minutes, excerpt, status) values
('Compost Balance 101: Greens vs Browns', 'Composting', 4, 'Understand the ratio that keeps your compost pile healthy and odor-free.', 'published'),
('5 Common Segregation Mistakes', 'Segregation', 3, 'Small errors that contaminate an entire batch of recycling — and how to avoid them.', 'published'),
('Turning Kitchen Scraps Into Soil', 'Composting', 6, 'A beginner-friendly walkthrough of home composting, start to finish.', 'published'),
('What Actually Happens to Recycled Plastic?', 'Recycling', 5, 'A look at the journey your plastic bottle takes after the blue bin.', 'published'),
('Reducing Food Waste at Home', 'Reduction', 4, 'Practical habits that cut food waste before it ever needs sorting.', 'published'),
('Hazardous Waste: What Not To Do', 'Safety', 3, 'Batteries, e-waste, and chemicals need special handling — here is why.', 'draft')
on conflict (title) do nothing;

-- ============================================================
-- OPTIONAL: create a demo admin account.
-- The password_hash below is NOT valid — you cannot log in with it.
-- Easiest path: register normally through POST /api/auth/register,
-- then run the UPDATE below to promote that account to admin.
-- ============================================================
-- update users set role = 'admin' where email = 'you@example.com';
