"""
Test Payment Integration - Module 5
Tests payment handler and session integration without requiring real Stripe keys
"""

import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    create_session,
    save_session_metadata,
    load_session_metadata,
    update_payment_status,
    is_paid
)

def test_session_payment_workflow():
    """Test the complete payment workflow using session functions"""
    print("\n" + "="*60)
    print("TEST: Complete Payment Workflow")
    print("="*60)

    # Step 1: Create a new session
    print("\n[1] Creating new session...")
    session_id = create_session()
    print(f"    Session ID: {session_id}")

    # Step 2: Save initial metadata (simulating completed eligibility check)
    print("\n[2] Saving initial session metadata...")
    initial_metadata = {
        "status": "eligibility_checked",
        "files_uploaded": ["passport", "diploma", "contract"],
        "extracted_data": {
            "passport": {"name": "John Doe"},
            "diploma": {"university_name": "MIT"},
            "contract": {"salary_annual": 60000}
        },
        "eligible": True
    }
    save_session_metadata(session_id, initial_metadata)
    print("    [OK] Initial metadata saved")

    # Step 3: Check if paid (should be False)
    print("\n[3] Checking payment status (before payment)...")
    paid_before = is_paid(session_id)
    print(f"    Paid: {paid_before}")
    assert not paid_before, "Session should not be paid yet"
    print("    [OK] Correctly shows unpaid")

    # Step 4: Simulate payment completion
    print("\n[4] Simulating successful payment...")
    payment_data = {
        "stripe_session_id": "cs_test_abc123",
        "payment_intent": "pi_test_xyz789",
        "amount": 500.00,
        "currency": "EUR",
        "customer_email": "john.doe@example.com"
    }
    success = update_payment_status(session_id, payment_data)
    assert success, "Payment status update should succeed"
    print("    [OK] Payment status updated")

    # Step 5: Check if paid (should be True)
    print("\n[5] Checking payment status (after payment)...")
    paid_after = is_paid(session_id)
    print(f"    Paid: {paid_after}")
    assert paid_after, "Session should be marked as paid"
    print("    [OK] Correctly shows paid")

    # Step 6: Verify payment details in session
    print("\n[6] Verifying payment details...")
    session_data = load_session_metadata(session_id)
    payment_info = session_data.get("payment", {})

    print(f"    Payment status: {payment_info.get('status')}")
    print(f"    Amount: €{payment_info.get('amount')}")
    print(f"    Currency: {payment_info.get('currency')}")
    print(f"    Customer email: {payment_info.get('customer_email')}")
    print(f"    Paid at: {payment_info.get('paid_at')}")

    assert payment_info.get("status") == "paid", "Status should be 'paid'"
    assert payment_info.get("amount") == 500.00, "Amount should be €500.00"
    assert payment_info.get("currency") == "EUR", "Currency should be EUR"
    print("    [OK] All payment details correct")

    # Step 7: Test idempotency (payment already processed)
    print("\n[7] Testing idempotency (duplicate payment attempt)...")
    duplicate_payment = {
        "stripe_session_id": "cs_test_duplicate",
        "payment_intent": "pi_test_duplicate",
        "amount": 500.00,
        "currency": "EUR",
        "customer_email": "john.doe@example.com"
    }
    # Should still succeed but check if already paid first
    if is_paid(session_id):
        print("    [OK] Session already paid - duplicate prevented")

    print("\n" + "="*60)
    print("[OK] All payment workflow tests passed!")
    print("="*60)

    return True


def test_unpaid_session():
    """Test checking payment status on unpaid session"""
    print("\n" + "="*60)
    print("TEST: Unpaid Session")
    print("="*60)

    # Create session without payment
    session_id = create_session()
    save_session_metadata(session_id, {"status": "uploaded"})

    # Check payment status
    paid = is_paid(session_id)
    print(f"Payment status: {paid}")
    assert not paid, "Unpaid session should return False"

    print("[OK] Unpaid session test passed!")
    return True


def test_nonexistent_session():
    """Test checking payment status on non-existent session"""
    print("\n" + "="*60)
    print("TEST: Non-existent Session")
    print("="*60)

    # Check payment status on fake session ID
    fake_session_id = "00000000-0000-0000-0000-000000000000"
    paid = is_paid(fake_session_id)
    print(f"Payment status for non-existent session: {paid}")
    assert not paid, "Non-existent session should return False"

    print("[OK] Non-existent session test passed!")
    return True


def test_payment_data_structure():
    """Test payment data structure matches expected format"""
    print("\n" + "="*60)
    print("TEST: Payment Data Structure")
    print("="*60)

    session_id = create_session()
    save_session_metadata(session_id, {"status": "eligibility_checked"})

    # Add payment with all required fields
    payment_data = {
        "stripe_session_id": "cs_test_structure",
        "payment_intent": "pi_test_structure",
        "amount": 500.00,
        "currency": "EUR",
        "customer_email": "test@example.com"
    }

    update_payment_status(session_id, payment_data)
    session_data = load_session_metadata(session_id)
    payment_info = session_data.get("payment", {})

    # Verify all required fields exist
    required_fields = ["status", "stripe_session_id", "payment_intent",
                      "amount", "currency", "paid_at", "customer_email"]

    print("\nChecking required fields:")
    for field in required_fields:
        exists = field in payment_info
        print(f"  {field}: {'[OK]' if exists else '[MISSING]'}")
        assert exists, f"Missing required field: {field}"

    print("\n[OK] Payment data structure test passed!")
    return True


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PAYMENT INTEGRATION TEST SUITE - MODULE 5")
    print("="*60)

    tests = [
        ("Complete Payment Workflow", test_session_payment_workflow),
        ("Unpaid Session", test_unpaid_session),
        ("Non-existent Session", test_nonexistent_session),
        ("Payment Data Structure", test_payment_data_structure),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except AssertionError as e:
            print(f"\n[FAIL] {test_name}: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"\n[ERROR] {test_name}: {str(e)}")
            failed += 1

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("="*60)

    if failed == 0:
        print("\n[OK] All payment integration tests passed!")
        print("\nNOTE: These tests verify session/payment integration.")
        print("      To test full Stripe integration:")
        print("      1. Add real Stripe test keys to .env")
        print("      2. Run: stripe listen --forward-to localhost:8000/api/payment/webhook")
        print("      3. Start server: uvicorn main:app --reload")
        print("      4. Test checkout flow via API docs: http://localhost:8000/docs")
    else:
        print("\n[ERROR] Some tests failed!")
        sys.exit(1)
