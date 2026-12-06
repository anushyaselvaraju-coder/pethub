"""
Admin dashboard
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class AdminDashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin",
            password="dummy_password_for_tests",
            email="admin@test.com"
        )

    def test_admin_dashboard(self):
        self.client.login(username="admin", password="dummy_password_for_tests")
        response = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(response.status_code, 200)
