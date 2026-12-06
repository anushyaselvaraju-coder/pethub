"""
Test pet search view basic response.
"""
from django.test import TestCase
from django.urls import reverse


class SearchViewTests(TestCase):
    """Search should always return 200 even if no data."""

    def test_search_basic(self):
        resp = self.client.get(reverse("pet_search"))
        self.assertEqual(resp.status_code, 200)
