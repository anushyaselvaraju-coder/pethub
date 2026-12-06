"""
Tests chat view access
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from django.test import TestCase
from django.urls import reverse


class ChatRoomTests(TestCase):
    def test_chat_requires_login(self):
        resp = self.client.get(reverse("chat_room", kwargs={"appointment_id": 1}))
        self.assertEqual(resp.status_code, 302)
