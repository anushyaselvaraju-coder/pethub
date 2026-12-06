"""
Tests for appointment creation view.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile

class AppointmentViewTests(TestCase):
    """Test appointment create view"""

    def setUp(self):
        self.customer = User.objects.create_user(
            username="customer",
            password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.customer, role="customer")

    def test_appointment_create_page(self):
        """Customer should access appointment page."""
        self.client.login(username="customer", password="dummy_password_for_tests")
        response = self.client.get(reverse("appointment_create"))
        self.assertEqual(response.status_code, 200)
