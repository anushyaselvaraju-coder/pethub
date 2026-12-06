"""
Tests notifications page access.
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

class NotificationsPageTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            "noteuser",
            password="dummy_password_for_tests"
        )

    def test_requires_login(self):
        resp = self.client.get(reverse("notifications"))
        self.assertEqual(resp.status_code, 302)

    def test_logged_in(self):
        self.client.login(username="noteuser", password="dummy_password_for_tests")
        resp = self.client.get(reverse("notifications"))
        self.assertEqual(resp.status_code, 200)
