"""
Tests feedback page requires login.
"""
# pylint: disable=no-member
"""
Tests feedback page access
"""
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Pet, Profile


class FeedbackTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user("u1", password="dummy_password_for_tests")
        Profile.objects.create(user=self.u)

        self.pet = Pet.objects.create(
            name="Tom",
            pet_type="cat",
            breed="Persian",
            age=2,
            price=300,
            description="test",
            vendor=self.u,
        )

    def test_feedback_requires_login(self):
        url = reverse("give_feedback", kwargs={"pet_id": self.pet.id})
        # GET forbidden but should redirect to login
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)

    def test_feedback_logged_in(self):
        self.client.login(username="u1", password="dummy_password_for_tests")
        url = reverse("give_feedback", kwargs={"pet_id": self.pet.id})
        # Must POST because give_feedback only accepts POST
        resp = self.client.post(url, {"rating": 5, "comment": "Nice!"})
        # POST should redirect somewhere
        self.assertIn(resp.status_code, (200, 302))
