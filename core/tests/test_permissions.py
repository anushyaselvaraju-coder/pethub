"""
Permission and access-control tests for protected views.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Profile, Pet


class AccessControlTests(TestCase):
    """Tests for login and role-based access on views."""

    def setUp(self):
        """Create a customer user and a vendor user with profiles."""
        # Customer user
        self.customer = User.objects.create_user(
            username="customer_user",
            password="dummy_password_for_tests",
        )
        Profile.objects.create(user=self.customer, role="customer")

        # Vendor user
        self.vendor = User.objects.create_user(
            username="vendor_user",
            password="dummy_password_for_tests",
        )
        Profile.objects.create(user=self.vendor, role="vendor")

    def test_profile_requires_login(self):
        """Unauthenticated users should be redirected from profile."""
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_customer_cannot_access_pet_create(self):
        """
        Customers should NOT be able to access the pet_create view.
        View logic: if role != 'vendor' -> redirect to pet_list.
        """
        self.client.login(username="customer_user", password="dummy_password_for_tests")

        response = self.client.get(reverse("pet_create"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("pet_list"))

    def test_vendor_can_access_pet_create(self):
        """Vendors SHOULD be able to access pet_create."""
        self.client.login(username="vendor_user", password="dummy_password_for_tests")

        response = self.client.get(reverse("pet_create"))

        self.assertEqual(response.status_code, 200)


class PetOwnershipTests(TestCase):
    """Tests that use the Pet model with an existing vendor."""

    def setUp(self):
        """Create a vendor and a pet owned by this vendor."""
        self.vendor = User.objects.create_user(
            username="vendor_owner",
            password="dummy_password_for_tests",
        )
        Profile.objects.create(user=self.vendor, role="vendor")

        self.pet = Pet.objects.create(
            name="Test Pet",
            pet_type="dog",
            breed="Labrador",
            age=2,
            price=Decimal("10.00"),
            description="Test description",
            vendor=self.vendor,
            available=True,
        )

    def test_vendor_can_see_pet_update_page(self):
        """
        A vendor who owns the pet should be able to open the edit page.
        This covers the 'correct user' branch in pet_update.
        """
        self.client.login(username="vendor_owner", password="dummy_password_for_tests")

        response = self.client.get(
            reverse("pet_update", kwargs={"pk": self.pet.pk})
        )

        self.assertEqual(response.status_code, 200)
