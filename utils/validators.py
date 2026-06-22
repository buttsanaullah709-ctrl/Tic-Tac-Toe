import re

def validate_email(email: str) -> bool:
    """Validates the email format."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validates if the password meets strong criteria:
    - At least 8 characters
    - Uppercase letter
    - Lowercase letter
    - Number
    - Special character
    """
    if len(password) < 8 or len(password) > 12:
        return False, "Password must be 8-12 characters long."
        
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
        
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
        
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."
        
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
        
    return True, "Password is strong."

def validate_username(username: str) -> tuple[bool, str]:
    """Validates username format (alphanumeric and underscores, 3-20 chars)."""
    if len(username) < 3 or len(username) > 20:
        return False, "Username must be between 3 and 20 characters."
        
    if not re.match(r"^\w+$", username):
        return False, "Username can only contain letters, numbers, and underscores."
        
    return True, "Valid username."
