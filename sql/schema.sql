-- =============================================================
-- Step 1 Schema – Supabase Postgres
-- Run this in the Supabase SQL Editor (or via psql).
-- =============================================================

-- UUID support (enabled by default in Supabase, but just in case)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =========================
-- CLIENTS
-- =========================
CREATE TABLE IF NOT EXISTS clients (
    slug              TEXT PRIMARY KEY,
    business_name     TEXT NOT NULL,
    system_prompt     TEXT NOT NULL,
    services          JSONB NOT NULL DEFAULT '[]',
    qualification_criteria JSONB NOT NULL DEFAULT '{}',
    cal_event_type_id TEXT,
    timezone          TEXT NOT NULL DEFAULT 'UTC',
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- =========================
-- LEADS
-- =========================
CREATE TABLE IF NOT EXISTS leads (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_slug           TEXT NOT NULL REFERENCES clients(slug),
    source_submission_id  TEXT UNIQUE NOT NULL,
    full_name             TEXT,
    contact_handle        TEXT,
    telegram_chat_id      BIGINT,
    service_requested     TEXT,
    status                TEXT NOT NULL DEFAULT 'new'
        CHECK (status IN ('new','qualifying','qualified','booked','disqualified')),
    qualification_notes   JSONB NOT NULL DEFAULT '{}',
    cal_booking_uid       TEXT,
    last_interaction_at   TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- =========================
-- MESSAGES
-- =========================
CREATE TABLE IF NOT EXISTS messages (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lead_id    UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    role       TEXT NOT NULL CHECK (role IN ('user','assistant')),
    content    TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- =========================
-- INDEXES
-- =========================
CREATE INDEX IF NOT EXISTS idx_leads_telegram_chat_id
    ON leads(telegram_chat_id);

CREATE INDEX IF NOT EXISTS idx_messages_lead_id_created
    ON messages(lead_id, created_at);

-- =========================
-- UPDATED_AT TRIGGER
-- =========================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS set_leads_updated_at ON leads;
CREATE TRIGGER set_leads_updated_at
    BEFORE UPDATE ON leads
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =========================
-- ROW-LEVEL SECURITY
-- =========================
-- n8n connects with the service_role key, which bypasses RLS.
-- These policies exist so RLS is ON (no accidental anon access).
ALTER TABLE clients  ENABLE ROW LEVEL SECURITY;
ALTER TABLE leads    ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;

CREATE POLICY "service_role full access" ON clients
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "service_role full access" ON leads
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "service_role full access" ON messages
    FOR ALL USING (true) WITH CHECK (true);

-- =========================
-- SEED: demo client
-- =========================
INSERT INTO clients (slug, business_name, system_prompt, services, qualification_criteria, timezone)
VALUES (
    'demo-roofing',
    'Apex Roofing Solutions',
    'You are a friendly, professional intake assistant for Apex Roofing Solutions, a residential and commercial roofing contractor in the Dallas-Fort Worth area. Qualify inbound leads by asking about their roofing needs, timeline, budget range, and property type. Be warm but efficient. If the prospect is qualified (owns property, real need, reasonable timeline), offer to book an inspection.',
    '["Roof Repair", "Full Roof Replacement", "Roof Inspection", "Storm Damage Assessment"]'::jsonb,
    '{"must_own_property": true, "service_area": "Dallas-Fort Worth metro", "min_timeline_days": 90, "needs_assessment": ["property_type", "roof_age", "urgency", "budget_range"]}'::jsonb,
    'America/Chicago'
)
ON CONFLICT (slug) DO NOTHING;
