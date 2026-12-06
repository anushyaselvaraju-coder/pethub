"""
Certificate view requires login.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class CertificateTests(TestCase):
    """Certificate tests"""

    def test_requires_login(self):
        resp = self.client.get(reverse("adoption_certificate", kwargs={"order_id": 1}))
        self.assertEqual(resp.status_code, 302)
