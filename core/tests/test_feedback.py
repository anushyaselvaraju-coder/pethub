"""
Feedback view tests.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Pet, Feedback


class FeedbackTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="u", password="dummy_password_for_tests")
        self.client.login(username="u", password="dummy_password_for_tests")

        self.pet = Pet.objects.create(
            name="Puppy",
            pet_type="dog",
            breed="Labrador",
            age=1,
            price=50,
            description="test dog",
            vendor=self.user
        )

    def test_add_feedback(self):
        """POST feedback should redirect."""
        resp = self.client.post(
            reverse("pet_detail", args=[self.pet.pk]),
            {
                "rating": 5,
                "comment": "Nice!"
            }
        )
        self.assertEqual(resp.status_code, 302)
