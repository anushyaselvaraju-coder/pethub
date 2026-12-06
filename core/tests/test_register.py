"""
Register page simple test
"""

from django.test import TestCase
from django.urls import reverse


class RegisterTests(TestCase):
    def test_register_view(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)
