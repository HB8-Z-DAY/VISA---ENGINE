"""
Configuration module for Visa Engine MVP
Loads environment variables from .env file
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Stripe Configuration with Test/Live Mode Separation
STRIPE_MODE = os.getenv("STRIPE_MODE", "test")

if STRIPE_MODE == "live":
    if not os.getenv("STRIPE_LIVE_SECRET_KEY"):
        raise ValueError("LIVE mode requires STRIPE_LIVE_SECRET_KEY")
    STRIPE_SECRET_KEY = os.getenv("STRIPE_LIVE_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_LIVE_PUBLISHABLE_KEY")
else:
    STRIPE_SECRET_KEY = os.getenv("STRIPE_TEST_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_TEST_PUBLISHABLE_KEY")

STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

# CRITICAL SAFETY CHECK: Prevent test keys in live mode
if STRIPE_MODE == "live" and STRIPE_SECRET_KEY and STRIPE_SECRET_KEY.startswith("sk_test_"):
    raise ValueError("FATAL: LIVE mode configured but TEST key detected! Check your .env file.")

# Frontend URL for CORS
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# Directory paths
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
SESSION_DIR = BASE_DIR / "sessions"

# File size limits (in bytes)
MAX_FILE_SIZES = {
    "passport": 5 * 1024 * 1024,   # 5MB
    "diploma": 10 * 1024 * 1024,   # 10MB
    "contract": 5 * 1024 * 1024    # 5MB
}

# Allowed file types
ALLOWED_FILE_TYPES = {
    "passport": [".pdf", ".jpg", ".jpeg", ".png"],
    "diploma": [".pdf", ".jpg", ".jpeg", ".png"],
    "contract": [".pdf", ".jpg", ".jpeg", ".png"]
}

# Validate critical environment variables
def validate_config():
    """Check if all required environment variables are set"""
    required_vars = {
        "OPENAI_API_KEY": OPENAI_API_KEY,
        "SUPABASE_URL": SUPABASE_URL,
        "SUPABASE_KEY": SUPABASE_KEY,
        "STRIPE_SECRET_KEY": STRIPE_SECRET_KEY
    }

    missing = [key for key, value in required_vars.items() if not value]

    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    print(f"[OK] All environment variables loaded successfully (Stripe mode: {STRIPE_MODE})")
    return True

# Create directories if they don't exist
def init_directories():
    """Create necessary directories for file storage"""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    print("[OK] Directories initialized")

if __name__ == "__main__":
    # Test configuration
    validate_config()
    init_directories()
    print("\nConfiguration Summary:")
    print(f"  - Base Directory: {BASE_DIR}")
    print(f"  - Upload Directory: {UPLOAD_DIR}")
    print(f"  - Output Directory: {OUTPUT_DIR}")
    print(f"  - Session Directory: {SESSION_DIR}")
    print(f"  - Frontend URL: {FRONTEND_URL}")
