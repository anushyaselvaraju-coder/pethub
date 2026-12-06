"""
Tests cancel and reschedule appointment views.
"""
# pylint: disable=no-member
from datetime import datetime, timedelta
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Pet, Appointment, Profile


class AppointmentActionsTests(TestCase):
    """Tests appointment cancel/reschedule require login."""

    def setUp(self):
        # users
        self.customer = User.objects.create_user(
            username="cust", password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.customer)

        self.doctor = User.objects.create_user(
            username="doc", password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.doctor, role="doctor")

        self.pet = Pet.objects.create(
            name="test",
            pet_type="dog",
            breed="bb",
            age=1,
            price=40,
            description="d",
            vendor=self.doctor
        )

        # appointment must comply with model fields
        self.appointment = Appointment.objects.create(
            customer=self.customer,
            pet=self.pet,
            doctor=self.doctor,
            appointment_date=datetime.now(),
            description="xx",
        )

    def test_cancel_requires_login(self):
        url = reverse("cancel_appointment", kwargs={"pk": self.appointment.pk})
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 302)

    def test_reschedule_requires_login(self):
        url = reverse("reschedule_appointment_submit", kwargs={"pk": self.appointment.pk})
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 302)
