"""
Vendor public profile tests.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile


class VendorPublicProfileTests(TestCase):
    """Simple vendor profile tests."""

    def setUp(self):
        self.vendor = User.objects.create_user(
            username="v1",
            password="dummy_password_for_tests"
        )
        Profile.objects.create(user=self.vendor, role="vendor")

    def test_vendor_page(self):
        url = reverse("vendor_public_profile", kwargs={"vendor_id": self.vendor.id})
        resp = self.client.get(url)
        self.assertIn(resp.status_code, (200, 302))
