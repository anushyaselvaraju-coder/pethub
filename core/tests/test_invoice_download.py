"""
Tests invoice PDF download permissions.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from core.models import Pet, Invoice, Profile


class InvoiceDownloadTests(TestCase):
    """Ensure invoice PDF respects authentication."""

    def setUp(self):
        """Create user, pet and invoice."""
        self.user = User.objects.create_user(
            username="invuser",
            password="testpassword123",
        )
        Profile.objects.create(user=self.user, role="customer")

        pet = Pet.objects.create(
            name="Test Pet",
            pet_type="dog",
            breed="Test",
            age=2,
            price=2000,
            description="desc",
            vendor=self.user,
        )

        self.invoice = Invoice.objects.create(
            customer=self.user,
            pet=pet,
            invoice_number="ABC123",
            amount=2000,
        )

    def test_download_requires_login(self):
        """Anonymous should redirect."""
        url = reverse("download_invoice_pdf",
                      kwargs={"invoice_number": self.invoice.invoice_number})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)

    def test_logged_in_can_download(self):
        """Logged user receives PDF."""
        self.client.login(username="invuser", password="testpassword123")
        url = reverse("download_invoice_pdf",
                      kwargs={"invoice_number": self.invoice.invoice_number})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
