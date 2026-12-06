"""
Home view permission tests.
"""
from django.test import TestCase
from django.urls import reverse


class HomeViewTests(TestCase):
    """Home requires authentication."""

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 302)
