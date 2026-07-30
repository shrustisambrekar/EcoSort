-- ============================================================
-- EcoSort — Phase 4 migration (AI classifier integration)
-- ------------------------------------------------------------
-- Run this in the Supabase SQL Editor AFTER database/schema.sql.
-- It only ADDS nullable columns to the existing waste_classifications
-- table — nothing here drops or alters an existing column, so every
-- Phase 3 query/model keeps working unchanged.
-- ============================================================

alter table waste_classifications
  add column if not exists detailed_category text,        -- fine-grained label, e.g. "Fruit Peels" (predicted_category stays the coarse type: compostable/recyclable/landfill/hazardous)
  add column if not exists image_filename text,             -- stored filename, as distinct from the full image_url already saved
  add column if not exists biodegradable boolean,
  add column if not exists compostable boolean,
  add column if not exists estimated_compost_time text,
  add column if not exists disposal_instruction text;
