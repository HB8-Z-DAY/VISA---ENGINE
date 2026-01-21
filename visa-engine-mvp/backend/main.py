"""
Visa Engine MVP - FastAPI Backend
Main application file with API endpoints
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import uvicorn
import os

import config
from utils import (
    create_session,
    save_session_metadata,
    load_session_metadata,
    update_session_metadata,
    session_exists,
    save_file,
    get_file_path,
    extract_passport_data,
    extract_diploma_data,
    extract_contract_data,
    search_university,
    get_university_by_id,
    get_recognition_status_meaning,
    validate_university_match,
    validate_blue_card_eligibility,
    update_payment_status,
    is_paid,
    PaymentHandler
)
from utils.pdf_generator import PDFGenerator

# Initialize FastAPI app
app = FastAPI(
    title="Visa Engine MVP",
    description="AI-powered German Blue Card visa application automation",
    version="1.0.0"
)

# Initialize PDF generator
pdf_generator = PDFGenerator()

# Country name translation: English → German (Anabin database format)
# Based on actual Supabase country names - DO NOT GUESS, use exact DB values
COUNTRY_TRANSLATIONS = {
    # Verified against actual Supabase data
    "Afghanistan": "Afghanistan",
    "Albania": "Albanien",
    "Algeria": "Algerien",
    "Angola": "Angola",
    "Argentina": "Argentinien",
    "Armenia": "Armenien",
    "Australia": "Australien",
    "Austria": "Österreich",
    "Azerbaijan": "Aserbaidschan",
    "Bahrain": "Bahrain",
    "Bangladesh": "Bangladesch",
    "Belarus": "Belarus",
    "Belgium": "Belgien",
    "Belize": "Belize",
    "Benin": "Benin",
    "Bolivia": "Bolivien",
    "Bosnia and Herzegovina": "Bosnien und Herzegowina",
    "Botswana": "Botsuana",
    "Brazil": "Brasilien",
    "Brunei": "Brunei Darussalam",
    "Bulgaria": "Bulgarien",
    "Burkina Faso": "Burkina Faso",
    "Burundi": "Burundi",
    "Cambodia": "Kambodscha",
    "Cameroon": "Kamerun",
    "Canada": "Kanada",
    "Cape Verde": "Kap Verde",
    "Chile": "Chile",
    "China": "China",
    "Colombia": "Kolumbien",
    "Congo": "Kongo",
    "Costa Rica": "Costa Rica",
    "Croatia": "Kroatien",
    "Cuba": "Kuba",
    "Czech Republic": "Tschechien",
    "Denmark": "Dänemark",
    "Dominican Republic": "Dominikanische Republik",
    "Ecuador": "Ecuador",
    "Egypt": "Ägypten",
    "El Salvador": "El Salvador",
    "Eritrea": "Eritrea",
    "Estonia": "Estland",
    "Ethiopia": "Äthiopien",
    "Fiji": "Fidschi",
    "Finland": "Finnland",
    "France": "Frankreich",
    "Gabon": "Gabun",
    "Gambia": "Gambia",
    "Georgia": "Georgien",
    "Germany": "Deutschland",
    "Ghana": "Ghana",
    "Greece": "Griechenland",
    "Greenland": "Grönland",
    "United Kingdom": "Großbritannien",  # CRITICAL: DB uses "Großbritannien" not "Vereinigtes Königreich"
    "UK": "Großbritannien",
    "Guatemala": "Guatemala",
    "Guinea": "Guinea",
    "Guinea-Bissau": "Guinea-Bissau",
    "Honduras": "Honduras",
    "Hong Kong": "Hongkong - VR China",
    "Hungary": "Ungarn",
    "Iceland": "Island",
    "India": "Indien",
    "Indonesia": "Indonesien",
    "Iran": "Iran",
    "Iraq": "Irak",
    "Ireland": "Irland",
    "Israel": "Israel",
    "Italy": "Italien",
    "Jamaica": "Jamaika",
    "Japan": "Japan",
    "Jordan": "Jordanien",
    "Kazakhstan": "Kasachstan",
    "Kenya": "Kenia",
    "Korea, South": "Korea (Republik)",  # CRITICAL: DB uses "Korea (Republik)" not "Südkorea"
    "South Korea": "Korea (Republik)",
    "Kosovo": "Kosovo",
    "Kuwait": "Kuwait",
    "Kyrgyzstan": "Kirgisistan",
    "Laos": "Laos",
    "Latvia": "Lettland",
    "Lebanon": "Libanon",
    "Liberia": "Liberia",
    "Libya": "Libyen",
    "Liechtenstein": "Liechtenstein",
    "Lithuania": "Litauen",
    "Luxembourg": "Luxemburg",
    "Madagascar": "Madagaskar",
    "Malawi": "Malawi",
    "Malaysia": "Malaysia",
    "Mali": "Mali",
    "Malta": "Malta",
    "Mauritius": "Mauritius",
    "Mexico": "Mexiko",
    "Moldova": "Moldau",
    "Monaco": "Monaco",
    "Mongolia": "Mongolei",
    "Montenegro": "Montenegro",
    "Morocco": "Marokko",
    "Mozambique": "Mosambik",
    "Myanmar": "Myanmar",
    "Namibia": "Namibia",
    "Nepal": "Nepal",
    "Netherlands": "Niederlande",
    "New Zealand": "Neuseeland",
    "Nicaragua": "Nicaragua",
    "Niger": "Niger",
    "Nigeria": "Nigeria",
    "North Macedonia": "Nordmazedonien",
    "Norway": "Norwegen",
    "Oman": "Oman",
    "Pakistan": "Pakistan",
    "Palestine": "Palästina (Autonomiegebiete)",
    "Panama": "Panama",
    "Papua New Guinea": "Papua Neuguinea",
    "Paraguay": "Paraguay",
    "Peru": "Peru",
    "Philippines": "Philippinen",
    "Poland": "Polen",
    "Portugal": "Portugal",
    "Qatar": "Katar",
    "Romania": "Rumänien",
    "Russia": "Russische Föderation",  # CRITICAL: DB uses "Russische Föderation" not "Russland"
    "Russian Federation": "Russische Föderation",
    "Rwanda": "Ruanda",
    "Samoa": "Samoa",
    "San Marino": "San Marino",
    "Saudi Arabia": "Saudi-Arabien",
    "Senegal": "Senegal",
    "Serbia": "Serbien",
    "Seychelles": "Seychellen",
    "Sierra Leone": "Sierra Leone",
    "Singapore": "Singapur",
    "Slovakia": "Slowakei",
    "Slovenia": "Slowenien",
    "Somalia": "Somalia",
    "South Africa": "Südafrika",
    "Spain": "Spanien",
    "Sri Lanka": "Sri Lanka",
    "Sudan": "Sudan",
    "Sweden": "Schweden",
    "Switzerland": "Schweiz",
    "Syria": "Syrien",
    "Taiwan": "Taiwan",
    "Tajikistan": "Tadschikistan",
    "Tanzania": "Tansania",
    "Thailand": "Thailand",
    "Togo": "Togo",
    "Tunisia": "Tunesien",
    "Turkey": "Türkei",
    "Turkmenistan": "Turkmenistan",
    "Uganda": "Uganda",
    "Ukraine": "Ukraine",
    "United Arab Emirates": "Vereinigte Arabische Emirate",
    "United States": "USA",  # CRITICAL: DB uses "USA" not "Vereinigte Staaten"
    "USA": "USA",
    "US": "USA",
    "Uzbekistan": "Usbekistan",
    "Venezuela": "Venezuela",
    "Vietnam": "Vietnam",
    "Yemen": "Jemen",
    "Zambia": "Sambia",
    "Zimbabwe": "Simbabwe",
}

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[config.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Response models
class HealthCheckResponse(BaseModel):
    status: str
    version: str

class UploadResponse(BaseModel):
    session_id: str
    files_received: List[str]
    status: str
    message: str

class SessionResponse(BaseModel):
    session_id: str
    status: str
    files_uploaded: List[str]
    extracted_data: Optional[Dict[str, Any]] = None
    confidence_scores: Optional[Dict[str, float]] = None
    university_matches: Optional[List[Dict[str, Any]]] = None
    eligibility_result: Optional[Dict[str, Any]] = None
    created_at: str
    expires_at: str

class ExtractionRequest(BaseModel):
    session_id: str

class ExtractionResponse(BaseModel):
    session_id: str
    extracted_data: Dict[str, Any]
    confidence_scores: Dict[str, float]
    status: str
    warnings: List[str] = []

class UniversityValidationRequest(BaseModel):
    session_id: str
    university_name: str = None  # Optional - uses extracted if not provided
    country: str = None  # Optional - uses extracted if not provided

class UniversityMatch(BaseModel):
    id: int
    name: str
    city: str = None
    country: str
    status: str
    status_meaning: str
    institution_type: str = None
    confidence: float
    selected: bool = False

class UniversityValidationResponse(BaseModel):
    session_id: str
    matches: List[UniversityMatch]
    requires_manual_review: bool
    status: str
    warnings: List[str] = []

class EligibilityRequest(BaseModel):
    session_id: str

class CheckResult(BaseModel):
    valid: bool
    message: str
    confidence: float = None
    threshold_used: float = None
    shortage_occupation: bool = None
    salary: float = None
    status: str = None
    degree_level: str = None
    duration_months: int = None
    reasoning: str = None

class EligibilityResponse(BaseModel):
    session_id: str
    eligible: bool
    checks: Dict[str, Dict[str, Any]]
    summary: str
    next_steps: List[str]
    warnings: List[str] = []
    status: str

class CreateCheckoutRequest(BaseModel):
    session_id: str
    success_url: str
    cancel_url: str

class CreateCheckoutResponse(BaseModel):
    success: bool
    checkout_url: str
    stripe_session_id: str
    amount: float
    currency: str

class PaymentStatusResponse(BaseModel):
    session_id: str
    paid: bool
    amount: float = None
    currency: str = None
    paid_at: str = None

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    print("\n" + "="*60)
    print("VISA ENGINE MVP - STARTING UP")
    print("="*60)

    # Validate configuration
    config.validate_config()

    # Initialize directories
    config.init_directories()

    print("="*60)
    print("Application startup complete!")
    print(f"  - API Documentation: http://localhost:8000/docs")
    print(f"  - Health Check: http://localhost:8000/api/health")
    print("="*60 + "\n")

# Health check endpoint
@app.get("/api/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Health check endpoint to verify API is running

    Returns:
        JSON with status and version information
    """
    print("[Health Check] API health check requested")
    return {
        "status": "ok",
        "version": "1.0.0"
    }

# Session data endpoint
@app.get("/api/session/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """
    Get session data including extraction status and results

    Args:
        session_id: The session UUID

    Returns:
        JSON with session metadata, extraction data, and processing status

    Raises:
        HTTPException: If session not found
    """
    print(f"[Session] Fetching session data: {session_id}")

    # Check if session exists
    if not session_exists(session_id):
        print(f"[Session] [ERROR] Session not found: {session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    # Load session metadata
    session_data = load_session_metadata(session_id)

    print(f"[Session] [OK] Session data retrieved: {session_id} (status: {session_data.get('status')})")

    return {
        "session_id": session_id,
        "status": session_data.get("status", "uploaded"),
        "files_uploaded": session_data.get("files_uploaded", []),
        "extracted_data": session_data.get("extracted_data"),
        "confidence_scores": session_data.get("confidence_scores"),
        "university_matches": session_data.get("university_matches"),
        "eligibility_result": session_data.get("eligibility_result"),
        "created_at": session_data.get("created_at"),
        "expires_at": session_data.get("expires_at")
    }

# File upload endpoint
@app.post("/api/upload/documents", response_model=UploadResponse)
async def upload_documents(
    passport: UploadFile = File(..., description="Passport document (PDF/JPG/PNG, max 5MB)"),
    diploma: UploadFile = File(..., description="University diploma (PDF/JPG/PNG, max 10MB)"),
    contract: UploadFile = File(..., description="Employment contract (PDF, max 5MB)")
):
    """
    Upload and validate three required documents for Blue Card application

    Args:
        passport: Passport document file
        diploma: University diploma file
        contract: Employment contract file

    Returns:
        JSON with session_id and upload confirmation

    Raises:
        HTTPException: If file validation fails
    """
    print("\n" + "-"*60)
    print("[Upload] New document upload request received")
    print("-"*60)

    # Create new session
    session_id = create_session()

    files_uploaded = []
    file_paths = {}

    try:
        # Upload passport
        print(f"[Upload] Processing passport: {passport.filename}")
        passport_path = await save_file(passport, session_id, "passport")
        files_uploaded.append("passport")
        file_paths["passport"] = passport_path

        # Upload diploma
        print(f"[Upload] Processing diploma: {diploma.filename}")
        diploma_path = await save_file(diploma, session_id, "diploma")
        files_uploaded.append("diploma")
        file_paths["diploma"] = diploma_path

        # Upload contract
        print(f"[Upload] Processing contract: {contract.filename}")
        contract_path = await save_file(contract, session_id, "contract")
        files_uploaded.append("contract")
        file_paths["contract"] = contract_path

        # Save session metadata
        metadata = {
            "files_uploaded": files_uploaded,
            "file_paths": file_paths,
            "status": "uploaded",
            "original_filenames": {
                "passport": passport.filename,
                "diploma": diploma.filename,
                "contract": contract.filename
            }
        }
        save_session_metadata(session_id, metadata)

        print(f"[Upload] [OK] All files uploaded successfully for session: {session_id}")
        print("-"*60 + "\n")

        return {
            "session_id": session_id,
            "files_received": files_uploaded,
            "status": "uploaded",
            "message": "All documents uploaded successfully"
        }

    except HTTPException as e:
        # Re-raise HTTP exceptions from file validation
        print(f"[Upload] [ERROR] Upload failed: {e.detail}")
        print("-"*60 + "\n")
        raise

    except Exception as e:
        # Handle unexpected errors
        print(f"[Upload] [ERROR] Unexpected error: {str(e)}")
        print("-"*60 + "\n")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process uploaded files: {str(e)}"
        )

# Document extraction endpoint
@app.post("/api/extract", response_model=ExtractionResponse)
async def extract_documents(request: ExtractionRequest):
    """
    Extract data from uploaded documents using AI (GPT-4 Vision)

    Args:
        request: ExtractionRequest with session_id

    Returns:
        JSON with extracted data and confidence scores

    Raises:
        HTTPException: If session not found or extraction fails
    """
    print("\n" + "-"*60)
    print(f"[Extract] Extraction request for session: {request.session_id}")
    print("-"*60)

    # Check if session exists
    if not session_exists(request.session_id):
        print(f"[Extract] [ERROR] Session not found: {request.session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {request.session_id}"
        )

    # Load session metadata
    session_data = load_session_metadata(request.session_id)
    file_paths = session_data.get("file_paths", {})

    # Verify all files exist
    missing_files = []
    for file_type in ["passport", "diploma", "contract"]:
        file_path = get_file_path(request.session_id, file_type)
        if not file_path or not file_path.exists():
            missing_files.append(file_type)

    if missing_files:
        print(f"[Extract] [ERROR] Missing files: {missing_files}")
        raise HTTPException(
            status_code=400,
            detail=f"Missing files for extraction: {', '.join(missing_files)}"
        )

    # Extract data from each document
    extracted_data = {}
    confidence_scores = {}
    warnings = []

    try:
        # Extract passport data
        print("[Extract] Extracting passport data...")
        passport_path = file_paths.get("passport")
        passport_data = extract_passport_data(passport_path)
        extracted_data["passport"] = {k: v for k, v in passport_data.items() if k != "confidence"}
        confidence_scores["passport"] = passport_data.get("confidence", 0.0)

        if confidence_scores["passport"] < 0.7:
            warnings.append("Passport extraction has low confidence - may need manual review")

        # Extract diploma data
        print("[Extract] Extracting diploma data...")
        diploma_path = file_paths.get("diploma")
        diploma_data = extract_diploma_data(diploma_path)
        extracted_data["diploma"] = {k: v for k, v in diploma_data.items() if k != "confidence"}
        confidence_scores["diploma"] = diploma_data.get("confidence", 0.0)

        if confidence_scores["diploma"] < 0.7:
            warnings.append("Diploma extraction has low confidence - may need manual review")

        # Extract contract data
        print("[Extract] Extracting contract data...")
        contract_path = file_paths.get("contract")
        contract_data = extract_contract_data(contract_path)
        extracted_data["contract"] = {k: v for k, v in contract_data.items() if k != "confidence"}
        confidence_scores["contract"] = contract_data.get("confidence", 0.0)

        if confidence_scores["contract"] < 0.7:
            warnings.append("Contract extraction has low confidence - may need manual review")

        # Calculate overall confidence
        avg_confidence = sum(confidence_scores.values()) / len(confidence_scores)
        print(f"[Extract] Overall confidence: {avg_confidence:.2f}")

        # Update session metadata with extracted data
        update_session_metadata(request.session_id, {
            "extracted_data": extracted_data,
            "confidence_scores": confidence_scores,
            "status": "extracted"
        })

        print(f"[Extract] [OK] Extraction completed for session: {request.session_id}")
        print("-"*60 + "\n")

        return {
            "session_id": request.session_id,
            "extracted_data": extracted_data,
            "confidence_scores": confidence_scores,
            "status": "extracted",
            "warnings": warnings
        }

    except Exception as e:
        print(f"[Extract] [ERROR] Extraction failed: {str(e)}")
        print("-"*60 + "\n")
        raise HTTPException(
            status_code=500,
            detail=f"Extraction failed: {str(e)}"
        )

# University validation endpoint
@app.post("/api/validate/university", response_model=UniversityValidationResponse)
async def validate_university_endpoint(request: UniversityValidationRequest):
    """
    Search for and validate university in Anabin database

    Args:
        request: UniversityValidationRequest with session_id and optional university_name/country

    Returns:
        JSON with university matches and validation status

    Raises:
        HTTPException: If session not found or search fails
    """
    print("\n" + "-"*60)
    print(f"[Validate] University validation request for session: {request.session_id}")
    print("-"*60)

    # Check if session exists
    if not session_exists(request.session_id):
        print(f"[Validate] [ERROR] Session not found: {request.session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {request.session_id}"
        )

    # Load session metadata
    session_data = load_session_metadata(request.session_id)
    extracted_data = session_data.get("extracted_data", {})
    diploma_data = extracted_data.get("diploma", {})

    # Get university name (from request or extracted data)
    university_name = request.university_name or diploma_data.get("university_name")
    country = request.country or diploma_data.get("country")

    if not university_name:
        print("[Validate] [ERROR] No university name provided")
        raise HTTPException(
            status_code=400,
            detail="University name required (not found in extracted data and not provided in request)"
        )

    print(f"[Validate] Searching for: '{university_name}'")
    if country:
        print(f"[Validate] Country filter (original): {country}")

        # Translate country name from English to German
        # Anabin database uses German country names
        country_german = COUNTRY_TRANSLATIONS.get(country, country)

        if country_german != country:
            print(f"[Validate] Country translated: {country} -> {country_german}")
            country = country_german
        else:
            print(f"[Validate] Country unchanged (not in translation map or already German): {country}")

    # Search database
    try:
        matches = search_university(university_name, country, limit=5)

        if not matches:
            print("[Validate] [WARNING] No matches found")
            return {
                "session_id": request.session_id,
                "matches": [],
                "requires_manual_review": True,
                "status": "no_matches_found",
                "warnings": [
                    f"No universities found matching '{university_name}'",
                    "Please verify the university name and try again"
                ]
            }

        # Process matches
        processed_matches = []
        warnings = []
        best_confidence = matches[0].get('confidence', 0.0)

        for match in matches:
            confidence = match.get('confidence', 0.0)
            status = match.get('status', 'Unknown')

            # Auto-select if confidence >= 0.9
            selected = confidence >= 0.9 and match == matches[0]

            processed_matches.append({
                "id": match['id'],
                "name": match['name'],
                "city": match.get('city'),
                "country": match['country'],
                "status": status,
                "status_meaning": get_recognition_status_meaning(status),
                "institution_type": match.get('institution_type'),
                "confidence": round(confidence, 2),
                "selected": selected
            })

        # Determine if manual review required
        requires_manual_review = best_confidence < 0.7

        if requires_manual_review:
            warnings.append("Low confidence match - manual verification recommended")

        if best_confidence >= 0.9:
            print(f"[Validate] [OK] High confidence match found: {matches[0]['name']}")
        elif best_confidence >= 0.7:
            print(f"[Validate] Good match found: {matches[0]['name']} (confidence: {best_confidence:.2f})")
            warnings.append("Good match found - please verify this is the correct university")
        else:
            print(f"[Validate] [WARNING] Low confidence matches (best: {best_confidence:.2f})")

        # Update session metadata with selected university
        selected_university = processed_matches[0] if processed_matches and processed_matches[0]["selected"] else None

        update_session_metadata(request.session_id, {
            "university_matches": processed_matches,
            "selected_university": selected_university,
            "requires_manual_review": requires_manual_review,
            "status": "university_validated"
        })

        print(f"[Validate] [OK] Found {len(processed_matches)} matches")
        print("-"*60 + "\n")

        return {
            "session_id": request.session_id,
            "matches": processed_matches,
            "requires_manual_review": requires_manual_review,
            "status": "university_validated",
            "warnings": warnings
        }

    except Exception as e:
        print(f"[Validate] [ERROR] Validation failed: {str(e)}")
        print("-"*60 + "\n")
        raise HTTPException(
            status_code=500,
            detail=f"University validation failed: {str(e)}"
        )

# Blue Card eligibility validation endpoint
@app.post("/api/validate/eligibility", response_model=EligibilityResponse)
async def validate_eligibility_endpoint(request: EligibilityRequest):
    """
    Validate Blue Card eligibility based on extracted data and university match

    Checks 5 requirements:
    1. Salary threshold (€45,300 or €41,041.80 for shortage occupations)
    2. University recognition (H+ status required)
    3. Degree level (Bachelor or higher)
    4. Contract duration (minimum 6 months)
    5. Job-degree relevance (AI-powered matching)

    Args:
        request: EligibilityRequest with session_id

    Returns:
        JSON with eligibility verdict, all check results, and next steps

    Raises:
        HTTPException: If session not found or validation fails
    """
    print("\n" + "-"*60)
    print(f"[Eligibility] Validation request for session: {request.session_id}")
    print("-"*60)

    # Check if session exists
    if not session_exists(request.session_id):
        print(f"[Eligibility] [ERROR] Session not found: {request.session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {request.session_id}"
        )

    # Load session metadata
    session_data = load_session_metadata(request.session_id)
    extracted_data = session_data.get("extracted_data", {})
    selected_university = session_data.get("selected_university")

    # Validate that we have required data
    if not extracted_data:
        print("[Eligibility] [ERROR] No extracted data found")
        raise HTTPException(
            status_code=400,
            detail="Documents must be extracted before eligibility check (call /api/extract first)"
        )

    if not selected_university:
        print("[Eligibility] [ERROR] No university selected")
        raise HTTPException(
            status_code=400,
            detail="University must be validated before eligibility check (call /api/validate/university first)"
        )

    # Run eligibility validation
    try:
        print("[Eligibility] Running Blue Card eligibility validation...")

        result = validate_blue_card_eligibility(
            extracted_data=extracted_data,
            university_match=selected_university
        )

        # Collect warnings from individual checks
        warnings = result.get("warnings", [])

        # Update session with eligibility results
        update_session_metadata(request.session_id, {
            "eligibility_result": result,
            "eligible": result["eligible"],
            "status": "eligibility_checked"
        })

        print(f"[Eligibility] [OK] Validation complete: {result['summary']}")
        print("-"*60 + "\n")

        return {
            "session_id": request.session_id,
            "eligible": result["eligible"],
            "checks": result["checks"],
            "summary": result["summary"],
            "next_steps": result["next_steps"],
            "warnings": warnings,
            "status": "eligibility_checked"
        }

    except Exception as e:
        print(f"[Eligibility] [ERROR] Validation failed: {str(e)}")
        print("-"*60 + "\n")
        raise HTTPException(
            status_code=500,
            detail=f"Eligibility validation failed: {str(e)}"
        )

# Payment endpoints
@app.post("/api/payment/create-checkout", response_model=CreateCheckoutResponse)
async def create_checkout(request: CreateCheckoutRequest):
    """
    Create a Stripe Checkout session for payment.

    This endpoint generates a Stripe Checkout URL where users can
    securely enter their card details and complete payment.

    Args:
        request: CreateCheckoutRequest with:
            - session_id: Visa-Engine session ID
            - success_url: URL to redirect after successful payment
            - cancel_url: URL to redirect if user cancels

    Returns:
        JSON with checkout_url and stripe_session_id

    Raises:
        HTTPException: If session not found or already paid
    """
    print("\n" + "-"*60)
    print(f"[Payment] Checkout request for session: {request.session_id}")
    print("-"*60)

    # Validate session exists
    if not session_exists(request.session_id):
        print(f"[Payment] [ERROR] Session not found: {request.session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {request.session_id}"
        )

    # Check if already paid (prevent double payment)
    if is_paid(request.session_id):
        print(f"[Payment] [ERROR] Session already paid: {request.session_id}")
        raise HTTPException(
            status_code=400,
            detail="Session already paid. Cannot create duplicate payment."
        )

    # Create Stripe Checkout session
    try:
        checkout_data = PaymentHandler.create_checkout_session(
            session_id=request.session_id,
            success_url=request.success_url,
            cancel_url=request.cancel_url
        )

        # Store stripe_session_id in session for later verification
        update_session_metadata(request.session_id, {
            "stripe_session_id": checkout_data["stripe_session_id"],
            "checkout_created_at": datetime.now().isoformat()
        })

        print(f"[Payment] [OK] Checkout session created: {checkout_data['stripe_session_id']}")
        print("-"*60 + "\n")

        return {
            "success": True,
            "checkout_url": checkout_data["checkout_url"],
            "stripe_session_id": checkout_data["stripe_session_id"],
            "amount": checkout_data["amount"],
            "currency": checkout_data["currency"],
        }

    except Exception as e:
        print(f"[Payment] [ERROR] Failed to create checkout: {str(e)}")
        print("-"*60 + "\n")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create checkout session: {str(e)}"
        )


@app.post("/api/payment/webhook")
async def stripe_webhook(request: Request):
    """
    Handle Stripe webhook events.

    SECURITY CRITICAL: This endpoint processes real payment confirmations.
    Webhook signature is verified to prevent spoofing attacks.

    Stripe sends webhooks for events like:
    - checkout.session.completed (payment successful)
    - payment_intent.succeeded
    - payment_intent.payment_failed

    This endpoint MUST return 200 even on errors to prevent Stripe retries.

    Args:
        request: FastAPI Request object with raw body

    Returns:
        JSON with status: received

    Raises:
        HTTPException: Only if signature verification fails (400)
    """
    print("\n" + "-"*60)
    print("[Payment] Webhook received from Stripe")
    print("-"*60)

    # Get raw body (required for signature verification)
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not sig_header:
        print("[Payment] [ERROR] Missing Stripe signature header")
        raise HTTPException(
            status_code=400,
            detail="Missing Stripe signature header"
        )

    # Verify webhook signature (prevents spoofing)
    try:
        event = PaymentHandler.verify_webhook_signature(
            payload, sig_header, config.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        print(f"[Payment] [ERROR] Webhook signature verification failed: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Webhook signature verification failed: {str(e)}"
        )

    # Handle checkout.session.completed event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        # Extract visa-engine session ID from metadata
        visa_engine_session_id = session["metadata"].get("visa_engine_session_id")

        if not visa_engine_session_id:
            # Log error but return 200 (Stripe requires 200 to stop retrying)
            print("[Payment] [WARNING] Webhook received but no visa_engine_session_id in metadata")
            print("-"*60 + "\n")
            return {"status": "received"}

        print(f"[Payment] Processing payment for session: {visa_engine_session_id}")

        # Check if already processed (idempotency)
        if is_paid(visa_engine_session_id):
            print(f"[Payment] [WARNING] Payment already processed for session: {visa_engine_session_id}")
            print("-"*60 + "\n")
            return {"status": "received"}

        # Update session payment status
        payment_data = {
            "stripe_session_id": session["id"],
            "payment_intent": session.get("payment_intent"),
            "amount": session["amount_total"] / 100,  # Convert cents to euros
            "currency": session["currency"],
            "customer_email": session["customer_details"]["email"] if session.get("customer_details") else None,
        }

        success = update_payment_status(visa_engine_session_id, payment_data)

        if not success:
            print(f"[Payment] [ERROR] Failed to update payment for session {visa_engine_session_id}")
            # Still return 200 to prevent Stripe retries
        else:
            print(f"[Payment] [OK] Payment processed successfully for session {visa_engine_session_id}")

        print("-"*60 + "\n")

    else:
        print(f"[Payment] Unhandled webhook event type: {event['type']}")
        print("-"*60 + "\n")

    # Always return 200 to acknowledge receipt
    return {"status": "received"}


@app.get("/api/payment/status", response_model=PaymentStatusResponse)
async def check_payment_status(session_id: str):
    """
    Check payment status for a session.

    This is a FALLBACK mechanism if webhook fails or is delayed.
    Frontend can poll this endpoint after redirect to verify payment.

    Args:
        session_id: Visa-Engine session ID (query parameter)

    Returns:
        JSON with payment status

    Raises:
        HTTPException: If session not found
    """
    print(f"[Payment] Status check for session: {session_id}")

    if not session_exists(session_id):
        print(f"[Payment] [ERROR] Session not found: {session_id}")
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    session_data = load_session_metadata(session_id)
    payment_info = session_data.get("payment", {})

    # If no payment info in session, check Stripe directly (fallback)
    if not payment_info and session_data.get("stripe_session_id"):
        print(f"[Payment] No local payment record, checking Stripe directly...")
        try:
            stripe_payment = PaymentHandler.verify_payment(session_data["stripe_session_id"])

            if stripe_payment["paid"]:
                # Update session with payment data
                print(f"[Payment] Payment found in Stripe, updating local session...")
                update_payment_status(session_id, {
                    "stripe_session_id": session_data["stripe_session_id"],
                    "payment_intent": stripe_payment["payment_intent"],
                    "amount": stripe_payment["amount"],
                    "currency": stripe_payment["currency"],
                    "customer_email": stripe_payment["customer_email"],
                })

                # Reload session data
                session_data = load_session_metadata(session_id)
                payment_info = session_data.get("payment", {})

        except Exception as e:
            print(f"[Payment] [ERROR] Failed to check Stripe: {str(e)}")
            # Continue with unpaid status

    is_payment_complete = payment_info.get("status") == "paid"
    print(f"[Payment] Status: {'PAID' if is_payment_complete else 'UNPAID'}")

    return {
        "session_id": session_id,
        "paid": is_payment_complete,
        "amount": payment_info.get("amount"),
        "currency": payment_info.get("currency"),
        "paid_at": payment_info.get("paid_at"),
    }


# PDF Download endpoint
@app.get("/api/download/{session_id}")
async def download_application_pdf(session_id: str):
    """
    Download the generated Blue Card application PDF.

    CRITICAL REQUIREMENTS:
    - Session must be PAID (payment verification enforced)
    - Session must be ELIGIBLE for Blue Card

    The PDF includes:
    - Official German Blue Card application form (Antrag auf Aufenthaltstitel)
    - All extracted data in German format (DD.MM.YYYY, € 60.000,00)
    - §81a accelerated procedure reference
    - Signature and date placeholders

    Args:
        session_id: Visa-Engine session ID (path parameter)

    Returns:
        PDF file download (application/pdf)

    Raises:
        HTTPException 404: Session not found
        HTTPException 403: Payment required (not paid)
        HTTPException 400: Not eligible for Blue Card
        HTTPException 500: PDF generation failed
    """
    print("\n" + "-"*60)
    print(f"[Download] PDF download request for session: {session_id}")
    print("-"*60)

    # Check if session exists
    if not session_exists(session_id):
        print(f"[Download] [ERROR] Session not found: {session_id}")
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    session_data = load_session_metadata(session_id)

    # SECURITY CHECK: Verify payment (CRITICAL - prevents unpaid downloads)
    if not is_paid(session_id):
        print(f"[Download] [ERROR] Payment required for session: {session_id}")
        raise HTTPException(
            status_code=403,
            detail="Payment required. Please complete payment before downloading your application."
        )

    # Check eligibility
    eligibility = session_data.get("eligibility_result", {})
    if not eligibility.get("eligible"):
        print(f"[Download] [ERROR] Session not eligible: {session_id}")
        raise HTTPException(
            status_code=400,
            detail="Not eligible for Blue Card. Cannot generate application PDF."
        )

    # Define PDF path
    pdf_dir = os.path.join(os.path.dirname(__file__), "generated")
    pdf_path = os.path.join(pdf_dir, f"{session_id}_application.pdf")

    # Generate PDF if not already cached
    if not os.path.exists(pdf_path):
        print("[Download] Generating new PDF...")
        try:
            pdf_path = pdf_generator.generate_complete_package(
                session_id=session_id,
                data=session_data,
                output_dir=pdf_dir
            )
            print(f"[Download] [OK] PDF generated: {pdf_path}")
        except Exception as e:
            print(f"[Download] [ERROR] PDF generation failed: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"PDF generation failed: {str(e)}"
            )
    else:
        print("[Download] Using cached PDF")

    # Generate user-friendly filename
    passport_data = session_data.get("extracted_data", {}).get("passport", {})
    applicant_name = passport_data.get('name', 'Applicant').replace(' ', '_')
    filename = f"BlueCard_Application_{applicant_name}.pdf"

    print(f"[Download] [OK] Sending PDF: {filename}")
    print("-"*60 + "\n")

    # Return PDF for download
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=filename
    )


# Root endpoint
@app.get("/")
async def root():
    """
    Root endpoint - redirects to API documentation
    """
    return {
        "message": "Visa Engine MVP API",
        "documentation": "/docs",
        "health_check": "/api/health"
    }

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
