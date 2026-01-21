"""
Test Blue Card Eligibility - Edge Cases
Tests boundary conditions and multiple failure scenarios
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import validate_blue_card_eligibility

def test_low_confidence_university():
    """Edge case: University match confidence too low (< 0.7)"""
    print("\n" + "="*60)
    print("EDGE CASE 1: LOW CONFIDENCE UNIVERSITY MATCH")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "India", "passport_number": "T123", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Some University", "degree_level": "Bachelor", "field_of_study": "Computer Science", "graduation_date": "2015-06-01", "country": "India"},
        "contract": {"employer": "Tech GmbH", "job_title": "Software Engineer", "salary_annual": 55000, "start_date": "2025-03-01", "contract_duration_months": None, "location": "Berlin"}
    }

    university_match = {
        "id": 999,
        "name": "Some Similar University",
        "city": "Mumbai",
        "country": "India",
        "status": "H+",
        "confidence": 0.65  # Below 0.7 threshold
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    print(f"Failed: {[k for k, v in result['checks'].items() if not v['valid']]}")
    print(f"University check: {result['checks']['university']['message']}")

    return not result['eligible']  # Should be ineligible

def test_insufficient_degree():
    """Edge case: Degree level insufficient (no Bachelor or higher)"""
    print("\n" + "="*60)
    print("EDGE CASE 2: INSUFFICIENT DEGREE LEVEL")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "Brazil", "passport_number": "T456", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Universidade de São Paulo", "degree_level": "Associate Degree", "field_of_study": "Business", "graduation_date": "2018-06-01", "country": "Brasil"},
        "contract": {"employer": "Business GmbH", "job_title": "Business Analyst", "salary_annual": 50000, "start_date": "2025-03-01", "contract_duration_months": 24, "location": "Munich"}
    }

    university_match = {
        "id": 888,
        "name": "Universidade de São Paulo",
        "city": "São Paulo",
        "country": "Brasil",
        "status": "H+",
        "confidence": 0.90
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    print(f"Failed: {[k for k, v in result['checks'].items() if not v['valid']]}")
    print(f"Degree check: {result['checks']['degree']['message']}")

    return not result['eligible']  # Should be ineligible

def test_short_contract():
    """Edge case: Contract duration too short (< 6 months)"""
    print("\n" + "="*60)
    print("EDGE CASE 3: CONTRACT TOO SHORT")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "France", "passport_number": "T789", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Sorbonne Université", "degree_level": "Master", "field_of_study": "Engineering", "graduation_date": "2016-06-01", "country": "Frankreich"},
        "contract": {"employer": "Engineering GmbH", "job_title": "Engineer", "salary_annual": 55000, "start_date": "2025-03-01", "contract_duration_months": 3, "location": "Hamburg"}  # Only 3 months
    }

    university_match = {
        "id": 777,
        "name": "Sorbonne Université",
        "city": "Paris",
        "country": "Frankreich",
        "status": "H+",
        "confidence": 0.95
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    print(f"Failed: {[k for k, v in result['checks'].items() if not v['valid']]}")
    print(f"Contract check: {result['checks']['contract']['message']}")

    return not result['eligible']  # Should be ineligible

def test_irrelevant_job():
    """Edge case: Job not relevant to degree field"""
    print("\n" + "="*60)
    print("EDGE CASE 4: JOB NOT RELEVANT TO DEGREE")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "Spain", "passport_number": "T111", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Universidad de Barcelona", "degree_level": "Bachelor", "field_of_study": "History", "graduation_date": "2017-06-01", "country": "Spanien"},
        "contract": {"employer": "Tech GmbH", "job_title": "Software Developer", "salary_annual": 55000, "start_date": "2025-03-01", "contract_duration_months": None, "location": "Berlin"}  # History degree for Software Developer
    }

    university_match = {
        "id": 666,
        "name": "Universidad de Barcelona",
        "city": "Barcelona",
        "country": "Spanien",
        "status": "H+",
        "confidence": 0.92
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    print(f"Failed: {[k for k, v in result['checks'].items() if not v['valid']]}")
    print(f"Relevance check: {result['checks']['relevance']['message']}")
    print(f"Reasoning: {result['checks']['relevance']['reasoning']}")

    return not result['eligible']  # Should be ineligible (or maybe eligible if GPT is lenient)

def test_multiple_failures():
    """Edge case: Multiple requirements fail at once"""
    print("\n" + "="*60)
    print("EDGE CASE 5: MULTIPLE FAILURES")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "Unknown", "passport_number": "T222", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Unknown College", "degree_level": "Diploma", "field_of_study": "Arts", "graduation_date": "2019-06-01", "country": "Unknown"},
        "contract": {"employer": "Company GmbH", "job_title": "Manager", "salary_annual": 35000, "start_date": "2025-03-01", "contract_duration_months": 4, "location": "Leipzig"}  # Low salary, short contract
    }

    university_match = {
        "id": 555,
        "name": "Unknown College",
        "city": "Unknown",
        "country": "Unknown",
        "status": "H-",  # Not recognized
        "confidence": 0.50
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    failed_checks = [k for k, v in result['checks'].items() if not v['valid']]
    print(f"Failed checks ({len(failed_checks)}): {failed_checks}")

    for check_name in failed_checks:
        print(f"  - {check_name.title()}: {result['checks'][check_name]['message']}")

    return not result['eligible']  # Should be ineligible

def test_borderline_salary():
    """Edge case: Salary exactly at threshold"""
    print("\n" + "="*60)
    print("EDGE CASE 6: SALARY EXACTLY AT THRESHOLD")
    print("="*60)

    extracted_data = {
        "passport": {"name": "Test User", "date_of_birth": "1990-01-01", "nationality": "Italy", "passport_number": "T333", "expiry_date": "2030-01-01"},
        "diploma": {"university_name": "Università di Bologna", "degree_level": "Bachelor", "field_of_study": "Economics", "graduation_date": "2016-06-01", "country": "Italien"},
        "contract": {"employer": "Finance GmbH", "job_title": "Financial Analyst", "salary_annual": 45300.00, "start_date": "2025-03-01", "contract_duration_months": 24, "location": "Frankfurt"}  # Exactly at threshold
    }

    university_match = {
        "id": 444,
        "name": "Università di Bologna",
        "city": "Bologna",
        "country": "Italien",
        "status": "H+",
        "confidence": 0.90
    }

    result = validate_blue_card_eligibility(extracted_data, university_match)

    print(f"\nResult: {'ELIGIBLE' if result['eligible'] else 'INELIGIBLE'}")
    print(f"Salary: €{result['checks']['salary']['salary']:,.2f}")
    print(f"Threshold: €{result['checks']['salary']['threshold_used']:,.2f}")
    print(f"Salary check: {result['checks']['salary']['message']}")

    return result['eligible']  # Should be eligible (>= threshold)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("BLUE CARD ELIGIBILITY - EDGE CASE TEST SUITE")
    print("="*60)

    # Run all edge case tests
    test1_pass = test_low_confidence_university()
    test2_pass = test_insufficient_degree()
    test3_pass = test_short_contract()
    test4_pass = test_irrelevant_job()  # May vary based on GPT response
    test5_pass = test_multiple_failures()
    test6_pass = test_borderline_salary()

    # Summary
    print("\n" + "="*60)
    print("EDGE CASE TEST SUMMARY")
    print("="*60)
    print(f"Test 1 (Low confidence university):     {'[PASS]' if test1_pass else '[FAIL]'}")
    print(f"Test 2 (Insufficient degree):           {'[PASS]' if test2_pass else '[FAIL]'}")
    print(f"Test 3 (Contract too short):            {'[PASS]' if test3_pass else '[FAIL]'}")
    print(f"Test 4 (Job not relevant):              {'[PASS]' if test4_pass else '[FAIL - GPT may vary]'}")
    print(f"Test 5 (Multiple failures):             {'[PASS]' if test5_pass else '[FAIL]'}")
    print(f"Test 6 (Borderline salary):             {'[PASS]' if test6_pass else '[FAIL]'}")
    print("="*60)

    # Note: Test 4 might vary due to GPT-4 interpretation
    critical_tests_pass = test1_pass and test2_pass and test3_pass and test5_pass and test6_pass

    if critical_tests_pass:
        print("\n[OK] All critical edge cases handled correctly!")
        print("Note: Job relevance test (Test 4) may vary based on GPT-4 interpretation.")
    else:
        print("\n[ERROR] Some critical edge case tests failed!")

    print("\n")
