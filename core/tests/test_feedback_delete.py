"""
Tests for deleting feedback.
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Pet, Feedback


class FeedbackDeleteTests(TestCase):
    """Ensure only logged-in user can delete feedback."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="feeduser",
            password="dummy_password_for_tests",
        )

        pet = Pet.objects.create(
            name="Dog",
            pet_type="dog",
            breed="Lab",
            age=3,
            price=2000,
            description="Test",
            vendor=self.user,
        )

        self.feedback = Feedback.objects.create(
            pet=pet,
            user=self.user,
            rating=5,
            comment="Test comment",
        )

    def test_delete_feedback_requires_login(self):
        """Anonymous must be redirected."""
        resp = self.client.post(
            reverse("delete_feedback", kwargs={"pk": self.feedback.pk})
        )
        self.assertEqual(resp.status_code, 302)

    def test_delete_feedback_logged_in(self):
        """Logged-in user can delete with POST."""
        self.client.login(username="feeduser", password="dummy_password_for_tests")

        resp = self.client.post(
            reverse("delete_feedback", kwargs={"pk": self.feedback.pk})
        )

        # must be redirect (302) to pet detail
        self.assertEqual(resp.status_code, 302)

        # feedback must be deleted
        self.assertFalse(
            Feedback.objects.filter(pk=self.feedback.pk).exists()
        )
