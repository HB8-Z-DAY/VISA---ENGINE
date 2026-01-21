-- ============================================================
-- MIGRATION 001: HR Dashboard Schema
-- ============================================================
-- Description: Creates tables for employer accounts, candidates,
--              and migrates session storage from files to database
-- Created: 2025-12-31
-- ============================================================

-- Enable UUID extension if not already enabled
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- For text search

-- ============================================================
-- TABLE: employers
-- ============================================================
-- Stores company accounts that manage multiple candidates
CREATE TABLE IF NOT EXISTS employers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- Company Information
    company_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,

    -- German company registration
    betriebsnummer TEXT,           -- German company registration number

    -- Address
    address_street TEXT,
    address_city TEXT,
    address_postal_code TEXT,
    address_country TEXT DEFAULT 'Deutschland',

    -- Contact Information
    contact_person TEXT,
    contact_phone TEXT,

    -- Plan & Billing
    plan_type TEXT DEFAULT 'per_hire' CHECK (plan_type IN ('per_hire', 'annual', 'enterprise')),
    plan_status TEXT DEFAULT 'active' CHECK (plan_status IN ('active', 'suspended', 'cancelled')),
    plan_expires_at TIMESTAMP WITH TIME ZONE,

    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE,

    -- Settings (JSON for flexibility)
    settings JSONB DEFAULT '{}'::jsonb,

    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Index for fast email lookups
CREATE INDEX IF NOT EXISTS idx_employers_email ON employers(email) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_employers_company_name ON employers(company_name) WHERE deleted_at IS NULL;

COMMENT ON TABLE employers IS 'Companies that use the platform to manage Blue Card applications for their candidates';

-- ============================================================
-- TABLE: sessions
-- ============================================================
-- Migrates file-based session storage to database
-- This replaces the JSON files in backend/sessions/
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID UNIQUE NOT NULL DEFAULT uuid_generate_v4(), -- Legacy compatibility

    -- Session Status
    status TEXT DEFAULT 'created' CHECK (status IN (
        'created',
        'upload',
        'uploaded',
        'extracting',
        'extracted',
        'validating',
        'university_validated',
        'eligibility_checking',
        'eligibility_checked',
        'eligible',
        'not_eligible',
        'payment_pending',
        'paid',
        'complete',
        'expired',
        'failed'
    )),

    -- File Upload Data
    files_uploaded TEXT[] DEFAULT '{}',                    -- ['passport', 'diploma', 'contract']
    file_paths JSONB DEFAULT '{}'::jsonb,                  -- {"passport": "path", "diploma": "path", ...}

    -- Extracted Data (from GPT-4 Vision)
    extracted_data JSONB DEFAULT '{}'::jsonb,              -- Full extraction results
    confidence_scores JSONB DEFAULT '{}'::jsonb,           -- Confidence for each extraction

    -- University Validation
    university_matches JSONB DEFAULT '[]'::jsonb,          -- Anabin search results
    selected_university JSONB,                             -- User-selected university

    -- Eligibility Check
    eligibility_result JSONB,                              -- Full eligibility check results
    eligibility_passed BOOLEAN,                            -- Quick lookup

    -- Payment Data
    payment_status TEXT DEFAULT 'unpaid' CHECK (payment_status IN ('unpaid', 'pending', 'paid', 'failed', 'refunded')),
    payment_amount INTEGER DEFAULT 50000,                  -- 500.00 EUR in cents
    payment_currency TEXT DEFAULT 'EUR',
    stripe_session_id TEXT,
    stripe_payment_intent_id TEXT,
    paid_at TIMESTAMP WITH TIME ZONE,

    -- PDF Generation
    pdf_generated BOOLEAN DEFAULT FALSE,
    pdf_path TEXT,
    pdf_generated_at TIMESTAMP WITH TIME ZONE,

    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT (NOW() + INTERVAL '7 days'),

    -- Metadata
    metadata JSONB DEFAULT '{}'::jsonb,                    -- Any additional data

    -- IP and User Agent (for analytics)
    client_ip INET,
    user_agent TEXT
);

-- Indexes for sessions
CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON sessions(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_stripe_session_id ON sessions(stripe_session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON sessions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);

COMMENT ON TABLE sessions IS 'Application sessions for Blue Card visa processing';

-- ============================================================
-- TABLE: candidates
-- ============================================================
-- Links candidates to employer accounts and tracks their progress
CREATE TABLE IF NOT EXISTS candidates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- Relationships
    employer_id UUID NOT NULL REFERENCES employers(id) ON DELETE CASCADE,
    session_id UUID UNIQUE REFERENCES sessions(session_id) ON DELETE SET NULL,

    -- Candidate Identity (cached from session for quick display)
    candidate_name TEXT NOT NULL,
    candidate_email TEXT,

    -- Job Information (cached from session)
    job_title TEXT,
    nationality TEXT,

    -- Status (derived from session, cached for performance)
    status TEXT DEFAULT 'created' CHECK (status IN (
        'created',
        'upload',
        'uploading',
        'extracting',
        'validating',
        'eligible',
        'not_eligible',
        'payment_pending',
        'paid',
        'complete',
        'failed'
    )),

    -- Display Status for HR Dashboard
    display_status TEXT,                    -- German translation for UI

    -- Quick Stats (for dashboard performance)
    university_name TEXT,
    university_anabin_status TEXT,          -- H+, H-, etc.
    salary_amount NUMERIC(10, 2),
    eligibility_passed BOOLEAN,

    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,  -- When status became 'complete'

    -- Notes (HR can add internal notes)
    notes TEXT,
    internal_metadata JSONB DEFAULT '{}'::jsonb,

    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for candidates
CREATE INDEX IF NOT EXISTS idx_candidates_employer_id ON candidates(employer_id) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_candidates_session_id ON candidates(session_id);
CREATE INDEX IF NOT EXISTS idx_candidates_status ON candidates(status) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_candidates_created_at ON candidates(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_candidates_employer_status ON candidates(employer_id, status) WHERE deleted_at IS NULL;

COMMENT ON TABLE candidates IS 'Candidates managed by employers for Blue Card visa applications';

-- ============================================================
-- TRIGGER: Update updated_at timestamp
-- ============================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to all tables
CREATE TRIGGER update_employers_updated_at
    BEFORE UPDATE ON employers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sessions_updated_at
    BEFORE UPDATE ON sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidates_updated_at
    BEFORE UPDATE ON candidates
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- FUNCTION: Sync candidate status from session
-- ============================================================
-- Automatically updates candidate status when session status changes
CREATE OR REPLACE FUNCTION sync_candidate_status()
RETURNS TRIGGER AS $$
BEGIN
    -- Update candidate status based on session status
    UPDATE candidates
    SET
        status = CASE
            WHEN NEW.status IN ('created', 'upload', 'uploaded') THEN 'upload'
            WHEN NEW.status IN ('extracting', 'extracted', 'validating') THEN 'extracting'
            WHEN NEW.status IN ('university_validated', 'eligibility_checking') THEN 'validating'
            WHEN NEW.status = 'eligibility_checked' AND NEW.eligibility_passed = TRUE THEN 'eligible'
            WHEN NEW.status = 'not_eligible' OR NEW.eligibility_passed = FALSE THEN 'not_eligible'
            WHEN NEW.status IN ('payment_pending') THEN 'payment_pending'
            WHEN NEW.status IN ('paid') THEN 'paid'
            WHEN NEW.status IN ('complete') THEN 'complete'
            WHEN NEW.status IN ('failed') THEN 'failed'
            ELSE status
        END,
        display_status = CASE
            WHEN NEW.status IN ('created', 'upload', 'uploaded') THEN 'Upload ausstehend'
            WHEN NEW.status IN ('extracting', 'extracted') THEN 'Wird verarbeitet'
            WHEN NEW.status IN ('validating', 'university_validated', 'eligibility_checking') THEN 'In Prüfung'
            WHEN NEW.status = 'eligibility_checked' AND NEW.eligibility_passed = TRUE THEN 'Bereit zur Zahlung'
            WHEN NEW.status = 'not_eligible' OR NEW.eligibility_passed = FALSE THEN 'Nicht berechtigt'
            WHEN NEW.status IN ('payment_pending') THEN 'Zahlung ausstehend'
            WHEN NEW.status IN ('paid') THEN 'Bezahlt'
            WHEN NEW.status IN ('complete') THEN 'Fertig'
            WHEN NEW.status IN ('failed') THEN 'Fehlgeschlagen'
            ELSE display_status
        END,
        completed_at = CASE
            WHEN NEW.status = 'complete' AND completed_at IS NULL THEN NOW()
            ELSE completed_at
        END,
        -- Update cached fields from session
        university_name = COALESCE(
            (NEW.selected_university->>'name')::TEXT,
            university_name
        ),
        university_anabin_status = COALESCE(
            (NEW.selected_university->>'status')::TEXT,
            university_anabin_status
        ),
        salary_amount = COALESCE(
            (NEW.extracted_data->'contract'->>'salary')::NUMERIC,
            salary_amount
        ),
        eligibility_passed = COALESCE(
            NEW.eligibility_passed,
            eligibility_passed
        ),
        candidate_email = COALESCE(
            (NEW.extracted_data->'passport'->>'email')::TEXT,
            candidate_email
        )
    WHERE session_id = NEW.session_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER sync_candidate_from_session
    AFTER UPDATE ON sessions
    FOR EACH ROW
    WHEN (OLD.status IS DISTINCT FROM NEW.status OR
          OLD.eligibility_passed IS DISTINCT FROM NEW.eligibility_passed OR
          OLD.selected_university IS DISTINCT FROM NEW.selected_university)
    EXECUTE FUNCTION sync_candidate_status();

-- ============================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================
-- Enable RLS on tables
ALTER TABLE employers ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;

-- Employers can only see their own data
CREATE POLICY employers_own_data ON employers
    FOR ALL
    USING (auth.uid() = id);

-- Employers can only see their own candidates
CREATE POLICY employers_own_candidates ON candidates
    FOR ALL
    USING (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ));

-- Employers can only see sessions linked to their candidates
CREATE POLICY employers_own_sessions ON sessions
    FOR ALL
    USING (session_id IN (
        SELECT session_id FROM candidates WHERE employer_id IN (
            SELECT id FROM employers WHERE auth.uid() = id
        )
    ));

-- Service role can bypass RLS (for backend operations)
-- This is already handled by Supabase service_role key

-- ============================================================
-- HELPER FUNCTIONS
-- ============================================================

-- Get employer dashboard stats
CREATE OR REPLACE FUNCTION get_employer_stats(employer_uuid UUID)
RETURNS TABLE (
    total_candidates BIGINT,
    complete_candidates BIGINT,
    in_progress_candidates BIGINT,
    not_eligible_candidates BIGINT,
    total_paid NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*)::BIGINT as total_candidates,
        COUNT(*) FILTER (WHERE c.status = 'complete')::BIGINT as complete_candidates,
        COUNT(*) FILTER (WHERE c.status IN ('upload', 'extracting', 'validating', 'eligible', 'payment_pending', 'paid'))::BIGINT as in_progress_candidates,
        COUNT(*) FILTER (WHERE c.status = 'not_eligible')::BIGINT as not_eligible_candidates,
        COALESCE(SUM(s.payment_amount) FILTER (WHERE s.payment_status = 'paid'), 0)::NUMERIC / 100 as total_paid
    FROM candidates c
    LEFT JOIN sessions s ON c.session_id = s.session_id
    WHERE c.employer_id = employer_uuid
      AND c.deleted_at IS NULL;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- SEED DATA (Development Only)
-- ============================================================
-- Uncomment to create test employer account
/*
INSERT INTO employers (
    company_name,
    email,
    betriebsnummer,
    address_street,
    address_city,
    address_postal_code,
    contact_person
) VALUES (
    'TechStartup GmbH',
    'hr@techstartup.de',
    'BN-12345678',
    'Hauptstraße 123',
    'Berlin',
    '10115',
    'Max Mustermann'
) ON CONFLICT (email) DO NOTHING;
*/

-- ============================================================
-- MIGRATION NOTES
-- ============================================================
-- 1. Run this migration in Supabase SQL Editor
-- 2. Set up Supabase Auth with email/password provider
-- 3. Migrate existing JSON sessions from backend/sessions/ to sessions table
-- 4. Update backend code to use database instead of file system
-- 5. Enable Email Auth in Supabase Dashboard > Authentication > Providers
