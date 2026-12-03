
# ⚠️ Where is your data?

Currently, the scraper is configured to save data **ONLY to Supabase** (your cloud database).
It is **NOT** saving to a local file (like CSV or JSON) because you requested a "production-grade" setup with a database.

## Options:

### 1. Check Supabase (Recommended)
Go to your [Supabase Dashboard](https://supabase.com/dashboard/project/_/editor) -> **Table Editor** -> `institutions`.
You should see rows appearing there in real-time.

### 2. Enable Local Backup (CSV/JSON)
If you want a local file as well, I can add a small feature to save a `anabin_backup.csv` file alongside the database upload.

**Current Scraper Status:**
- It is running successfully!
- It has already finished: Afghanistan, Ägypten, Albanien, Angola, Antigua, Argentinien, Armenien, Aserbaidschan.
- It is currently processing **Äthiopien**.

**Do you want me to add a local CSV save feature so you can see the file on your Desktop?**
