import requests
import io

# Create dummy files
passport_file = io.BytesIO(b"test passport data")
passport_file.name = "test_passport.jpg"

diploma_file = io.BytesIO(b"test diploma data")
diploma_file.name = "test_diploma.jpg"

contract_file = io.BytesIO(b"test contract data")
contract_file.name = "test_contract.pdf"

# Make upload request
try:
    response = requests.post(
        "http://localhost:8000/api/upload/documents",
        files={
            "passport": ("test_passport.jpg", passport_file, "image/jpeg"),
            "diploma": ("test_diploma.jpg", diploma_file, "image/jpeg"),
            "contract": ("test_contract.pdf", contract_file, "application/pdf")
        }
    )

    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

except Exception as e:
    print(f"Error: {e}")
