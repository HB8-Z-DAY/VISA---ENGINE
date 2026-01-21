-- Verify RLS policies exist
SELECT
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE tablename IN ('employers', 'candidates', 'sessions')
ORDER BY tablename, policyname;
