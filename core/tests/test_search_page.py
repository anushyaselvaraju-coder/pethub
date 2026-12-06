"""
Simple test for search page.
"""
from django.test import TestCase
from django.urls import reverse

class SearchPageTests(TestCase):
    def test_search_page_loads(self):
        resp = self.client.get(reverse("pet_search"))
        self.assertEqual(resp.status_code, 200)
