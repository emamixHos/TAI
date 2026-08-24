from app.utils.database import Base, engine, get_db, SessionLocal
from app.utils.helpers import (
    generate_teacher_code,
    calculate_age,
    format_date,
    validate_nigerian_phone,
    generate_random_password,
    slugify,
    truncate_text,
    get_current_term,
    get_current_academic_year,
    extract_initials,
    is_valid_uuid
)
from app.utils.lga_list import EDO_LGAS, get_lga_choices, get_lga_list
from app.utils.validators import (
    validate_email,
    validate_phone_number,
    validate_password_strength,
    validate_date,
    validate_name,
    validate_teacher_code,
    validate_class_level,
    validate_lga,
    validate_subject,
    validate_topic,
    ValidationResult
)

__all__ = [
    # Database
    "Base",
    "engine",
    "get_db",
    "SessionLocal",
    # Helpers
    "generate_teacher_code",
    "calculate_age",
    "format_date",
    "validate_nigerian_phone",
    "generate_random_password",
    "slugify",
    "truncate_text",
    "get_current_term",
    "get_current_academic_year",
    "extract_initials",
    "is_valid_uuid",
    # LGA
    "EDO_LGAS",
    "get_lga_choices",
    "get_lga_list",
    # Validators
    "validate_email",
    "validate_phone_number",
    "validate_password_strength",
    "validate_date",
    "validate_name",
    "validate_teacher_code",
    "validate_class_level",
    "validate_lga",
    "validate_subject",
    "validate_topic",
    "ValidationResult",
]
