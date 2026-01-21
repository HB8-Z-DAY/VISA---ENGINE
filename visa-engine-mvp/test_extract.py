import requests
import json

# Test with the session ID from the upload
session_id = "d6478104-cb85-4998-99ee-8747bfb36fd6"

# Test extract endpoint
try:
    response = requests.post(
        "http://localhost:8000/api/extract",
        headers={"Content-Type": "application/json"},
        json={"session_id": session_id}
    )

    print(f"Extract - Status Code: {response.status_code}")
    print(f"Extract - Response: {response.text[:500]}")  # First 500 chars

except Exception as e:
    print(f"Extract - Error: {e}")

# Test eligibility endpoint (will fail but let's see the error)
try:
    response2 = requests.post(
        "http://localhost:8000/api/validate/eligibility",
        headers={"Content-Type": "application/json"},
        json={"session_id": session_id}
    )

    print(f"\nEligibility - Status Code: {response2.status_code}")
    print(f"Eligibility - Response: {response2.text[:500]}")

except Exception as e:
    print(f"Eligibility - Error: {e}")
