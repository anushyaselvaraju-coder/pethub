"""
Unit tests for the homepage view of the PetHub application.

"""
# pylint: disable=no-member

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class HomeViewTests(TestCase):
    """
    Test suite for validating the homepage view functionality.
    """

    def setUp(self):
        """
        Create a test user so the view can be accessed
        (homepage is protected by login_required).
        """
        self.username = "testuser"
        self.password = "dummy_password_for_tests"

        self.user = User.objects.create_user(
            username=self.username,
            password=self.password
        )

        # Pre-calculate URL to avoid repeated reverse() calls (Sonar recommendation)
        self.home_url = reverse("home")

    def test_home_page_status_code(self):
        """
        Ensure the homepage returns HTTP 200 (success)
        when the user is authenticated.
        """
        self.client.login(username=self.username, password=self.password)

        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 200)

    def test_home_page_contains_expected_text(self):
        """
        Verify that the homepage displays key UI content
        intended for the user.
        """
        self.client.login(username=self.username, password=self.password)

        response = self.client.get(self.home_url)

        expected_texts = [
            "Welcome to PetHub",
            "Browse All type of Pets",
        ]

        for text in expected_texts:
            with self.subTest(text=text):
                self.assertContains(response, text)
