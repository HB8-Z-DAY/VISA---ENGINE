<p align="center">
  <img src="docs/assets/banner.svg" alt="VISA ENGINE: three documents in, a German Blue Card eligibility verdict out." width="100%">
</p>

<h3 align="center">Three documents in. A Blue Card eligibility verdict out.</h3>

<p align="center">
  A working prototype that reads a passport, a diploma and an employment contract,<br>
  checks the university against a scraped mirror of Germany's Anabin register,<br>
  runs five eligibility rules, and gates a generated German application PDF behind payment.<br>
  <sub>Built by <a href="https://github.com/heman-B"><b>Heman Bonjaq</b></a></sub>
</p>

<p align="center">
  <img alt="Status: prototype" src="https://img.shields.io/badge/status-prototype-F59E0B">
  <img alt="Python" src="https://img.shields.io/badge/python-3-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI 0.128.0" src="https://img.shields.io/badge/FastAPI-0.128.0-009688?logo=fastapi&logoColor=white">
  <img alt="Next.js 16.1.1" src="https://img.shields.io/badge/Next.js-16.1.1-000000?logo=nextdotjs&logoColor=white">
  <img alt="React 19.2.3" src="https://img.shields.io/badge/React-19.2.3-61DAFB?logo=react&logoColor=black">
  <img alt="TypeScript 5" src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white">
</p>

> [!WARNING]
> **Not legal advice.** VISA ENGINE is a software experiment. It does not decide whether anyone is entitled to a German Blue Card, and nothing it prints is a legal opinion. Eligibility rules, salary thresholds and required documents are set by German and EU law and applied by the competent authority (Ausländerbehörde). Always check the current official requirements yourself, or ask a qualified immigration lawyer, before relying on any output. This project is not affiliated with Anabin, the KMK, or any government body.

## Why it exists

A Blue Card application is a paper chase: collect the documents, confirm the degree is recognised, compare the salary with a yearly threshold, fill in German forms. It is slow, error-prone work, usually done by hand or paid for by the hour.

This repository asks how much of that chain can be automated, and answers it in code: extraction, a university lookup, a rule engine, a payment gate and a document generator. It is a prototype that proves the pipeline, not a service that has processed real applications or shortened any wait. The motivation is the problem; no outcome is claimed.

## How it works

```mermaid
flowchart LR
    U["Upload<br/>passport, diploma, contract<br/>PDF / JPG / PNG"] --> X{"Text layer<br/>in the PDF?"}
    X -- "yes" --> T["pdfplumber text"]
    X -- "no: under 50 chars<br/>passport and diploma" --> V["Render page at 300 DPI<br/>to an image"]
    T --> G["gpt-4o-mini<br/>structured JSON + confidence"]
    V --> G
    G --> A["Anabin match<br/>pg_trgm fuzzy search"]
    A --> R["Five eligibility checks"]
    R --> P["Stripe Checkout"]
    P --> D["Paid and eligible:<br/>German application PDF"]
```

## What is worth a look

| | What the code does | Where |
|---|---|---|
| **Text first, vision as fallback** | Passport and diploma PDFs are read as text; if fewer than 50 characters come out, the page is rendered at 300 DPI and sent to a vision model instead. Output is JSON with a per-document confidence score (share of fields filled). The diploma prompt guards against a classic OCR slip ("Twenty Six" read as 2026). | [`ai_extractor.py`](visa-engine-mvp/backend/utils/ai_extractor.py) |
| **A queryable mirror of Anabin** | A Playwright scraper walks a list of 176 countries, one fresh browser per country, 100 rows per page, resumes from a CSV backup, retries three times and upserts to Postgres in batches of 500. The backend then fuzzy-matches the diploma's university with `pg_trgm` similarity, auto-selects at 0.9 and flags manual review below 0.7. | [`anabin-scraper/`](anabin-scraper/anabin_scraper.py), [`supabase_function.sql`](visa-engine-mvp/backend/supabase_function.sql), [`main.py`](visa-engine-mvp/backend/main.py) |
| **Rules are code, the AI is one vote** | Five checks must all pass: salary against a standard or shortage-occupation threshold, university status `H+` with match confidence of at least 0.7, degree level, contract of at least six months, and job-versus-degree relevance. Only the last one asks a model; the other four are plain functions, each returning a pass/fail with a human-readable reason. | [`blue_card_validator.py`](visa-engine-mvp/backend/utils/blue_card_validator.py) |
| **Money gate done carefully** | Stripe Checkout with a signature-verified webhook, an idempotency check so a replayed event cannot double-process, and a boot-time refusal to start in live mode with a test key. The download endpoint returns 403 until the session is paid and 400 until the eligibility check has passed. | [`main.py`](visa-engine-mvp/backend/main.py), [`payment_handler.py`](visa-engine-mvp/backend/utils/payment_handler.py), [`config.py`](visa-engine-mvp/backend/config.py) |
| **Employer dashboard with row-level security** | Supabase Auth, employer, candidate and session tables with RLS policies so an employer sees only its own candidates, a trigger that syncs candidate status from session status, and authenticated Next.js route handlers. | [`migrations/`](visa-engine-mvp/backend/migrations/001_create_hr_dashboard_schema.sql), [`api/candidates`](visa-engine-mvp/frontend/src/app/api/candidates/route.ts) |

Smaller details: an English-to-German country-name map matched to the values in the scraped data, so "India" finds "Indien" ([`main.py`](visa-engine-mvp/backend/main.py)); German date and currency formatting in the generated PDF; file type and size limits per document type ([`config.py`](visa-engine-mvp/backend/config.py)).

## API

All routes live in [`visa-engine-mvp/backend/main.py`](visa-engine-mvp/backend/main.py); interactive docs are served at `/docs` when the backend runs.

```
GET  /api/health
POST /api/upload/documents      passport, diploma, contract (multipart) -> session_id
POST /api/extract               { session_id }  -> extracted fields + confidence per document
POST /api/validate/university   { session_id }  -> Anabin matches, manual-review flag
POST /api/validate/eligibility  { session_id }  -> five checks, verdict, next steps
POST /api/payment/create-checkout   { session_id, success_url, cancel_url }
POST /api/payment/webhook       Stripe events (signature verified)
GET  /api/payment/status?session_id=...
GET  /api/session/{id}
GET  /api/download/{id}         paid and eligible sessions only
```

## Status, stated plainly

This is a prototype. I read every path below in the source; I did not run the stack for this README, so treat "works" as "implemented in code" until you run it.

**Implemented**
- Upload with type and size validation, session folders, JSON session metadata
- Extraction of passport, diploma and contract (PDF text, scanned-PDF and image paths)
- Anabin scraper, Postgres schema, trigram search function, university validation endpoint
- Five-check eligibility engine
- Stripe Checkout, webhook, payment-status fallback, paid-and-eligible download gate
- German application PDF and cover letter generation with ReportLab
- Employer registration, login, candidate list and detail pages on Supabase Auth

**Known gaps (the honest list)**
- **The browser flow is not wired end to end.** The review page computes its own three client-side checks instead of calling `/api/validate/eligibility`, and its checkout call omits the `success_url` and `cancel_url` the backend requires. The API chain above works step by step; the UI does not yet drive it through payment and download.
- **The PDF is a generated summary, not the official form.** [`pdf_generator.py`](visa-engine-mvp/backend/utils/pdf_generator.py) draws a one-page German application summary and a separate cover letter; the cover letter is not merged into the download. The official Berlin form is vendored in [`backend/forms/berlin/`](visa-engine-mvp/backend/forms/berlin) but is not filled by any code. The graduation-year field reads `graduation_date` while the extractor emits `graduation_year`, so that line does not populate from real extractions.
- **Thresholds are hard-coded to the 2024 values** (€45,300 / €41,041.80; 2026 is €50,700 / €45,934.20) ([`blue_card_validator.py`](visa-engine-mvp/backend/utils/blue_card_validator.py)). They change every year: update them before trusting any verdict. The shortage-occupation test is a keyword match on the job title, not an official occupation list. If the model call behind the relevance check fails, that check counts as passed with a "manual review recommended" note (it fails open).
- **Scanned contracts are not supported.** Contract PDFs need a text layer; only passports and diplomas fall back to vision.
- **Sessions are JSON files on disk**, identified by an unguessable UUID. An expiry timestamp is recorded but nothing deletes expired sessions or uploads, and there is no per-session authentication.
- **Personal data handling.** Uploaded documents are stored on the backend's disk and their text or images are sent to the OpenAI API for extraction. Server logs print snippets of model responses. Do not run it with real documents on a shared machine.
- **Tests are scripts, not a suite.** The `test_*.py` files run with plain `python`, import the whole package (so they need a configured `.env`), and one check calls the OpenAI API. There is no CI.
- **The landing page copy is placeholder marketing.** Its statistics and guarantees are not measured results of this project.
- `PyMuPDF`, needed for the scanned-PDF path, is imported but missing from `requirements.txt`; the quick start installs it.

## Quick start

You need a Supabase project (Postgres), an OpenAI API key and Stripe test keys. Python 3 and Node.js 20+ are assumed.

**1. Database.** In the Supabase SQL editor run [`anabin-scraper/schema.sql`](anabin-scraper/schema.sql), enable the `pg_trgm` extension, then run [`visa-engine-mvp/backend/supabase_function.sql`](visa-engine-mvp/backend/supabase_function.sql). For the employer dashboard also run the two files in [`visa-engine-mvp/backend/migrations/`](visa-engine-mvp/backend/migrations) (see its README).

**2. Fill the university table.** The scraper reads the public Anabin site, so run it politely and check the site's terms first. It takes a long time and is resumable.

```bash
cd anabin-scraper
pip install -r requirements.txt
playwright install chromium
# .env with SUPABASE_URL and SUPABASE_KEY (service-role key; see template.env.template)
python anabin_scraper.py
```

**3. Backend.**

```bash
cd visa-engine-mvp/backend
pip install -r requirements.txt PyMuPDF
# .env: OPENAI_API_KEY, SUPABASE_URL, SUPABASE_KEY, STRIPE_TEST_SECRET_KEY,
#       STRIPE_WEBHOOK_SECRET (for the webhook), FRONTEND_URL (optional)
python main.py          # http://localhost:8000/docs
```

**4. Frontend.**

```bash
cd visa-engine-mvp/frontend
npm install
# .env.local: NEXT_PUBLIC_API_URL, NEXT_PUBLIC_SUPABASE_URL,
#             NEXT_PUBLIC_SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY
npm run dev             # http://localhost:3000
```

Never commit `.env` files; they are git-ignored.

## Project structure

```
anabin-scraper/            Playwright scraper + Postgres schema for the Anabin register
docs/
  assets/banner.svg        README banner
  design/                  early dashboard design sketch (HTML)
  notes/                   working notes
visa-engine-mvp/
  backend/                 FastAPI app
    main.py                routes, country-name map
    config.py              env, limits, Stripe test/live guard
    supabase_function.sql  trigram search function
    migrations/            employer / candidate / session schema + RLS
    forms/berlin/          official Berlin form (not yet filled by code)
    utils/                 extraction, validation, Anabin client, payments, PDF, sessions
    test_*.py              script-style tests
  frontend/                Next.js app (upload, review, success, employer dashboard)
  test_*.py                manual API smoke scripts
template.env.template      Supabase variable template
```

## Tech

Python, FastAPI, Pydantic, OpenAI `gpt-4o-mini` (text and vision), pdfplumber, PyMuPDF, ReportLab, Playwright, Supabase (Postgres, `pg_trgm`, Auth, RLS), Stripe, Next.js 16, React 19, TypeScript, Tailwind CSS, Radix UI, React Hook Form, Zod, Framer Motion.

## Licence

No licence has been chosen yet, so the code is shared for reading and reference; all rights are reserved until one is added.

<br>

<p align="center">
  <sub><b>Built by <a href="https://github.com/heman-B">Heman Bonjaq</a></b></sub>
</p>
