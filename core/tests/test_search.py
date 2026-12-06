"""
Pet search tests
"""
# pylint: disable=no-member
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Pet


class SearchTests(TestCase):
    def test_search_page(self):
        resp = self.client.get(reverse("pet_search"))
        self.assertEqual(resp.status_code, 200)
