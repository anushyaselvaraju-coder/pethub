"""
Test logout works.
"""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class LogoutRedirectTests(TestCase):
    """Logout should return a valid response."""

    def setUp(self):
        self.user = User.objects.create_user("logout_test", password="testpassword123")

    def test_logout_redirect(self):
        self.client.login(username="logout_test", password="testpassword123")
        resp = self.client.get(reverse("logout"))

        self.assertIn(resp.status_code, (200, 302))
