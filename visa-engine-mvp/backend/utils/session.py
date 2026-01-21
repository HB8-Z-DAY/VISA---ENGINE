"""
Session management utilities for Visa Engine MVP
Handles session creation and file path management
"""

import uuid
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any
import config

def create_session() -> str:
    """
    Generate a unique session ID using UUID4

    Returns:
        str: Unique session identifier
    """
    session_id = str(uuid.uuid4())
    print(f"[Session] Created new session: {session_id}")
    return session_id

def session_folder_path(session_id: str) -> Path:
    """
    Get the folder path for a specific session

    Args:
        session_id: Unique session identifier

    Returns:
        Path: Full path to session folder
    """
    session_path = config.UPLOAD_DIR / session_id
    session_path.mkdir(parents=True, exist_ok=True)
    return session_path

def save_session_metadata(session_id: str, metadata: Dict[str, Any]) -> None:
    """
    Save session metadata to JSON file

    Args:
        session_id: Unique session identifier
        metadata: Dictionary containing session data
    """
    session_file = config.SESSION_DIR / f"{session_id}.json"

    # Add timestamps
    metadata['created_at'] = datetime.now().isoformat()
    metadata['expires_at'] = (datetime.now() + timedelta(days=7)).isoformat()
    metadata['session_id'] = session_id

    with open(session_file, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"[Session] Saved metadata for session: {session_id}")

def load_session_metadata(session_id: str) -> Dict[str, Any]:
    """
    Load session metadata from JSON file

    Args:
        session_id: Unique session identifier

    Returns:
        Dict containing session metadata, or empty dict if not found
    """
    session_file = config.SESSION_DIR / f"{session_id}.json"

    if not session_file.exists():
        print(f"[Session] Metadata not found for session: {session_id}")
        return {}

    with open(session_file, 'r') as f:
        metadata = json.load(f)

    print(f"[Session] Loaded metadata for session: {session_id}")
    return metadata

def update_session_metadata(session_id: str, updates: Dict[str, Any]) -> None:
    """
    Update existing session metadata

    Args:
        session_id: Unique session identifier
        updates: Dictionary of fields to update
    """
    metadata = load_session_metadata(session_id)
    metadata.update(updates)
    metadata['updated_at'] = datetime.now().isoformat()

    session_file = config.SESSION_DIR / f"{session_id}.json"
    with open(session_file, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"[Session] Updated metadata for session: {session_id}")

def session_exists(session_id: str) -> bool:
    """
    Check if a session exists

    Args:
        session_id: Unique session identifier

    Returns:
        bool: True if session exists, False otherwise
    """
    session_file = config.SESSION_DIR / f"{session_id}.json"
    return session_file.exists()

def update_payment_status(session_id: str, payment_data: Dict[str, Any]) -> bool:
    """
    Update session with payment information after successful payment.

    This is called by the webhook handler when payment is confirmed.
    Records payment details for audit trail and PDF generation.

    Args:
        session_id: Unique session identifier
        payment_data: Dict with payment details from Stripe:
            - stripe_session_id: Stripe checkout session ID
            - payment_intent: Stripe payment intent ID
            - amount: Payment amount in euros
            - currency: Payment currency (EUR)
            - customer_email: Customer email from checkout

    Returns:
        bool: True if successful, False if session not found
    """
    if not session_exists(session_id):
        print(f"[Session] [ERROR] Cannot update payment - session not found: {session_id}")
        return False

    metadata = load_session_metadata(session_id)

    # Add payment information
    metadata["payment"] = {
        "status": "paid",
        "stripe_session_id": payment_data.get("stripe_session_id"),
        "payment_intent": payment_data.get("payment_intent"),
        "amount": payment_data.get("amount"),
        "currency": payment_data.get("currency"),
        "paid_at": datetime.now().isoformat(),
        "customer_email": payment_data.get("customer_email"),
    }

    # Update overall session status
    metadata["status"] = "paid"
    metadata["updated_at"] = datetime.now().isoformat()

    # Save updated metadata
    session_file = config.SESSION_DIR / f"{session_id}.json"
    with open(session_file, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"[Session] Payment recorded for session: {session_id}")
    print(f"[Session] Amount: €{payment_data.get('amount')} {payment_data.get('currency')}")

    return True

def is_paid(session_id: str) -> bool:
    """
    Check if session has been paid for.

    Use this to prevent double payments and to gate access to
    PDF generation (only paid users can download).

    Args:
        session_id: Unique session identifier

    Returns:
        bool: True if session has been paid, False otherwise
    """
    if not session_exists(session_id):
        return False

    metadata = load_session_metadata(session_id)
    payment_info = metadata.get("payment", {})
    is_payment_complete = payment_info.get("status") == "paid"

    if is_payment_complete:
        print(f"[Session] Payment confirmed for session: {session_id}")
    else:
        print(f"[Session] No payment found for session: {session_id}")

    return is_payment_complete

if __name__ == "__main__":
    # Test session utilities
    print("Testing session utilities...")

    # Create a test session
    test_session_id = create_session()
    print(f"Session ID: {test_session_id}")

    # Get session folder path
    folder_path = session_folder_path(test_session_id)
    print(f"Session folder: {folder_path}")

    # Save test metadata
    test_metadata = {
        "files_uploaded": ["passport", "diploma", "contract"],
        "status": "uploaded"
    }
    save_session_metadata(test_session_id, test_metadata)

    # Load metadata
    loaded_metadata = load_session_metadata(test_session_id)
    print(f"Loaded metadata: {loaded_metadata}")

    # Check if session exists
    exists = session_exists(test_session_id)
    print(f"Session exists: {exists}")

    print("\n[OK] Session utilities test complete!")
