"""
Utility validators for data validation across the application
"""

import re

MIN_NAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 8


def validate_name(name: str) -> tuple[bool, str]:
    """
    Validate user name.

    Requirements:
    - Minimum 3 characters

    Args:
        name: User full name

    Returns:
        tuple: (is_valid, error_message)
    """
    if not name or len(name) < MIN_NAME_LENGTH:
        return False, f'Name must have at least {MIN_NAME_LENGTH} characters'
    return True, ''


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength requirements.

    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character (!@#$%^&*)

    Args:
        password: User password

    Returns:
        tuple: (is_valid, error_message)
    """
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        return False, f'Password must be at least {MIN_PASSWORD_LENGTH} characters long'

    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter'

    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter'

    if not re.search(r'[0-9]', password):
        return False, 'Password must contain at least one digit'

    if not re.search(r'[!@#$%^&*()_+=\-\[\]{};:\'",.<>?\\/\|`~]', password):
        return False, 'Password must contain at least one special character (!@#$%^&*)'

    return True, ''


def validate_cpf_format(cpf: str) -> tuple[bool, str]:
    """
    Validate CPF format (Brazilian ID).

    Requirements:
    - Exactly 11 digits (ignoring dots and dashes)

    Args:
        cpf: CPF number

    Returns:
        tuple: (is_valid, error_message)
    """
    clean_cpf = cpf.replace('.', '').replace('-', '')
    if not re.match(r'^\d{11}$', clean_cpf):
        return False, 'CPF must contain exactly 11 digits'
    return True, ''


def validate_phone_format(phone: str) -> tuple[bool, str]:
    """
    Validate phone format.

    Requirements:
    - At least 10 digits

    Args:
        phone: Phone number

    Returns:
        tuple: (is_valid, error_message)
    """
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 10:
        return False, 'Phone must contain at least 10 digits'
    return True, ''
