"""
Tests for pet detail view.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Profile, Pet


class PetDetailTests(TestCase):
    """Ensure pet detail loads properly."""

    def setUp(self):
        """Create sample pet."""
        vendor = User.objects.create_user(
            username="vendor_pet",
            password="password"
        )
        Profile.objects.create(user=vendor, role="vendor")

        self.pet = Pet.objects.create(
            name="DetailDog",
            pet_type="dog",
            breed="Labrador",
            age=2,
            price=700,
            description="Good dog",
            vendor=vendor,
        )

    def test_detail_page(self):
        """Should return success."""
        resp = self.client.get(
            reverse("pet_detail", kwargs={"pk": self.pet.pk})
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "DetailDog")

    def test_not_found(self):
        """Invalid pk should return 404."""
        resp = self.client.get(
            reverse("pet_detail", kwargs={"pk": 99999})
        )
        self.assertEqual(resp.status_code, 404)
