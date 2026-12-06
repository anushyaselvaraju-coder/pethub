"""
Tests adoption certificate PDF.
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from core.models import Pet, Invoice, Profile, Order


class AdoptionCertificateTests(TestCase):

    def setUp(self):
        """Create a user, profile, pet, order, invoice."""
        self.user = User.objects.create_user(
            username="certuser",
            password="testpassword123"
        )
        Profile.objects.create(user=self.user, role="customer")

        self.pet = Pet.objects.create(
            name="Buddy",
            pet_type="dog",
            breed="Labrador",
            age=3,
            price=5000,
            description="desc",
            vendor=self.user,
        )

        self.order = Order.objects.create(
            customer=self.user,
            pet=self.pet,
            quantity=1,
            total_price=5000,
            status='completed'
        )

        self.invoice = Invoice.objects.create(
            customer=self.user,
            pet=self.pet,
            invoice_number="CERT111",
            amount=5000,
        )

    def test_certificate_requires_login(self):
        """Anonymous should redirect."""
        url = reverse("adoption_certificate",
                      kwargs={"order_id": self.order.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)

    def test_logged_in_can_download_certificate(self):
        """Logged user should get certificate."""
        self.client.login(username="certuser", password="testpassword123")
        url = reverse("adoption_certificate",
                      kwargs={"order_id": self.order.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
