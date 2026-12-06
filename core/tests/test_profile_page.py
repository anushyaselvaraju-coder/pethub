"""
Tests for profile view access and basic rendering.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile


class ProfilePageTests(TestCase):
    """Ensure profile requires login and loads."""

    def setUp(self):
        """Create a user/profile."""
        self.user = User.objects.create_user(
            username="prof_user",
            password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.user, role="customer")

    def test_requires_login(self):
        """Anon → redirect to login."""
        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login", resp.url)

    def test_loads_for_logged_user(self):
        """Logged user can open profile."""
        self.client.login(username="prof_user", password="dummy_password_for_tests")
        resp = self.client.get(reverse("profile"))

        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.user.username)
