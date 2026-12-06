"""
Change password GET must require login.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class ChangePasswordTests(TestCase):
    """Test password change page"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="pw_user", password="dummy_password_for_tests"
        )

    def test_requires_login(self):
        resp = self.client.get(reverse("change_password"))
        self.assertEqual(resp.status_code, 302)
