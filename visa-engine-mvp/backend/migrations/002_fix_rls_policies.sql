-- ============================================================
-- MIGRATION 002: Fix Row Level Security Policies
-- ============================================================
-- Description: Updates RLS policies to allow user registration
-- Issue: New users can't insert their employer profile during signup
-- ============================================================

-- Drop existing policies
DROP POLICY IF EXISTS employers_own_data ON employers;
DROP POLICY IF EXISTS employers_own_candidates ON candidates;
DROP POLICY IF EXISTS employers_own_sessions ON sessions;

-- ============================================================
-- EMPLOYERS TABLE POLICIES
-- ============================================================

-- Allow users to insert their own employer record during registration
CREATE POLICY employers_insert_own ON employers
    FOR INSERT
    WITH CHECK (auth.uid() = id);

-- Allow users to view their own employer record
CREATE POLICY employers_select_own ON employers
    FOR SELECT
    USING (auth.uid() = id);

-- Allow users to update their own employer record
CREATE POLICY employers_update_own ON employers
    FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- Allow users to delete their own employer record (soft delete)
CREATE POLICY employers_delete_own ON employers
    FOR DELETE
    USING (auth.uid() = id);

-- ============================================================
-- CANDIDATES TABLE POLICIES
-- ============================================================

-- Allow employers to insert candidates for themselves
CREATE POLICY candidates_insert_own ON candidates
    FOR INSERT
    WITH CHECK (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ));

-- Allow employers to select their own candidates
CREATE POLICY candidates_select_own ON candidates
    FOR SELECT
    USING (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ));

-- Allow employers to update their own candidates
CREATE POLICY candidates_update_own ON candidates
    FOR UPDATE
    USING (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ))
    WITH CHECK (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ));

-- Allow employers to delete their own candidates
CREATE POLICY candidates_delete_own ON candidates
    FOR DELETE
    USING (employer_id IN (
        SELECT id FROM employers WHERE auth.uid() = id
    ));

-- ============================================================
-- SESSIONS TABLE POLICIES
-- ============================================================

-- Allow insert for sessions linked to employer's candidates
CREATE POLICY sessions_insert_for_candidates ON sessions
    FOR INSERT
    WITH CHECK (
        session_id IN (
            SELECT session_id FROM candidates
            WHERE employer_id IN (
                SELECT id FROM employers WHERE auth.uid() = id
            )
        )
        OR
        -- Also allow inserts for new sessions (not yet linked to candidates)
        session_id NOT IN (SELECT session_id FROM candidates WHERE session_id IS NOT NULL)
    );

-- Allow select for sessions linked to employer's candidates
CREATE POLICY sessions_select_for_candidates ON sessions
    FOR SELECT
    USING (
        session_id IN (
            SELECT session_id FROM candidates
            WHERE employer_id IN (
                SELECT id FROM employers WHERE auth.uid() = id
            )
        )
    );

-- Allow update for sessions linked to employer's candidates
CREATE POLICY sessions_update_for_candidates ON sessions
    FOR UPDATE
    USING (
        session_id IN (
            SELECT session_id FROM candidates
            WHERE employer_id IN (
                SELECT id FROM employers WHERE auth.uid() = id
            )
        )
    )
    WITH CHECK (
        session_id IN (
            SELECT session_id FROM candidates
            WHERE employer_id IN (
                SELECT id FROM employers WHERE auth.uid() = id
            )
        )
    );

-- ============================================================
-- TESTING
-- ============================================================
-- Run this to verify policies work:
/*
-- 1. Register a new user via the app
-- 2. Check if employer record was created
SELECT * FROM employers WHERE email = 'test@example.com';

-- 3. Create a candidate
-- (Use the app or insert manually)

-- 4. Verify RLS is working
-- Try to select another employer's data (should return empty)
SELECT * FROM employers WHERE id != auth.uid();
*/
