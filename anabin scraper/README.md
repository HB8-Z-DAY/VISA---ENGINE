# Anabin University Scraper

A production-grade scraper for the Anabin university database, designed to build a local mirror of all ~25,000 institutions for instant verification.

## Features
- **Robustness**: Uses Playwright to handle dynamic JS content.
- **Reliability**: Isolated browser sessions per country to prevent memory leaks/crashes.
- **Speed**: Optimizes pagination to fetch 100 records per page.
- **Data Integrity**: Upserts records to Supabase to avoid duplicates.
- **Smart Matching**: Fuzzy matches country names to handle UI inconsistencies.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Database Setup (Supabase)**
   Run the SQL from `schema.sql` in your Supabase SQL Editor to create the `institutions` table.

3. **Configuration**
   Create a `.env` file with your credentials:
   ```
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-service-role-key
   ```

## Usage

Run the main scraper:
```bash
python anabin_scraper.py
```

The script will:
1. Iterate through the curated list of 176 countries.
2. For each country:
   - Launch a fresh browser instance.
   - Scrape all universities.
   - Save to Supabase in batches of 500.
   - Close the browser.
3. Log progress to `scraper.log` and console.

## Troubleshooting

- **Crash Recovery**: If the script stops, simply run it again. It uses `UPSERT` so it won't duplicate data. You can comment out already-finished countries in `COUNTRIES_LIST` in `anabin_scraper.py` to save time.
- **Missing Countries**: Check `scraper.log` for "NOT FOUND". The script tries to match case-insensitively.

## Files
- `anabin_scraper.py`: Main logic.
- `schema.sql`: Database structure.
- `page_inspector.py`: Utility to debug selectors.
