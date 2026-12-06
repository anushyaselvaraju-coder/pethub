"""
Homepage access tests.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Profile


class HomeTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user("x", password="dummy_password_for_tests")
        Profile.objects.create(user=self.user)

    def test_home_requires_login(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 302)

    def test_home_logged_in(self):
        self.client.login(username="x", password="dummy_password_for_tests")
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
