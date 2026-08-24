import re
from datetime import datetime, date
from typing import Tuple, Optional
from dataclasses import dataclass
from typing import List

@dataclass
class ValidationResult:
    """Validation result container"""
    is_valid: bool
    message: str = ""
    errors: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []

def validate_email(email: str) -> ValidationResult:
    """Validate email format"""
    if not email:
        return ValidationResult(False, "Email is required")
    
    # Basic email regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return ValidationResult(False, "Invalid email format")
    
    return ValidationResult(True, "Valid email")

def validate_phone_number(phone: str) -> ValidationResult:
    """Validate Nigerian phone number"""
    if not phone:
        return ValidationResult(False, "Phone number is required")
    
    # Nigerian phone number format
    pattern = r'^(080|070|090|081|091|0801|0701|0901)[0-9]{8}$'
    if not re.match(pattern, phone):
        return ValidationResult(False, "Invalid Nigerian phone number. Must start with 080, 070, 090, 081")
    
    return ValidationResult(True, "Valid phone number")

def validate_password_strength(password: str) -> ValidationResult:
    """Validate password strength"""
    errors = []
    
    if not password:
        return ValidationResult(False, "Password is required")
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    if errors:
        return ValidationResult(False, "Password validation failed", errors)
    
    return ValidationResult(True, "Password is strong")

def validate_name(name: str, field_name: str = "Name") -> ValidationResult:
    """Validate person name"""
    if not name or not name.strip():
        return ValidationResult(False, f"{field_name} is required")
    
    if len(name) < 2:
        return ValidationResult(False, f"{field_name} must be at least 2 characters")
    
    if len(name) > 100:
        return ValidationResult(False, f"{field_name} must be less than 100 characters")
    
    if not re.match(r'^[a-zA-Z\s\-\.\']+$', name):
        return ValidationResult(False, f"{field_name} contains invalid characters")
    
    return ValidationResult(True, f"{field_name} is valid")

def validate_date(date_str: str, field_name: str = "Date") -> ValidationResult:
    """Validate date string"""
    if not date_str:
        return ValidationResult(False, f"{field_name} is required")
    
    try:
        # Try to parse ISO format date (YYYY-MM-DD)
        datetime.strptime(date_str, "%Y-%m-%d")
        return ValidationResult(True, f"{field_name} is valid")
    except ValueError:
        return ValidationResult(False, f"Invalid {field_name} format. Use YYYY-MM-DD")

def validate_teacher_code(code: str) -> ValidationResult:
    """Validate teacher code format"""
    if not code:
        return ValidationResult(False, "Teacher code is required")
    
    pattern = r'^[A-Z]{3}/\d{4}/\d{4}$'
    if not re.match(pattern, code):
        return ValidationResult(False, "Invalid teacher code format. Expected: XXX/YYYY/####")
    
    return ValidationResult(True, "Valid teacher code")

def validate_class_level(class_level: str) -> ValidationResult:
    """Validate class level"""
    valid_levels = ["JSS1", "JSS2", "JSS3", "SS1", "SS2", "SS3"]
    
    if not class_level:
        return ValidationResult(False, "Class level is required")
    
    if class_level not in valid_levels:
        return ValidationResult(False, f"Invalid class level. Must be one of: {', '.join(valid_levels)}")
    
    return ValidationResult(True, "Valid class level")

def validate_lga(lga: str, valid_lgas: List[str]) -> ValidationResult:
    """Validate Local Government Area"""
    if not lga:
        return ValidationResult(False, "LGA is required")
    
    if lga not in valid_lgas:
        return ValidationResult(False, f"Invalid LGA. Please select from the list of Edo State LGAs")
    
    return ValidationResult(True, "Valid LGA")

def validate_subject(subject: str) -> ValidationResult:
    """Validate subject name"""
    if not subject:
        return ValidationResult(False, "Subject is required")
    
    if len(subject) < 2:
        return ValidationResult(False, "Subject name is too short")
    
    return ValidationResult(True, "Valid subject")

def validate_topic(topic: str) -> ValidationResult:
    """Validate topic name"""
    if not topic:
        return ValidationResult(False, "Topic is required")
    
    if len(topic) < 3:
        return ValidationResult(False, "Topic name is too short")
    
    return ValidationResult(True, "Valid topic")