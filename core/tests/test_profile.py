"""
Tests for profile view.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class ProfileTests(TestCase):
    """Test profile page view."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="dummy_password_for_tests"
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse("profile"))
        # Should redirect unauthenticated users
        self.assertEqual(response.status_code, 302)

    def test_profile_authenticated(self):
        self.client.login(username="testuser", password="dummy_password_for_tests")
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
