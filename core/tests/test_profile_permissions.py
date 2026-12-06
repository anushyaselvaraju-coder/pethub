"""
Profile must require login.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse


class ProfilePermissionTests(TestCase):
    """Verify profile access"""

    def test_requires_login(self):
        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 302)
