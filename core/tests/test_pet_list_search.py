"""
Basic tests for pet list and search pages.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Profile, Pet


class PetListSearchTests(TestCase):
    """Ensure list and search pages load without error."""

    def setUp(self):
        """Create dummy pets."""
        vendor = User.objects.create_user(
            username="vendor1",
            password="dummy_password_for_tests"
        )
        Profile.objects.create(user=vendor, role="vendor")

        Pet.objects.create(
            name="TestDog",
            pet_type="dog",
            breed="Labrador",
            age=3,
            price=1000,
            description="test desc",
            vendor=vendor,
        )

    def test_pet_list(self):
        """GET should return OK."""
        resp = self.client.get(reverse("pet_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "TestDog")

    def test_pet_search(self):
        """Search should return pets."""
        resp = self.client.get(reverse("pet_search"), {"q": "Dog"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "TestDog")
