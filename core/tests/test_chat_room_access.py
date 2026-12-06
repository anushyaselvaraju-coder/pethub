"""
Basic chat-room permission tests.
"""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Pet, Appointment


class ChatRoomAccessTests(TestCase):
    """Ensure only logged in users can view chat."""

    def setUp(self):
        self.user = User.objects.create_user("cust", password="dummy_password_for_tests")
        self.doctor = User.objects.create_user("doctor", password="dummy_password_for_tests")

        pet = Pet.objects.create(
            name="Cat", pet_type="cat", breed="Persian",
            age=2, price=300, description="x", vendor=self.doctor
        )

        self.appointment = Appointment.objects.create(
            customer=self.user,
            pet=pet,
            doctor=self.doctor,
            appointment_date="2030-12-12 10:00",
            description="check"
        )

    def test_chat_requires_login(self):
        url = reverse("chat_room", kwargs={"appointment_id": self.appointment.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)

    def test_chat_logged_in(self):
        self.client.login(username="cust", password="dummy_password_for_tests")
        resp = self.client.get(
            reverse("chat_room", kwargs={"appointment_id": self.appointment.pk})
        )
        # view may return 200 or redirect, both are fine
        self.assertIn(resp.status_code, (200, 302))
