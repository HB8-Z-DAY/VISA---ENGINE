"""
Utility modules for Visa Engine MVP
"""

from .session import (
    create_session,
    session_folder_path,
    save_session_metadata,
    load_session_metadata,
    update_session_metadata,
    session_exists,
    update_payment_status,
    is_paid
)

from .file_handler import (
    validate_file_type,
    validate_file_size,
    save_file,
    get_file_path,
    delete_session_files
)

from .ai_extractor import (
    extract_passport_data,
    extract_diploma_data,
    extract_contract_data
)

from .db_client import (
    search_university,
    get_university_by_id,
    get_recognition_status_meaning,
    validate_university_match,
    test_database_connection
)

from .blue_card_validator import (
    validate_blue_card_eligibility,
    check_salary_threshold,
    check_university_status,
    check_degree_level,
    check_contract_duration,
    check_job_degree_relevance
)

from .payment_handler import PaymentHandler

__all__ = [
    # Session utilities
    'create_session',
    'session_folder_path',
    'save_session_metadata',
    'load_session_metadata',
    'update_session_metadata',
    'session_exists',
    'update_payment_status',
    'is_paid',
    # File handling utilities
    'validate_file_type',
    'validate_file_size',
    'save_file',
    'get_file_path',
    'delete_session_files',
    # AI extraction utilities
    'extract_passport_data',
    'extract_diploma_data',
    'extract_contract_data',
    # Database utilities
    'search_university',
    'get_university_by_id',
    'get_recognition_status_meaning',
    'validate_university_match',
    'test_database_connection',
    # Blue Card validation utilities
    'validate_blue_card_eligibility',
    'check_salary_threshold',
    'check_university_status',
    'check_degree_level',
    'check_contract_duration',
    'check_job_degree_relevance',
    # Payment utilities
    'PaymentHandler'
]
