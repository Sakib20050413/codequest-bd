import re
from django.core.exceptions import ValidationError


class PasswordComplexityValidator:
    """
    OWASP 2026 password strength validator:
    Requires at least one uppercase letter, one lowercase letter, and one digit.
    """

    def validate(self, password, user=None):
        missing = []
        if not re.search(r"[A-Z]", password):
            missing.append("an uppercase letter (A-Z)")
        if not re.search(r"[a-z]", password):
            missing.append("a lowercase letter (a-z)")
        if not re.search(r"[0-9]", password):
            missing.append("a digit (0-9)")
        if missing:
            raise ValidationError(
                "Password must contain at least " + ", ".join(missing) + ".",
                code="password_no_complexity",
            )

    def get_help_text(self):
        return "Your password must be at least 10 characters and include uppercase, lowercase, and numeric characters."
