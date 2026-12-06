"""
Tests for OTP verification flow.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile


class OTPTests(TestCase):
    """Test OTP views."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="otp_user",
            password="dummy_password_for_tests",
        )
        # create profile because view may access profile.role
        Profile.objects.create(user=self.user, role="customer")

    def test_verify_otp_page_requires_login(self):
        resp = self.client.get(reverse("verify_otp"))
        self.assertEqual(resp.status_code, 302)

    def test_verify_otp_submit_requires_login(self):
        resp = self.client.post(reverse("verify_otp_submit"))
        self.assertEqual(resp.status_code, 302)
