import requests
import os

# Get the actual uploaded files from the user's upload
passport_path = r"C:/Users/you\Desktop\VISA ( anti gravity)\visa-engine-mvp\frontend\public\india deplom certificate.jpg"
diploma_path = r"C:/Users/you\Desktop\VISA ( anti gravity)\visa-engine-mvp\frontend\public\india deplom certificate.jpg"
contract_path = r"C:/Users/you\Desktop\VISA ( anti gravity)\visa-engine-mvp\frontend\public\Arbeitsvertrag 2_page-0001.jpg"

# Check if files exist
for path in [passport_path, diploma_path, contract_path]:
    if not os.path.exists(path):
        print(f"File not found: {path}")
        # Try to find in uploads directory
        alt_path = path.replace("frontend\\public", "backend\\uploads")
        if os.path.exists(alt_path):
            print(f"  Found in: {alt_path}")

print("\n=== Testing Upload ===")
try:
    # Test with dummy files since we don't know the actual path
    import io
    passport_file = io.BytesIO(b"test passport data")
    diploma_file = io.BytesIO(b"test diploma data")
    contract_file = io.BytesIO(b"test contract data")

    response = requests.post(
        "http://localhost:8000/api/upload/documents",
        files={
            "passport": ("test_passport.jpg", passport_file, "image/jpeg"),
            "diploma": ("test_diploma.jpg", diploma_file, "image/jpeg"),
            "contract": ("test_contract.pdf", contract_file, "application/pdf")
        },
        timeout=10
    )

    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200:
        session_id = response.json()['session_id']

        print(f"\n=== Testing Extract (Session: {session_id}) ===")
        extract_response = requests.post(
            "http://localhost:8000/api/extract",
            json={"session_id": session_id},
            timeout=30
        )

        print(f"Status: {extract_response.status_code}")
        print(f"Response: {extract_response.text[:500]}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
