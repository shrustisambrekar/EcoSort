-- ============================================================
-- EcoSort — Phase 6 Admin Panel Migration
-- ------------------------------------------------------------
-- Run this in your Supabase SQL Editor to add admin moderation columns
-- and reward redemption management tables.
-- ============================================================

-- Add approval & category override columns to waste_classifications
ALTER TABLE waste_classifications
ADD COLUMN IF NOT EXISTS actual_category TEXT,
ADD COLUMN IF NOT EXISTS status TEXT DEFAULT 'approved',
ADD COLUMN IF NOT EXISTS location TEXT;

-- Add approval & photo columns to compost_entries
ALTER TABLE compost_entries
ADD COLUMN IF NOT EXISTS photo_url TEXT,
ADD COLUMN IF NOT EXISTS status TEXT DEFAULT 'approved';

-- Create rewards table
CREATE TABLE IF NOT EXISTS rewards (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  description TEXT DEFAULT '',
  type TEXT NOT NULL DEFAULT 'coupon',
  points_required INTEGER NOT NULL DEFAULT 100,
  code TEXT,
  stock INTEGER NOT NULL DEFAULT 100,
  status TEXT NOT NULL DEFAULT 'active',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Create reward_redemptions table
CREATE TABLE IF NOT EXISTS reward_redemptions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  reward_id UUID REFERENCES rewards(id) ON DELETE SET NULL,
  reward_title TEXT NOT NULL,
  points_spent INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'pending',
  redemption_code TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Create user_reports table
CREATE TABLE IF NOT EXISTS user_reports (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  description TEXT,
  status TEXT NOT NULL DEFAULT 'pending',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
