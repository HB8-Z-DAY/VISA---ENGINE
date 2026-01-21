# Database Migrations

This directory contains SQL migrations for the Visa Engine HR Dashboard.

## How to Apply Migrations

### Step 1: Access Supabase SQL Editor

1. Go to [Supabase Dashboard](https://supabase.com/dashboard)
2. Select your project: `brhyunfnfettqghnbeiw`
3. Navigate to **SQL Editor** in the left sidebar
4. Click **New Query**

### Step 2: Run Migration 001

1. Open `001_create_hr_dashboard_schema.sql`
2. Copy the entire contents
3. Paste into the Supabase SQL Editor
4. Click **Run** (or press `Ctrl+Enter`)
5. Verify success: You should see "Success. No rows returned"

### Step 3: Enable Email Authentication

1. Go to **Authentication** > **Providers** in Supabase Dashboard
2. Enable **Email** provider
3. Configure email settings:
   - Enable email confirmations (optional for MVP)
   - Set up email templates (can use default)

### Step 4: Verify Tables Created

Run this query in SQL Editor to verify:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name IN ('employers', 'candidates', 'sessions');
```

You should see 3 rows returned.

## Migration Files

| File | Description | Status |
|------|-------------|--------|
| `001_create_hr_dashboard_schema.sql` | Creates employers, candidates, and sessions tables | ✅ Ready |

## Database Schema Overview

### Tables

1. **employers** - Company accounts managing multiple candidates
2. **candidates** - Individual visa applicants linked to employers
3. **sessions** - Application sessions (migrated from file-based storage)

### Key Features

- **Auto-syncing**: Candidate status automatically updates when session status changes
- **Row Level Security (RLS)**: Employers can only access their own data
- **Audit trails**: All tables have `created_at`, `updated_at` timestamps
- **Soft deletes**: Records marked as deleted instead of removed
- **Performance indexes**: Optimized for dashboard queries

## Next Steps

After applying migrations:

1. Set up Supabase client in Next.js (see `frontend/README.md`)
2. Create employer registration/login API routes
3. Migrate existing sessions from `backend/sessions/*.json` to database
4. Update backend to use database instead of file system
