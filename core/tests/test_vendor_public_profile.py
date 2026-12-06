"""
Vendor profile public page tests.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile


class VendorPublicProfileTests(TestCase):
    def setUp(self):
        self.vendor = User.objects.create_user(
            username="vendor123",
            password="dummy_password_for_tests",
        )
        Profile.objects.create(user=self.vendor, role="vendor")

    def test_public_profile_unauthenticated(self):
        resp = self.client.get(
            reverse("vendor_public_profile", kwargs={"vendor_id": self.vendor.id})
        )
        self.assertEqual(resp.status_code, 200)
