"""
Invoice detail requires login.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors

from django.test import TestCase
from django.urls import reverse


class InvoicePageTests(TestCase):

    def test_invoice_requires_login(self):
        resp = self.client.get(reverse("invoice_detail", kwargs={"invoice_number": "ABC123"}))
        self.assertEqual(resp.status_code, 302)
