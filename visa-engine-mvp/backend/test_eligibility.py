"""
Test Blue Card Eligibility Validation
Creates a mock session and tests the validation logic
"""

import json
import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    create_session,
    save_session_metadata,
    validate_blue_card_eligibility
)

def test_eligible_case():
    """Test case: Applicant is ELIGIBLE for Blue Card"""
    print("\n" + "="*60)
    print("TEST 1: ELIGIBLE CANDIDATE")
    print("="*60)

    # Mock extracted data (Software Engineer with good salary)
    extracted_data = {
        "passport": {
            "name": "John Michael Doe",
            "date_of_birth": "1990-05-15",
            "nationality": "India",
            "passport_number": "M1234567",
            "expiry_date": "2030-05-15"
        },
        "diploma": {
            "university_name": "Massachusetts Institute of Technology",
            "degree_level": "Bachelor of Science",
            "field_of_study": "Computer Science",
            "graduation_date": "2012-06-01",
            "country": "USA"
        },
        "contract": {
            "employer": "Tech GmbH",
            "job_title": "Software Engineer",
            "salary_annual": 60000,  # Above €45,300 threshold
            "start_date": "2025-03-01",
            "contract_duration_months": None,  # Permanent contract
            "location": "Berlin, Germany"
        }
    }

    # Mock university match (H+ status with high confidence)
    university_match = {
        "id": 123,
        "name": "Massachusetts Institute of Technology",
        "city": "Cambridge",
        "country": "USA",
        "status": "H+",
        "institution_type": "Universität",
        "confidence": 0.95
    }

    # Run validation
    result = validate_blue_card_eligibility(extracted_data, university_match)

    print("\n" + "-"*60)
    print("RESULT:")
    print(f"  Eligible: {result['eligible']}")
    print(f"  Summary: {result['summary']}")
    print("\nCHECKS:")
    for check_name, check_result in result['checks'].items():
        status = "[OK]" if check_result['valid'] else "[FAIL]"
        print(f"  {status} {check_name.title()}: {check_result['message']}")

    print("\nNEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")

    print("-"*60)

    return result['eligible']

def test_ineligible_salary():
    """Test case: Applicant has salary too low"""
    print("\n" + "="*60)
    print("TEST 2: INELIGIBLE - LOW SALARY")
    print("="*60)

    extracted_data = {
        "passport": {
            "name": "Jane Smith",
            "date_of_birth": "1992-08-20",
            "nationality": "Brazil",
            "passport_number": "B9876543",
            "expiry_date": "2029-08-20"
        },
        "diploma": {
            "university_name": "Universidade de São Paulo",
            "degree_level": "Bachelor",
            "field_of_study": "Marketing",
            "graduation_date": "2014-12-01",
            "country": "Brasil"
        },
        "contract": {
            "employer": "Marketing GmbH",
            "job_title": "Marketing Manager",
            "salary_annual": 40000,  # Below €45,300 threshold
            "start_date": "2025-04-01",
            "contract_duration_months": 24,
            "location": "Munich, Germany"
        }
    }

    university_match = {
        "id": 456,
        "name": "Universidade de São Paulo",
        "city": "São Paulo",
        "country": "Brasil",
        "status": "H+",
        "institution_type": "Universität",
        "confidence": 0.88
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print("\n" + "-"*60)
    print("RESULT:")
    print(f"  Eligible: {result['eligible']}")
    print(f"  Summary: {result['summary']}")
    print("\nCHECKS:")
    for check_name, check_result in result['checks'].items():
        status = "[OK]" if check_result['valid'] else "[FAIL]"
        print(f"  {status} {check_name.title()}: {check_result['message']}")

    print("\nNEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")

    print("-"*60)

    return result['eligible']

def test_ineligible_university():
    """Test case: University not recognized (H- status)"""
    print("\n" + "="*60)
    print("TEST 3: INELIGIBLE - UNIVERSITY NOT RECOGNIZED")
    print("="*60)

    extracted_data = {
        "passport": {
            "name": "Ahmed Hassan",
            "date_of_birth": "1988-03-10",
            "nationality": "Egypt",
            "passport_number": "E5551234",
            "expiry_date": "2028-03-10"
        },
        "diploma": {
            "university_name": "Unknown University",
            "degree_level": "Bachelor of Engineering",
            "field_of_study": "Mechanical Engineering",
            "graduation_date": "2010-06-01",
            "country": "Egypt"
        },
        "contract": {
            "employer": "Engineering GmbH",
            "job_title": "Mechanical Engineer",
            "salary_annual": 50000,
            "start_date": "2025-02-01",
            "contract_duration_months": None,
            "location": "Stuttgart, Germany"
        }
    }

    university_match = {
        "id": 789,
        "name": "Unknown University",
        "city": "Cairo",
        "country": "Egypt",
        "status": "H-",  # NOT RECOGNIZED
        "institution_type": "Institution",
        "confidence": 0.75
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print("\n" + "-"*60)
    print("RESULT:")
    print(f"  Eligible: {result['eligible']}")
    print(f"  Summary: {result['summary']}")
    print("\nCHECKS:")
    for check_name, check_result in result['checks'].items():
        status = "[OK]" if check_result['valid'] else "[FAIL]"
        print(f"  {status} {check_name.title()}: {check_result['message']}")

    print("\nNEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")

    print("-"*60)

    return result['eligible']

def test_shortage_occupation():
    """Test case: Shortage occupation (IT) - lower salary threshold"""
    print("\n" + "="*60)
    print("TEST 4: ELIGIBLE - SHORTAGE OCCUPATION (IT)")
    print("="*60)

    extracted_data = {
        "passport": {
            "name": "Maria Garcia",
            "date_of_birth": "1995-11-25",
            "nationality": "Spain",
            "passport_number": "S7778888",
            "expiry_date": "2031-11-25"
        },
        "diploma": {
            "university_name": "Universidad Politécnica de Madrid",
            "degree_level": "Master of Science",
            "field_of_study": "Data Science",
            "graduation_date": "2019-07-01",
            "country": "Spanien"
        },
        "contract": {
            "employer": "Data Analytics GmbH",
            "job_title": "Data Scientist",
            "salary_annual": 43000,  # Above €41,041.80 shortage threshold
            "start_date": "2025-06-01",
            "contract_duration_months": 36,
            "location": "Frankfurt, Germany"
        }
    }

    university_match = {
        "id": 321,
        "name": "Universidad Politécnica de Madrid",
        "city": "Madrid",
        "country": "Spanien",
        "status": "H+",
        "institution_type": "Universität",
        "confidence": 0.92
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print("\n" + "-"*60)
    print("RESULT:")
    print(f"  Eligible: {result['eligible']}")
    print(f"  Summary: {result['summary']}")
    print("\nCHECKS:")
    for check_name, check_result in result['checks'].items():
        status = "[OK]" if check_result['valid'] else "[FAIL]"
        print(f"  {status} {check_name.title()}: {check_result['message']}")
        if check_name == "salary":
            print(f"      - Threshold: €{check_result['threshold_used']:,.2f}")
            print(f"      - Shortage occupation: {check_result['shortage_occupation']}")

    print("\nNEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")

    print("-"*60)

    return result['eligible']

if __name__ == "__main__":
    print("\n" + "="*60)
    print("BLUE CARD ELIGIBILITY VALIDATION - TEST SUITE")
    print("="*60)

    # Run all tests
    test1_pass = test_eligible_case()
    test2_pass = not test_ineligible_salary()  # Should be ineligible
    test3_pass = not test_ineligible_university()  # Should be ineligible
    test4_pass = test_shortage_occupation()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Test 1 (Eligible candidate):            {'[PASS]' if test1_pass else '[FAIL]'}")
    print(f"Test 2 (Low salary):                    {'[PASS]' if test2_pass else '[FAIL]'}")
    print(f"Test 3 (University not recognized):     {'[PASS]' if test3_pass else '[FAIL]'}")
    print(f"Test 4 (Shortage occupation):           {'[PASS]' if test4_pass else '[FAIL]'}")
    print("="*60)

    all_pass = test1_pass and test2_pass and test3_pass and test4_pass

    if all_pass:
        print("\n[OK] All tests passed!")
    else:
        print("\n[ERROR] Some tests failed!")

    print("\n")
