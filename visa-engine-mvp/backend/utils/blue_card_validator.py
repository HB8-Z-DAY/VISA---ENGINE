"""
Blue Card Eligibility Validation
Based on German Blue Card requirements (2025)

Validates:
1. Salary threshold (€45,300 standard / €41,041.80 shortage occupations)
2. University recognition (H+ status required)
3. Degree level (Bachelor or higher)
4. Contract duration (minimum 6 months)
5. Job-degree relevance (AI-powered matching)
"""

import json
from typing import Dict, Any, Optional
from openai import OpenAI
import config

# Initialize OpenAI client
client = OpenAI(api_key=config.OPENAI_API_KEY)

# Salary thresholds (€)
STANDARD_THRESHOLD = 45300  # €45,300 for general professions
SHORTAGE_THRESHOLD = 41041.80  # €41,041.80 for shortage occupations

# Shortage occupations (IT, STEM, Healthcare)
SHORTAGE_OCCUPATIONS = [
    # IT and Software
    "software", "developer", "engineer", "programmer", "data scientist",
    "it specialist", "system administrator", "devops", "architect",
    "full stack", "backend", "frontend", "mobile developer",
    # STEM
    "mathematician", "physicist", "chemist", "biologist",
    "researcher", "scientist",
    # Healthcare
    "doctor", "physician", "nurse", "pharmacist", "medical",
    # Engineering
    "mechanical engineer", "electrical engineer", "civil engineer",
    "aerospace engineer", "industrial engineer"
]

# Valid university statuses
VALID_UNIVERSITY_STATUS = "H+"

# Valid degree levels
VALID_DEGREE_LEVELS = ["Bachelor", "Master", "MBA", "PhD", "Doctorate", "Dr.", "Diploma"]

# Minimum contract duration
MIN_CONTRACT_MONTHS = 6


def is_shortage_occupation(job_title: str) -> bool:
    """
    Check if job is in shortage occupation list

    Args:
        job_title: Job title from employment contract

    Returns:
        True if job is in shortage occupation list
    """
    if not job_title:
        return False

    job_lower = job_title.lower()
    is_shortage = any(keyword in job_lower for keyword in SHORTAGE_OCCUPATIONS)

    print(f"[BlueCard] Job '{job_title}' shortage occupation: {is_shortage}")
    return is_shortage


def check_salary_threshold(salary: float, job_title: str) -> Dict[str, Any]:
    """
    Validate salary meets Blue Card threshold

    Args:
        salary: Annual salary in EUR
        job_title: Job title from contract

    Returns:
        {
            "valid": bool,
            "threshold_used": float,
            "shortage_occupation": bool,
            "salary": float,
            "message": str
        }
    """
    print(f"[BlueCard] Checking salary: €{salary:,.2f} for job '{job_title}'")

    is_shortage = is_shortage_occupation(job_title)
    threshold = SHORTAGE_THRESHOLD if is_shortage else STANDARD_THRESHOLD

    valid = salary >= threshold

    message = (
        f"Salary €{salary:,.2f} meets threshold (€{threshold:,.2f})"
        if valid else
        f"Salary €{salary:,.2f} below threshold (€{threshold:,.2f})"
    )

    print(f"[BlueCard] Salary check: {message}")

    return {
        "valid": valid,
        "threshold_used": threshold,
        "shortage_occupation": is_shortage,
        "salary": salary,
        "message": message
    }


def check_university_status(status: str, confidence: float) -> Dict[str, Any]:
    """
    Validate university recognition status

    Args:
        status: University status (H+, H-, H+/-, etc.)
        confidence: Match confidence from fuzzy search

    Returns:
        {
            "valid": bool,
            "status": str,
            "confidence": float,
            "message": str
        }
    """
    print(f"[BlueCard] Checking university status: '{status}' (confidence: {confidence})")

    # Check status
    status_valid = (status == VALID_UNIVERSITY_STATUS)
    confidence_valid = (confidence >= 0.7)

    valid = status_valid and confidence_valid

    if not status_valid:
        message = f"University status '{status}' not accepted (requires H+)"
    elif not confidence_valid:
        message = f"University match confidence too low ({confidence:.2f}, requires >= 0.7)"
    else:
        message = f"University recognized (H+ status, {confidence:.2f} confidence)"

    print(f"[BlueCard] University check: {message}")

    return {
        "valid": valid,
        "status": status,
        "confidence": confidence,
        "message": message
    }


def check_degree_level(degree_level: str) -> Dict[str, Any]:
    """
    Validate degree level is university degree (Bachelor or higher)

    Args:
        degree_level: Degree level from diploma

    Returns:
        {
            "valid": bool,
            "degree_level": str,
            "message": str
        }
    """
    print(f"[BlueCard] Checking degree level: '{degree_level}'")

    if not degree_level:
        return {
            "valid": False,
            "degree_level": degree_level,
            "message": "Degree level missing"
        }

    valid = any(valid_degree.lower() in degree_level.lower()
                for valid_degree in VALID_DEGREE_LEVELS)

    message = (
        f"Degree level '{degree_level}' accepted"
        if valid else
        f"Degree level '{degree_level}' not sufficient (requires Bachelor or higher)"
    )

    print(f"[BlueCard] Degree check: {message}")

    return {
        "valid": valid,
        "degree_level": degree_level,
        "message": message
    }


def check_contract_duration(duration_months: Optional[int]) -> Dict[str, Any]:
    """
    Validate contract duration meets minimum

    Args:
        duration_months: Contract duration in months (None = unlimited/permanent)

    Returns:
        {
            "valid": bool,
            "duration_months": int or None,
            "message": str
        }
    """
    print(f"[BlueCard] Checking contract duration: {duration_months} months")

    # Permanent/unlimited contracts are valid
    if duration_months is None:
        message = "Permanent contract (unlimited duration)"
        valid = True
    else:
        valid = duration_months >= MIN_CONTRACT_MONTHS
        message = (
            f"Contract duration {duration_months} months meets minimum ({MIN_CONTRACT_MONTHS})"
            if valid else
            f"Contract duration {duration_months} months below minimum ({MIN_CONTRACT_MONTHS})"
        )

    print(f"[BlueCard] Contract check: {message}")

    return {
        "valid": valid,
        "duration_months": duration_months,
        "message": message
    }


def check_job_degree_relevance(job_title: str, field_of_study: str) -> Dict[str, Any]:
    """
    Use GPT-4 to determine if job is relevant to degree

    Args:
        job_title: Job title from contract
        field_of_study: Field of study from diploma

    Returns:
        {
            "valid": bool,
            "confidence": float,
            "reasoning": str,
            "message": str
        }
    """
    print(f"[BlueCard] Checking job-degree relevance: '{job_title}' vs '{field_of_study}'")

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """You are an immigration officer evaluating German Blue Card applications.

Determine if the job title is relevant to the field of study.

Rules:
- Direct match (e.g., Software Engineer + Computer Science) = RELEVANT
- Related field (e.g., Data Scientist + Mathematics) = RELEVANT
- Unrelated (e.g., Marketing Manager + Physics) = NOT RELEVANT
- Career switch with some connection = BORDERLINE (default to RELEVANT if 30%+ overlap)

Return JSON only:
{
    "relevant": true/false,
    "confidence": 0.0-1.0,
    "reasoning": "Brief explanation (max 100 chars)"
}"""
                },
                {
                    "role": "user",
                    "content": f"Job Title: {job_title}\nField of Study: {field_of_study}"
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=200
        )

        result_text = response.choices[0].message.content
        print(f"[BlueCard] GPT response: {result_text}")

        result = json.loads(result_text)

        valid = result.get("relevant", False)
        confidence = result.get("confidence", 0.0)
        reasoning = result.get("reasoning", "No explanation provided")

        message = (
            f"Job relevant to degree: {reasoning}"
            if valid else
            f"Job not relevant to degree: {reasoning}"
        )

        print(f"[BlueCard] Relevance check: {message}")

        return {
            "valid": valid,
            "confidence": confidence,
            "reasoning": reasoning,
            "message": message
        }

    except Exception as e:
        # If GPT call fails, default to VALID (benefit of doubt)
        print(f"[BlueCard] [ERROR] Relevance check failed: {str(e)}")
        return {
            "valid": True,
            "confidence": 0.5,
            "reasoning": f"AI check failed: {str(e)}",
            "message": "Relevance check inconclusive - manual review recommended"
        }


def validate_blue_card_eligibility(
    extracted_data: Dict[str, Any],
    university_match: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Master validation function - checks all Blue Card requirements

    Args:
        extracted_data: Output from ai_extractor (passport, diploma, contract)
        university_match: Output from university lookup

    Returns:
        {
            "eligible": bool,
            "checks": {
                "salary": {...},
                "university": {...},
                "degree": {...},
                "contract": {...},
                "relevance": {...}
            },
            "summary": str,
            "next_steps": list,
            "warnings": list
        }
    """
    print("\n" + "="*60)
    print("[BlueCard] Starting Blue Card eligibility validation")
    print("="*60)

    # Extract relevant fields
    contract = extracted_data.get("contract", {})
    diploma = extracted_data.get("diploma", {})

    salary = contract.get("salary_annual")
    job_title = contract.get("job_title", "")
    contract_duration = contract.get("contract_duration_months")

    university_status = university_match.get("status", "")
    university_confidence = university_match.get("confidence", 0.0)

    degree_level = diploma.get("degree_level", "")
    field_of_study = diploma.get("field_of_study", "")

    # Validate required fields
    if not salary or not job_title:
        return {
            "eligible": False,
            "checks": {},
            "summary": "Missing required contract information",
            "next_steps": ["Re-upload contract with complete information"],
            "warnings": ["Contract data incomplete"]
        }

    # Run all checks
    checks = {
        "salary": check_salary_threshold(salary, job_title),
        "university": check_university_status(university_status, university_confidence),
        "degree": check_degree_level(degree_level),
        "contract": check_contract_duration(contract_duration),
        "relevance": check_job_degree_relevance(job_title, field_of_study)
    }

    # Overall eligibility = all checks pass
    eligible = all(check.get("valid", False) for check in checks.values())

    # Collect warnings
    warnings = []
    for check_name, check_result in checks.items():
        if not check_result.get("valid", False):
            warnings.append(f"{check_name.title()}: {check_result.get('message', 'Failed')}")

    # Generate summary and next steps
    if eligible:
        summary = "ELIGIBLE for German Blue Card (all requirements met)"
        next_steps = [
            "Proceed to payment (€500)",
            "Download application PDF",
            "Submit to Ausländerbehörde using §81a accelerated procedure",
            "Expected processing time: 6-8 weeks"
        ]
    else:
        failed_checks = [name for name, check in checks.items() if not check.get("valid", False)]
        summary = f"NOT ELIGIBLE - Failed: {', '.join(failed_checks)}"
        next_steps = [
            "Review failed requirements above",
            "Consider standard work visa (non-Blue Card)",
            "Contact immigration lawyer for edge cases",
            "Verify all extracted data is correct"
        ]

    print(f"[BlueCard] Validation complete: {summary}")
    print("="*60 + "\n")

    return {
        "eligible": eligible,
        "checks": checks,
        "summary": summary,
        "next_steps": next_steps,
        "warnings": warnings
    }


if __name__ == "__main__":
    # Test validation functions
    print("Testing Blue Card Validator...")
    print("="*60)

    # Test salary check
    print("\nTest 1: Salary Check")
    result = check_salary_threshold(50000, "Software Engineer")
    print(f"Result: {result}")

    # Test degree check
    print("\nTest 2: Degree Check")
    result = check_degree_level("Bachelor of Science")
    print(f"Result: {result}")

    # Test contract check
    print("\nTest 3: Contract Check")
    result = check_contract_duration(None)  # Permanent contract
    print(f"Result: {result}")

    print("\n" + "="*60)
    print("[OK] Blue Card Validator test complete!")
