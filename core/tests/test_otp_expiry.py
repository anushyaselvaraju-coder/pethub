"""
Test OTP expiry helper.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from django.contrib.auth.models import User

from core.models import OTP


class OTPExpiryTests(TestCase):
    """Check OTP expiry logic."""

    def test_expired(self):
        user = User.objects.create_user("otpuser", password="dummy_password_for_tests")
        otp = OTP.objects.create(
            user=user,
            code="123456",
            created_at=timezone.now() - timedelta(minutes=10)
        )
        self.assertTrue(otp.is_expired())

    def test_not_expired(self):
        user = User.objects.create_user("otpfresh", password="dummy_password_for_tests")
        otp = OTP.objects.create(
            user=user,
            code="123456",
            created_at=timezone.now()
        )
        self.assertFalse(otp.is_expired())
