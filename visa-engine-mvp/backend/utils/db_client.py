"""
Database client for Supabase integration
Handles university lookups and fuzzy matching
"""

from typing import List, Dict, Any, Optional
from supabase import create_client, Client
import config

# Initialize Supabase client
supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)

def search_university(
    university_name: str,
    country: Optional[str] = None,
    limit: int = 5
) -> List[Dict[str, Any]]:
    """
    Search for university in Anabin database using fuzzy matching

    Uses PostgreSQL pg_trgm extension for similarity matching.
    Returns universities ranked by confidence score.

    Args:
        university_name: Name extracted from diploma (e.g., "MIT", "TU Munich")
        country: Optional country filter (e.g., "USA", "Indien", "Deutschland")
        limit: Maximum number of results to return (default 5)

    Returns:
        List of matching universities with confidence scores:
        [
            {
                "id": 123,
                "name": "Massachusetts Institute of Technology",
                "city": "Cambridge",
                "country": "USA",
                "status": "H+",
                "institution_type": "Universität",
                "confidence": 0.95
            },
            ...
        ]
    """
    print(f"[DBClient] Searching for university: '{university_name}'")
    if country:
        print(f"[DBClient] Country filter: {country}")

    try:
        # Call the RPC function we created in Supabase
        result = supabase.rpc('search_universities', {
            'search_name': university_name,
            'search_country': country,
            'result_limit': limit
        }).execute()

        universities = result.data if result.data else []

        print(f"[DBClient] Found {len(universities)} matches")

        if universities:
            print(f"[DBClient] Top match: '{universities[0]['name']}' (confidence: {universities[0]['confidence']:.2f})")

        return universities

    except Exception as e:
        print(f"[DBClient] [ERROR] Search failed: {str(e)}")

        # Fallback: Try simple text search without fuzzy matching
        print("[DBClient] Attempting fallback search...")
        try:
            query = supabase.table('institutions') \
                .select('id, name, city, country, status, institution_type') \
                .ilike('name', f'%{university_name}%') \
                .limit(limit)

            if country:
                query = query.eq('country', country)

            result = query.execute()

            # Add fake confidence scores for fallback
            universities = result.data if result.data else []
            for uni in universities:
                uni['confidence'] = 0.7  # Medium confidence for fallback

            print(f"[DBClient] Fallback found {len(universities)} matches")
            return universities

        except Exception as fallback_error:
            print(f"[DBClient] [ERROR] Fallback search also failed: {str(fallback_error)}")
            return []

def get_university_by_id(university_id: int) -> Optional[Dict[str, Any]]:
    """
    Get university details by ID

    Args:
        university_id: Database ID of the university

    Returns:
        University record or None if not found:
        {
            "id": 123,
            "name": "Massachusetts Institute of Technology",
            "city": "Cambridge",
            "country": "USA",
            "status": "H+",
            "institution_type": "Universität",
            ...
        }
    """
    print(f"[DBClient] Fetching university ID: {university_id}")

    try:
        result = supabase.table('institutions') \
            .select('*') \
            .eq('id', university_id) \
            .single() \
            .execute()

        if result.data:
            print(f"[DBClient] [OK] Found: {result.data['name']}")
            return result.data
        else:
            print(f"[DBClient] University ID {university_id} not found")
            return None

    except Exception as e:
        print(f"[DBClient] [ERROR] Failed to fetch university: {str(e)}")
        return None

def get_recognition_status_meaning(status: str) -> str:
    """
    Get human-readable explanation of recognition status

    Args:
        status: Status code (H+, H-, H+/-, etc.)

    Returns:
        Human-readable explanation
    """
    meanings = {
        "H+": "Recognized - Comparable to German university degree",
        "H-": "Not recognized - Does not meet German standards",
        "H+/-": "Conditionally recognized - May require additional assessment",
        "entspricht": "Corresponds to German degree",
        "nicht entspricht": "Does not correspond to German degree"
    }

    return meanings.get(status, f"Unknown status: {status}")

def validate_university_match(
    extracted_name: str,
    matched_university: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Validate if the matched university is likely correct

    Args:
        extracted_name: Name extracted from diploma
        matched_university: University record from database

    Returns:
        Validation result:
        {
            "is_valid": True/False,
            "confidence": 0.95,
            "auto_select": True/False,
            "requires_review": False,
            "reason": "Exact match found"
        }
    """
    confidence = matched_university.get('confidence', 0.0)

    # Validation logic
    auto_select = confidence >= 0.9
    requires_review = confidence < 0.7
    is_valid = confidence >= 0.5

    if confidence >= 0.9:
        reason = "High confidence - exact or near-exact match"
    elif confidence >= 0.7:
        reason = "Good match - likely correct but review recommended"
    elif confidence >= 0.5:
        reason = "Moderate match - manual review required"
    else:
        reason = "Low confidence - verify university name"

    return {
        "is_valid": is_valid,
        "confidence": confidence,
        "auto_select": auto_select,
        "requires_review": requires_review,
        "reason": reason
    }

def test_database_connection() -> bool:
    """
    Test connection to Supabase database

    Returns:
        True if connection successful, False otherwise
    """
    print("[DBClient] Testing database connection...")

    try:
        # Try to fetch one record
        result = supabase.table('institutions') \
            .select('id, name') \
            .limit(1) \
            .execute()

        if result.data:
            print(f"[DBClient] [OK] Connection successful!")
            print(f"[DBClient] Sample record: {result.data[0]}")
            return True
        else:
            print("[DBClient] [ERROR] No data returned")
            return False

    except Exception as e:
        print(f"[DBClient] [ERROR] Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    # Test database client
    print("Testing Database Client...")
    print("=" * 60)

    # Test connection
    test_database_connection()
    print()

    # Test search
    print("Testing university search...")
    results = search_university("Massachusetts Institute of Technology", "USA", 5)
    print(f"Found {len(results)} results")
    if results:
        print("\nTop result:")
        print(f"  Name: {results[0]['name']}")
        print(f"  Status: {results[0]['status']}")
        print(f"  Confidence: {results[0]['confidence']}")
        print(f"  Meaning: {get_recognition_status_meaning(results[0]['status'])}")

    print("\n" + "=" * 60)
    print("[OK] Database client test complete!")
