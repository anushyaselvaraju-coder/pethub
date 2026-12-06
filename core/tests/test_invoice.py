"""
Invoice detail should require login.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Pet, Invoice


class InvoiceTests(TestCase):
    """Invoice tests"""

    def setUp(self):
        self.user = User.objects.create_user("cust", password="dummy_password_for_tests")
        self.vendor = User.objects.create_user("vend", password="dummy_password_for_tests")
        self.pet = Pet.objects.create(
            name="Dog",
            pet_type="dog",
            breed="x",
            age=2,
            price=100,
            vendor=self.vendor
        )
        self.invoice = Invoice.objects.create(
            customer=self.user,
            pet=self.pet,
            invoice_number="INV999",
            amount=100
        )

    def test_requires_login(self):
        resp = self.client.get(reverse("invoice_detail", kwargs={"invoice_number": "INV999"}))
        self.assertEqual(resp.status_code, 302)
