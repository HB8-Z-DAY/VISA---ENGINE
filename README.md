# VISA ENGINE - AI-Powered Blue Card Application Platform

An intelligent system that automates German Blue Card visa applications using AI document extraction, university validation, and form generation. Built to reduce 9-month visa wait times to 6 weeks and replace €2,000-4,000 lawyer fees with automated processing.

## System Overview

This repository contains the complete VISA ENGINE platform, consisting of two interconnected components:

1. **Anabin University Scraper** - Data collection pipeline
2. **VISA Engine MVP** - AI-powered application automation

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    VISA ENGINE PLATFORM                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  1. DATA LAYER (Anabin Scraper)                             │
│     ├─ Web scraper (Playwright)                             │
│     ├─ 25,000+ universities from anabin.kmk.org             │
│     └─ PostgreSQL database (Supabase)                       │
│                          ↓                                    │
│  2. APPLICATION LAYER (VISA Engine MVP)                     │
│     ├─ Backend (FastAPI)                                    │
│     │   ├─ GPT-4 Vision document extraction                │
│     │   ├─ University validation (Anabin DB)               │
│     │   ├─ Blue Card eligibility checking                  │
│     │   └─ Payment processing (Stripe)                     │
│     │                                                        │
│     └─ Frontend (Next.js)                                   │
│         ├─ Document upload interface                        │
│         ├─ Real-time extraction feedback                    │
│         └─ Validation & review dashboard                    │
│                          ↓                                    │
│  3. OUTPUT                                                   │
│     └─ Generated Blue Card PDFs ready for submission        │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Part 1: Anabin University Scraper

A production-grade web scraper that builds a local mirror of Germany's official university recognition database (Anabin).

### Key Features

- **Robustness**: Playwright-based browser automation handles dynamic JavaScript content
- **Reliability**: Isolated browser sessions per country prevent memory leaks
- **Speed**: Optimized pagination (100 records/page)
- **Data Integrity**: Upsert operations prevent duplicates
- **Smart Matching**: Fuzzy country name matching

### Tech Stack

- Python 3.x
- Playwright (headless browser automation)
- Supabase (PostgreSQL database)
- Beautiful Soup (HTML parsing)

### Database Output

```sql
CREATE TABLE universities (
  id SERIAL PRIMARY KEY,
  institution_name VARCHAR(500) NOT NULL,
  location VARCHAR(200),           -- German country name
  recognition_status VARCHAR(10),  -- H+, H-, etc.
  created_at TIMESTAMP DEFAULT NOW()
);
```

**Recognition Status Codes:**
- `H+` = Hochschulabschluss anerkannt (University degree recognized)
- `H-` = Nicht als Hochschulabschluss anerkannt (Not recognized)
- `H+-` = Conditional recognition

### Setup & Usage

```bash
cd "anabin scraper"
pip install -r requirements.txt
playwright install chromium

# Configure credentials in .env (use template.env.template)
python anabin_scraper.py
```

**Output:** 25,000+ universities scraped and stored in Supabase for instant validation.

See [anabin scraper/README.md](anabin%20scraper/README.md) for detailed documentation.

---

## Part 2: VISA Engine MVP

The main application that automates Blue Card visa applications using AI-powered document extraction.

### Core Value Proposition

| Traditional Process | VISA Engine |
|---------------------|-------------|
| 9-month visa wait | 6 weeks (§81a accelerated) |
| €2,000-4,000 lawyer fees | €500-1,000 automated |
| Manual form filling (20+ pages) | AI-powered extraction |
| High error rates | 98%+ accuracy |

### Key Features

#### 1. **AI Document Extraction** (GPT-4 Vision)
- **Passport**: Name, DOB, nationality, passport number, expiry
- **Diploma**: University, degree level, field, graduation year
- **Employment Contract**: Employer, salary, job title, start date

**Smart PDF Handling:**
- Detects scanned vs text-based PDFs
- Converts scanned PDFs to images (300 DPI)
- Falls back to Vision API when text extraction fails
- Confidence scoring per field

#### 2. **University Validation**
- Cross-references extracted university against Anabin database
- Verifies German recognition status (H+)
- Country name translation (India → Indien)
- Fuzzy matching for name variations

#### 3. **Eligibility Validation**
- Blue Card salary threshold checking (€45,300 general, €41,041.80 IT/shortage)
- Degree recognition verification
- Job-degree field alignment (future)

#### 4. **Payment Integration**
- Stripe Checkout for payment processing
- Test mode ready
- Webhook handling for payment confirmation

### Tech Stack

**Backend:**
- FastAPI 0.128.0 (Python 3.13)
- OpenAI API 2.14.0 (GPT-4o-mini)
- Supabase 2.27.0 (PostgreSQL)
- Stripe 14.1.0 (Payments)
- PyMuPDF + pdfplumber (PDF processing)

**Frontend:**
- Next.js 16.1.1 (React 19.2.3)
- Radix UI (Accessible components)
- React Hook Form 7.69.0
- Lucide React (Icons)

### API Endpoints

```
POST /api/upload/documents      - Upload passport, diploma, contract
POST /api/extract                - Extract data with GPT-4 Vision
POST /api/validate/university    - Check Anabin database
POST /api/validate/eligibility   - Verify Blue Card criteria
POST /api/payment/create-checkout - Stripe payment
GET  /api/session/{id}           - Retrieve session data
GET  /api/health                 - Health check
```

### Project Structure

```
visa-engine-mvp/
├── backend/
│   ├── main.py                    # FastAPI app + routes
│   ├── config.py                  # Environment config
│   ├── utils/
│   │   ├── ai_extractor.py       # GPT-4 Vision logic
│   │   ├── anabin_validator.py   # University validation
│   │   ├── eligibility_validator.py
│   │   ├── file_handler.py
│   │   └── payment_handler.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/app/
│   │   ├── page.tsx              # Landing page
│   │   ├── upload/page.tsx       # Document upload
│   │   └── review/page.tsx       # Validation review
│   └── package.json
│
└── docs/
    ├── SETUP_INSTRUCTIONS.md
    ├── HR_DASHBOARD_GUIDE.md
    └── sprint_30k_clean.md       # Business roadmap
```

### Setup & Usage

#### Backend Setup

```bash
cd visa-engine-mvp/backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file with:
# OPENAI_API_KEY=sk-...
# SUPABASE_URL=https://...
# SUPABASE_KEY=...
# STRIPE_TEST_SECRET_KEY=sk_test_...

python main.py
# Runs at http://localhost:8000
```

#### Frontend Setup

```bash
cd visa-engine-mvp/frontend
npm install

# Create .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000

npm run dev
# Runs at http://localhost:3000
```

### User Flow

1. **Upload Documents**
   - User uploads passport, diploma, employment contract (PDF/image)

2. **AI Extraction**
   - GPT-4 Vision extracts all relevant fields
   - Returns confidence scores per document

3. **Validation**
   - University checked against Anabin database
   - Blue Card eligibility verified (salary, recognition status)

4. **Review**
   - User reviews extracted data
   - Warnings displayed for low confidence fields

5. **Payment** (Future)
   - Stripe checkout for €500-1,000

6. **PDF Generation** (Future)
   - Blue Card application form (20+ pages)
   - Employer declaration (EzB)
   - Power of attorney (§81a Vollmacht)

### Performance Metrics

| Document Type | Processing Time | Confidence |
|---------------|-----------------|------------|
| Scanned PDF Passport | ~8 seconds | 100% |
| Scanned PDF Diploma | ~8 seconds | 100% |
| Text-based Contract | ~3 seconds | 80-90% |
| JPG Image | ~10 seconds | 95% |

**API Cost per Hire:** ~€0.04 (GPT-4o-mini Vision + Text)

---

## Use Case Example

### Input Documents:
- Indian passport (scanned PDF)
- IIM Visakhapatnam Master's diploma (scanned PDF)
- German employment contract for Software Engineer (text PDF)

### AI Extraction Output:
```json
{
  "passport": {
    "name": "JOHN DOE",
    "date_of_birth": "1990-01-15",
    "nationality": "Indian",
    "passport_number": "J8369854",
    "expiry_date": "2030-12-31"
  },
  "diploma": {
    "university_name": "Indian Institute of Management Visakhapatnam",
    "degree_level": "Master",
    "field_of_study": "Business Administration",
    "graduation_year": 2016
  },
  "contract": {
    "employer": "TechVision Solutions GmbH",
    "salary_annual": 55000.00,
    "job_title": "Software-Entwickler"
  }
}
```

### Validation Results:
- ✅ University recognized (Anabin H+ status)
- ✅ Salary above threshold (€55,000 > €45,300)
- ✅ Eligible for Blue Card

### Output:
- Blue Card application PDF (ready for Ausländerbehörde)
- Employer declaration PDF
- §81a acceleration documents

---

## Security & Privacy

**Credentials Management:**
- All API keys stored in `.env` (not committed to git)
- Use `template.env.template` for reference
- Session-based file storage (isolated per user)

**Data Handling:**
- Uploaded documents stored temporarily in `backend/uploads/`
- Session cleanup after processing (future)
- No personal data logged

**Important:** This repository does NOT contain API keys or credentials. You must provide your own:
- OpenAI API key
- Supabase credentials
- Stripe keys

---

## Development Status

### ✅ Completed

- [x] Anabin scraper (25k+ universities)
- [x] Document upload system
- [x] GPT-4 Vision extraction (passport, diploma, contract)
- [x] Scanned PDF detection & conversion
- [x] University validation against Anabin
- [x] Blue Card eligibility checking
- [x] Confidence scoring system
- [x] Frontend upload & review UI

### ⚠️ Partial

- [ ] Payment flow (Stripe integrated, webhooks not tested)
- [ ] PDF form generation (structure exists, not implemented)

### ❌ Not Started

- [ ] Blue Card PDF form filling
- [ ] Multi-candidate HR dashboard
- [ ] Email notifications
- [ ] Document download system

---

## Technical Highlights

### AI & Machine Learning
- GPT-4 Vision API for OCR-free document extraction
- Intelligent PDF type detection (scanned vs text-based)
- Confidence scoring algorithm
- Fuzzy university name matching

### Data Engineering
- Production-grade web scraper with crash recovery
- Batch processing (500 records per upsert)
- Database optimization (Supabase indexes)

### Full-Stack Development
- RESTful API design (FastAPI)
- Modern React frontend (Next.js 16)
- Real-time form validation
- Responsive UI (mobile-first)

### DevOps & Deployment
- Environment-based configuration
- Session management system
- Payment webhooks (Stripe)

---

## License

Proprietary - Portfolio project

---

## Contact

For questions about this project:
- **GitHub**: [HB8-Z-DAY](https://github.com/HB8-Z-DAY)

---

## Acknowledgments

- **Anabin Database**: German university recognition system (anabin.kmk.org)
- **OpenAI**: GPT-4 Vision for document extraction
- **Supabase**: PostgreSQL database hosting

---

**Built with:** Python, FastAPI, Next.js, GPT-4 Vision, Playwright, Supabase, Stripe
