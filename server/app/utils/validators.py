import re

MIN_NAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 8


def validate_name(name: str) -> tuple[bool, str]:
    if not name or len(name) < MIN_NAME_LENGTH:
        return False, f'Name must have at least {MIN_NAME_LENGTH} characters'
    return True, ''


def validate_password_strength(password: str) -> tuple[bool, str]:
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
    clean_cpf = cpf.replace('.', '').replace('-', '')
    if not re.match(r'^\d{11}$', clean_cpf):
        return False, 'CPF must contain exactly 11 digits'
    return True, ''


def validate_phone_format(phone: str) -> tuple[bool, str]:
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 10:
        return False, 'Phone must contain at least 10 digits'
    return True, ''
