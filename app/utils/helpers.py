import re
import secrets
import string
from datetime import datetime, date
from typing import Optional

def generate_teacher_code(school_code: str = "TCH") -> str:
    """Generate a unique teacher code"""
    year = datetime.now().year
    random_digits = ''.join(secrets.choice(string.digits) for _ in range(4))
    return f"{school_code}/{year}/{random_digits}"

def calculate_age(birth_date: date) -> int:
    """Calculate age from birth date"""
    today = date.today()
    return today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )

def format_date(date_obj: date, format_str: str = "%Y-%m-%d") -> str:
    """Format a date object to string"""
    if date_obj is None:
        return ""
    return date_obj.strftime(format_str)

def validate_nigerian_phone(phone: str) -> bool:
    """Validate Nigerian phone number format"""
    # Nigerian phone numbers: 080xxxxxxxx, 090xxxxxxxx, 070xxxxxxxx, 081xxxxxxxx
    pattern = r'^(080|070|090|081|091|0701|0801|0901)[0-9]{8}$'
    return bool(re.match(pattern, phone))

def generate_random_password(length: int = 10) -> str:
    """Generate a random password"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def slugify(text: str) -> str:
    """Convert text to URL-friendly slug"""
    # Convert to lowercase
    text = text.lower()
    # Replace spaces with hyphens
    text = re.sub(r'\s+', '-', text)
    # Remove special characters
    text = re.sub(r'[^\w\-]', '', text)
    return text

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def get_current_term() -> str:
    """Get current academic term based on current month"""
    month = datetime.now().month
    if month in [1, 2, 3, 4, 5, 6]:
        return "Second Term"
    elif month in [7, 8, 9, 10, 11]:
        return "First Term"
    else:
        return "Third Term"

def get_current_academic_year() -> str:
    """Get current academic year"""
    year = datetime.now().year
    next_year = year + 1
    return f"{year}/{next_year}"

def extract_initials(full_name: str) -> str:
    """Extract initials from full name"""
    parts = full_name.split()
    initials = ''.join(p[0].upper() for p in parts if p)
    return initials

def is_valid_uuid(uuid_string: str) -> bool:
    """Check if string is a valid UUID"""
    import uuid
    try:
        uuid.UUID(uuid_string)
        return True
    except ValueError:
        return False