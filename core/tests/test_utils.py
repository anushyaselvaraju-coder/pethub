"""
Tests for utility helpers in core.utils
"""
# pylint: disable=no-member

from django.test import TestCase
from django.contrib.auth.models import User

from core.utils import generate_random_code, create_notification
from core.models import Notification


class UtilsTests(TestCase):
    """Tests for functions in utils"""

    def test_generate_random_code(self):
        """Generated code must contain exactly 6 digits"""
        code = generate_random_code()

        self.assertEqual(len(code), 6)
        self.assertTrue(code.isdigit())

    def test_create_notification(self):
        """create_notification should create a Notification object"""
        user = User.objects.create_user("tester")

        create_notification(
            user=user,
            message="Testing",
            url="/test/"
        )

        note = Notification.objects.filter(user=user).first()
        self.assertIsNotNone(note)
        self.assertEqual(note.message, "Testing")
        self.assertEqual(note.url, "/test/")
