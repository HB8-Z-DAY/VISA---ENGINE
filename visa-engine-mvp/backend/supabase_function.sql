-- ============================================================
-- SUPABASE RPC FUNCTION: search_universities
-- ============================================================
-- This function performs fuzzy search on university names using
-- PostgreSQL's pg_trgm (trigram) extension for similarity matching
--
-- Usage from Python:
--   supabase.rpc('search_universities', {
--       'search_name': 'MIT',
--       'search_country': 'USA',
--       'result_limit': 5
--   })
-- ============================================================

CREATE OR REPLACE FUNCTION search_universities(
    search_name TEXT,
    search_country TEXT DEFAULT NULL,
    result_limit INT DEFAULT 5
)
RETURNS TABLE (
    id BIGINT,
    name TEXT,
    city TEXT,
    country TEXT,
    status TEXT,
    institution_type TEXT,
    confidence FLOAT
) AS $$
BEGIN
    IF search_country IS NULL THEN
        -- Search without country filter
        RETURN QUERY
        SELECT
            i.id,
            i.name,
            i.city,
            i.country,
            i.status,
            i.institution_type,
            similarity(i.name, search_name) as confidence
        FROM institutions i
        WHERE similarity(i.name, search_name) > 0.3
        ORDER BY similarity(i.name, search_name) DESC
        LIMIT result_limit;
    ELSE
        -- Search with country filter
        RETURN QUERY
        SELECT
            i.id,
            i.name,
            i.city,
            i.country,
            i.status,
            i.institution_type,
            similarity(i.name, search_name) as confidence
        FROM institutions i
        WHERE i.country = search_country
          AND similarity(i.name, search_name) > 0.3
        ORDER BY similarity(i.name, search_name) DESC
        LIMIT result_limit;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- TEST THE FUNCTION
-- ============================================================
-- Run this to verify it works:
-- SELECT * FROM search_universities('Massachusetts Institute of Technology', 'USA', 5);
-- SELECT * FROM search_universities('IIT', 'Indien', 10);
-- SELECT * FROM search_universities('Technical University Munich', NULL, 5);
