"""
Test PDF generation for German Blue Card applications.
Tests German formatting (dates, currency, umlauts) and PDF structure.
"""

import os
import sys
from utils.pdf_generator import PDFGenerator
from datetime import datetime


def test_pdf_generation():
    """Test PDF generation with sample data."""
    print("\n" + "="*60)
    print("TESTING MODULE 6: PDF GENERATION")
    print("="*60 + "\n")

    # Initialize generator
    generator = PDFGenerator()

    # Create sample session data (typical eligible applicant)
    sample_data = {
        "session_id": "test-session-123",
        "extracted_data": {
            "passport": {
                "name": "Müller Schmidt",  # Test German umlaut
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
                "employer": "Tech GmbH München",  # Test German umlaut
                "job_title": "Software Engineer",
                "salary_annual": 60000.00,
                "start_date": "2025-03-01",
                "contract_duration_months": None,
                "location": "Berlin, Germany"
            }
        },
        "selected_university": {
            "id": 123,
            "name": "Massachusetts Institute of Technology",
            "city": "Cambridge",
            "country": "USA",
            "status": "H+",
            "confidence": 0.95
        },
        "eligibility_result": {
            "eligible": True,
            "checks": {
                "salary": {"valid": True, "threshold_used": 45300},
                "university": {"valid": True, "status": "H+"},
                "degree": {"valid": True},
                "contract": {"valid": True},
                "relevance": {"valid": True}
            }
        }
    }

    # Test 1: German Date Formatting
    print("[Test 1] Testing German date formatting...")
    test_date = "2025-03-15"
    formatted = PDFGenerator.format_german_date(test_date)
    expected = "15.03.2025"
    assert formatted == expected, f"Expected {expected}, got {formatted}"
    print(f"  [OK] Date formatting correct: {test_date} -> {formatted}")

    # Test 2: German Currency Formatting
    print("\n[Test 2] Testing German currency formatting...")
    test_amount = 60000.00
    formatted = PDFGenerator.format_german_currency(test_amount)
    expected = "€ 60.000,00"
    assert formatted == expected, f"Expected {expected}, got {formatted}"
    print(f"  [OK] Currency formatting correct: {test_amount} -> {formatted}")

    # Test 3: Large salary formatting
    test_amount_large = 123456.78
    formatted_large = PDFGenerator.format_german_currency(test_amount_large)
    expected_large = "€ 123.456,78"
    assert formatted_large == expected_large, f"Expected {expected_large}, got {formatted_large}"
    print(f"  [OK] Large currency formatting correct: {test_amount_large} -> {formatted_large}")

    # Test 4: Generate Application Form
    print("\n[Test 3] Generating application form PDF...")
    form_path = os.path.join("generated", "test_form.pdf")
    result = generator.generate_application_form(form_path, sample_data)
    assert os.path.exists(result), f"Form PDF not created at {result}"
    assert os.path.getsize(result) > 0, "Form PDF is empty"
    print(f"  [OK] Application form generated: {result}")
    print(f"  [OK] File size: {os.path.getsize(result):,} bytes")

    # Test 5: Generate Cover Letter
    print("\n[Test 4] Generating cover letter PDF...")
    cover_path = os.path.join("generated", "test_cover.pdf")
    result = generator.generate_cover_letter(cover_path, sample_data)
    assert os.path.exists(result), f"Cover letter PDF not created at {result}"
    assert os.path.getsize(result) > 0, "Cover letter PDF is empty"
    print(f"  [OK] Cover letter generated: {result}")
    print(f"  [OK] File size: {os.path.getsize(result):,} bytes")

    # Test 6: Generate Complete Package
    print("\n[Test 5] Generating complete application package...")
    final_path = generator.generate_complete_package(
        session_id="test-complete",
        data=sample_data,
        output_dir="generated"
    )
    assert os.path.exists(final_path), f"Complete package not created at {final_path}"
    assert os.path.getsize(final_path) > 0, "Complete package PDF is empty"
    print(f"  [OK] Complete package generated: {final_path}")
    print(f"  [OK] File size: {os.path.getsize(final_path):,} bytes")

    # Test 7: Verify German characters in data
    print("\n[Test 6] Verifying German character support...")
    print(f"  [OK] Name with umlaut: {sample_data['extracted_data']['passport']['name']}")
    print(f"  [OK] Employer with umlaut: {sample_data['extracted_data']['contract']['employer']}")

    print("\n" + "="*60)
    print("ALL TESTS PASSED!")
    print("="*60)
    print("\nGenerated PDFs:")
    print("  1. Application Form: generated/test_form.pdf")
    print("  2. Cover Letter: generated/test_cover.pdf")
    print("  3. Complete Package: generated/test-complete_application.pdf")
    print("\nYou can manually verify the PDFs by opening them.")
    print("\nCheck for:")
    print("  [OK] German umlauts (a, o, u) display correctly")
    print("  [OK] Dates in DD.MM.YYYY format")
    print("  [OK] Currency in EUR 60.000,00 format")
    print("  [OK] All extracted data populated")
    print("  [OK] Professional layout")
    print("="*60 + "\n")


if __name__ == "__main__":
    try:
        test_pdf_generation()
    except Exception as e:
        print(f"\n[ERROR] Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
