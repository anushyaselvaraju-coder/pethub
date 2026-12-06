"""
Tests for profile view.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Profile


class ProfileViewTests(TestCase):
    """Ensure profile page access rules."""

    def setUp(self):
        """Create user and profile."""
        self.user = User.objects.create_user(
            username="profuser",
            password="testpassword123",
        )
        Profile.objects.create(user=self.user, role="customer")

    def test_profile_requires_login(self):
        """Anonymous should redirect."""
        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 302)

    def test_profile_logged_in(self):
        """Logged-in user should access profile."""
        self.client.login(username="profuser", password="testpassword123")
        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 200)
