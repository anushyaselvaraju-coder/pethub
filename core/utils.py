"""
Utility helpers and notification utilities for the project.
"""
# pylint: disable=no-member
import secrets
import string

# Django / local imports AFTER standard library
from .models import Notification


def create_notification(user, message, url="#"):
    """
    Create and store a notification for a user.
    """
    Notification.objects.create(
        user=user,
        message=message,
        url=url,
    )


def generate_random_code(length: int = 6) -> str:
    """
    Generate a cryptographically secure numeric OTP-like code.
    Default length = 6.
    """
    digits = string.digits
    return ''.join(secrets.choice(digits) for _ in range(length))
