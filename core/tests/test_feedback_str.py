"""
Test feedback __str__
"""
# pylint: disable=no-member
from django.test import TestCase
from django.contrib.auth.models import User
from core.models import Pet, Feedback


class FeedbackStrTests(TestCase):
    """Ensure __str__ returns correct format."""

    def test_feedback_str(self):
        user = User.objects.create_user("abc", password="xyz")
        pet = Pet.objects.create(
            name="Doggo",
            pet_type="dog",
            breed="Labrador",
            age=2,
            price=100.00,
            description="test",
            vendor=user,
        )
        fb = Feedback.objects.create(
            pet=pet, user=user, rating=5, comment="nice"
        )
        self.assertIn("Doggo", str(fb))
