"""
Tests for user logout functionality.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class LogoutTests(TestCase):
    """Ensure logout behaves correctly."""

    def setUp(self):
        """Create a test user and login."""
        self.user = User.objects.create_user(
            username="testlogout",
            password="dummy_password_for_tests",
            email="logout@test.com"
        )
        self.client.login(username="testlogout", password="dummy_password_for_tests")

    def test_logout(self):
        """Logout should return success (200) page."""
        resp = self.client.get(reverse("logout"))
        self.assertEqual(resp.status_code, 200)
