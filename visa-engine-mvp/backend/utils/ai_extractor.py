"""
AI-powered document extraction for Visa Engine MVP
Uses OpenAI GPT-4o-mini for OCR and data extraction
"""

import base64
import json
from pathlib import Path
from typing import Dict, Any, Optional
from openai import OpenAI
import pdfplumber
import config

# Initialize OpenAI client
client = OpenAI(api_key=config.OPENAI_API_KEY)

def image_to_base64(image_path: str) -> str:
    """
    Convert image file to base64 string for GPT-4 Vision API

    Args:
        image_path: Path to image file

    Returns:
        Base64 encoded string
    """
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def pdf_to_image_base64(pdf_path: str) -> str:
    """
    Convert first page of PDF to base64 image for Vision API
    Used for scanned PDFs where text extraction fails

    Args:
        pdf_path: Path to PDF file

    Returns:
        Base64 encoded PNG image of first page
    """
    try:
        import fitz  # PyMuPDF

        # Open PDF and get first page
        doc = fitz.open(pdf_path)
        page = doc[0]

        # Render page to image at high resolution (300 DPI)
        pix = page.get_pixmap(matrix=fitz.Matrix(300/72, 300/72))

        # Convert to PNG bytes
        img_bytes = pix.tobytes("png")

        # Close document
        doc.close()

        # Convert to base64
        return base64.b64encode(img_bytes).decode('utf-8')

    except ImportError:
        raise ImportError("PyMuPDF (fitz) is required for scanned PDF processing. Install with: pip install PyMuPDF")
    except Exception as e:
        print(f"[AIExtractor] [ERROR] PDF to image conversion failed: {str(e)}")
        raise

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text content from PDF file

    Args:
        pdf_path: Path to PDF file

    Returns:
        Extracted text as string
    """
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"[AIExtractor] [ERROR] PDF extraction failed: {str(e)}")
        return ""

    return text.strip()

def parse_gpt_json_response(response_text: str) -> Optional[Dict[str, Any]]:
    """
    Parse JSON from GPT response, handling markdown code blocks

    Args:
        response_text: Raw response from GPT

    Returns:
        Parsed JSON dict or None if parsing fails
    """
    try:
        # Remove markdown code blocks if present
        text = response_text.strip()
        if text.startswith("```json"):
            text = text[7:]  # Remove ```json
        if text.startswith("```"):
            text = text[3:]  # Remove ```
        if text.endswith("```"):
            text = text[:-3]  # Remove trailing ```

        text = text.strip()

        # Parse JSON
        return json.loads(text)
    except json.JSONDecodeError as e:
        print(f"[AIExtractor] [ERROR] JSON parsing failed: {str(e)}")
        print(f"[AIExtractor] Raw response: {response_text}")
        return None

def calculate_confidence(data: Dict[str, Any]) -> float:
    """
    Calculate confidence score based on how many fields are filled

    Args:
        data: Extracted data dictionary

    Returns:
        Confidence score between 0.0 and 1.0
    """
    total_fields = len(data)
    filled_fields = sum(1 for v in data.values() if v is not None and v != "")

    if total_fields == 0:
        return 0.0

    return round(filled_fields / total_fields, 2)

def extract_passport_data(file_path: str) -> Dict[str, Any]:
    """
    Extract data from passport (PDF or image) using GPT-4 Vision or text extraction

    Args:
        file_path: Path to passport file (PDF, JPG, PNG)

    Returns:
        Dictionary containing:
        - name: Full name as shown on passport
        - date_of_birth: YYYY-MM-DD format
        - nationality: Full country name
        - passport_number: Passport/ID number
        - expiry_date: YYYY-MM-DD format
        - confidence: Confidence score (0.0-1.0)
    """
    print(f"[AIExtractor] Extracting passport data from: {file_path}")

    try:
        # Check file type
        ext = file_path.lower().split('.')[-1]
        print(f"[AIExtractor] Detected file type: {ext}")

        # Prompt for passport extraction (same for both methods)
        prompt_template = """You are extracting data from a passport photo. Extract the following fields and return ONLY valid JSON:

{
  "name": "Full name as shown on passport",
  "date_of_birth": "YYYY-MM-DD format",
  "nationality": "Full country name",
  "passport_number": "Passport/ID number",
  "expiry_date": "YYYY-MM-DD format"
}

If any field is unclear or unreadable, use null. Be precise."""

        if ext == 'pdf':
            # PDF: Try text extraction first
            print("[AIExtractor] Attempting PDF text extraction...")
            passport_text = extract_text_from_pdf(file_path)

            # Check if this is a scanned PDF (no text or very little text)
            if len(passport_text.strip()) < 50:
                print(f"[AIExtractor] [SCANNED PDF DETECTED] Text extraction yielded {len(passport_text)} chars - falling back to Vision API")

                # Convert PDF to image and use Vision API
                base64_image = pdf_to_image_base64(file_path)

                # Call GPT-4 Vision API
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}"
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": prompt_template
                                }
                            ]
                        }
                    ],
                    max_tokens=500,
                    temperature=0
                )
            else:
                # Text-based PDF: Use text extraction
                print(f"[AIExtractor] [TEXT-BASED PDF] Extracted {len(passport_text)} characters from PDF")

                # Append passport text to prompt
                prompt = f"{prompt_template}\n\nHere is the passport text:\n\n{passport_text[:3000]}"

                # Call GPT-4 API (text-only)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=500,
                    temperature=0  # Deterministic output
                )

        elif ext in ['jpg', 'jpeg', 'png']:
            # Image: Use Vision API
            print("[AIExtractor] Using Vision API method")
            base64_image = image_to_base64(file_path)

            # Call GPT-4 Vision API
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt_template
                            }
                        ]
                    }
                ],
                max_tokens=500,
                temperature=0  # Deterministic output
            )

        else:
            raise ValueError(f"Unsupported file type: {ext}. Must be PDF, JPG, JPEG, or PNG")

        # Parse response (same for both methods)
        response_text = response.choices[0].message.content
        print(f"[AIExtractor] GPT response: {response_text[:200]}...")

        data = parse_gpt_json_response(response_text)

        if not data:
            print("[AIExtractor] [ERROR] Failed to parse passport data")
            return {
                "name": None,
                "date_of_birth": None,
                "nationality": None,
                "passport_number": None,
                "expiry_date": None,
                "confidence": 0.0,
                "error": "Failed to parse GPT response"
            }

        # Calculate confidence
        confidence = calculate_confidence(data)
        data["confidence"] = confidence

        print(f"[AIExtractor] [OK] Passport extracted with confidence: {confidence}")
        return data

    except Exception as e:
        print(f"[AIExtractor] [ERROR] Passport extraction failed: {str(e)}")
        return {
            "name": None,
            "date_of_birth": None,
            "nationality": None,
            "passport_number": None,
            "expiry_date": None,
            "confidence": 0.0,
            "error": str(e)
        }

def extract_diploma_data(file_path: str) -> Dict[str, Any]:
    """
    Extract data from university diploma/degree certificate (PDF or image)

    Args:
        file_path: Path to diploma file (PDF, JPG, PNG)

    Returns:
        Dictionary containing:
        - university_name: Full official university name
        - degree_level: Bachelor/Master/PhD/Diploma
        - field_of_study: Major or field of study
        - graduation_year: Year of graduation (int)
        - country: Country where university is located
        - confidence: Confidence score (0.0-1.0)
    """
    print(f"[AIExtractor] Extracting diploma data from: {file_path}")

    try:
        # Check file type
        ext = file_path.lower().split('.')[-1]
        print(f"[AIExtractor] Detected file type: {ext}")

        # Get current year for validation
        from datetime import datetime
        current_year = datetime.now().year

        # Prompt for diploma extraction (same for both methods)
        prompt_template = f"""You are extracting data from a university diploma or degree certificate. Extract and return ONLY valid JSON:

{{
  "university_name": "Full official university name",
  "degree_level": "Bachelor/Master/PhD/Diploma",
  "field_of_study": "Major or field of study",
  "graduation_year": 2023,
  "country": "Country where university is located"
}}

IMPORTANT VALIDATION RULES:
- Graduation year must be <= {current_year} (cannot be in the future)
- Common OCR error: "Twenty Six" = 2016, NOT 2026
- If any field is unclear, use null
- Return the OFFICIAL university name as it appears"""

        if ext == 'pdf':
            # PDF: Try text extraction first
            print("[AIExtractor] Attempting PDF text extraction...")
            diploma_text = extract_text_from_pdf(file_path)

            # Check if this is a scanned PDF (no text or very little text)
            if len(diploma_text.strip()) < 50:
                print(f"[AIExtractor] [SCANNED PDF DETECTED] Text extraction yielded {len(diploma_text)} chars - falling back to Vision API")

                # Convert PDF to image and use Vision API
                base64_image = pdf_to_image_base64(file_path)

                # Call GPT-4 Vision API
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}"
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": prompt_template
                                }
                            ]
                        }
                    ],
                    max_tokens=500,
                    temperature=0
                )
            else:
                # Text-based PDF: Use text extraction
                print(f"[AIExtractor] [TEXT-BASED PDF] Extracted {len(diploma_text)} characters from PDF")

                # Append diploma text to prompt
                prompt = f"{prompt_template}\n\nHere is the diploma text:\n\n{diploma_text[:3000]}"

                # Call GPT-4 API (text-only)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=500,
                    temperature=0
                )

        elif ext in ['jpg', 'jpeg', 'png']:
            # Image: Use Vision API
            print("[AIExtractor] Using Vision API method")
            base64_image = image_to_base64(file_path)

            # Call GPT-4 Vision API
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt_template
                            }
                        ]
                    }
                ],
                max_tokens=500,
                temperature=0
            )

        else:
            raise ValueError(f"Unsupported file type: {ext}. Must be PDF, JPG, JPEG, or PNG")

        # Parse response (same for both methods)
        response_text = response.choices[0].message.content
        print(f"[AIExtractor] GPT response: {response_text[:200]}...")

        data = parse_gpt_json_response(response_text)

        if not data:
            print("[AIExtractor] [ERROR] Failed to parse diploma data")
            return {
                "university_name": None,
                "degree_level": None,
                "field_of_study": None,
                "graduation_year": None,
                "country": None,
                "confidence": 0.0,
                "error": "Failed to parse GPT response"
            }

        # Validate graduation year
        if data.get("graduation_year") and data["graduation_year"] > current_year:
            print(f"[AIExtractor] [WARNING] Graduation year {data['graduation_year']} is in the future! Possible OCR error.")
            print(f"[AIExtractor] [WARNING] Check if this should be a past year (e.g., 2026 → 2016)")

        # Calculate confidence
        confidence = calculate_confidence(data)
        data["confidence"] = confidence

        print(f"[AIExtractor] [OK] Diploma extracted with confidence: {confidence}")
        return data

    except Exception as e:
        print(f"[AIExtractor] [ERROR] Diploma extraction failed: {str(e)}")
        return {
            "university_name": None,
            "degree_level": None,
            "field_of_study": None,
            "graduation_year": None,
            "country": None,
            "confidence": 0.0,
            "error": str(e)
        }

def extract_contract_data(file_path: str) -> Dict[str, Any]:
    """
    Extract data from employment contract (PDF or image)

    Args:
        file_path: Path to contract file (PDF, JPG, PNG)

    Returns:
        Dictionary containing:
        - employer: Company name
        - salary_annual: Annual salary in EUR (float)
        - job_title: Official job title
        - start_date: YYYY-MM-DD format
        - contract_duration_months: Duration in months or null if permanent
        - confidence: Confidence score (0.0-1.0)
    """
    print(f"[AIExtractor] Extracting contract data from: {file_path}")

    try:
        # Check file type
        ext = file_path.lower().split('.')[-1]
        print(f"[AIExtractor] Detected file type: {ext}")

        # Prompt for contract extraction (same for both methods)
        prompt_template = """You are extracting data from an employment contract. Extract and return ONLY valid JSON:

{{
  "employer": "Company name",
  "salary_annual": 55000.00,
  "job_title": "Official job title",
  "start_date": "YYYY-MM-DD",
  "contract_duration_months": 24 or null if permanent
}}

CRITICAL SALARY EXTRACTION RULES:
- Look for ANNUAL SALARY or MONTHLY SALARY (this field is CRITICAL)
- If monthly salary is shown, multiply by 12 to get annual amount
- Common salary formats: €55.000, 55000 EUR, €55k, 55.000,00 EUR
- Salary may appear in sections like "Vergütung", "Gehalt", "Compensation", or "Remuneration"
- Convert all amounts to annual EUR (e.g., monthly €4,500 = annual 54,000.00)
- If duration is unlimited/permanent, use null for contract_duration_months"""

        if ext == 'pdf':
            # PDF: Use text extraction
            print("[AIExtractor] Using PDF text extraction method")
            contract_text = extract_text_from_pdf(file_path)

            if not contract_text:
                print("[AIExtractor] [ERROR] No text extracted from contract PDF")
                return {
                    "employer": None,
                    "salary_annual": None,
                    "job_title": None,
                    "start_date": None,
                    "contract_duration_months": None,
                    "confidence": 0.0,
                    "error": "No text found in PDF"
                }

            print(f"[AIExtractor] Extracted {len(contract_text)} characters from PDF")

            # Append contract text to prompt
            prompt = f"{prompt_template}\n\nHere is the contract text:\n\n{contract_text[:3000]}"

            # Call GPT-4 API (text-only)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
                temperature=0
            )

        elif ext in ['jpg', 'jpeg', 'png']:
            # Image: Use Vision API (like passport/diploma)
            print("[AIExtractor] Using Vision API method")
            base64_image = image_to_base64(file_path)

            # Call GPT-4 Vision API
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt_template
                            }
                        ]
                    }
                ],
                max_tokens=500,
                temperature=0
            )

        else:
            raise ValueError(f"Unsupported file type: {ext}. Must be PDF, JPG, JPEG, or PNG")

        # Parse response (same for both methods)
        response_text = response.choices[0].message.content
        print(f"[AIExtractor] GPT response: {response_text[:200]}...")

        data = parse_gpt_json_response(response_text)

        if not data:
            print("[AIExtractor] [ERROR] Failed to parse contract data")
            return {
                "employer": None,
                "salary_annual": None,
                "job_title": None,
                "start_date": None,
                "contract_duration_months": None,
                "confidence": 0.0,
                "error": "Failed to parse GPT response"
            }

        # Calculate confidence
        confidence = calculate_confidence(data)
        data["confidence"] = confidence

        print(f"[AIExtractor] [OK] Contract extracted with confidence: {confidence}")
        return data

    except Exception as e:
        print(f"[AIExtractor] [ERROR] Contract extraction failed: {str(e)}")
        return {
            "employer": None,
            "salary_annual": None,
            "job_title": None,
            "start_date": None,
            "contract_duration_months": None,
            "confidence": 0.0,
            "error": str(e)
        }

if __name__ == "__main__":
    # Test extraction functions
    print("AI Extractor module loaded successfully!")
    print(f"OpenAI API Key configured: {bool(config.OPENAI_API_KEY)}")
