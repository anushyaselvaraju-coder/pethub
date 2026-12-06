"""
Payment page tests
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile, Pet


class PaymentViewTests(TestCase):
    def setUp(self):
        self.vendor = User.objects.create_user(
            username="vendorX",
            password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.vendor, role="vendor")

        self.pet = Pet.objects.create(
            name="Pet",
            pet_type="dog",
            breed="Lab",
            age=1,
            price=100,
            description="x",
            vendor=self.vendor,
        )

    def test_payment_requires_login(self):
        url = reverse("payment_page", kwargs={"pk": self.pet.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)
