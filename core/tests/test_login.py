"""
Tests for the login view.
"""

# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class LoginTests(TestCase):
    """Tests to verify login page behaviour."""

    def setUp(self):
        """Create a test user."""
        self.user = User.objects.create_user(
            username="testlogin",
            password="testpassword123",
            email="test@test.com"
        )

    def test_login_get(self):
        """Login page should be accessible via GET."""
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
