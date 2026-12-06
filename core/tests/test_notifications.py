"""
Tests for user notifications listing and marking as read.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from core.models import Profile, Notification


class NotificationViewTests(TestCase):
    """Tests notification listing and marking read."""

    def setUp(self):
        """Create a user with sample notifications."""
        self.user = User.objects.create_user(
            username="notif_user",
            password="dummy_password_for_tests",
        )
        Profile.objects.create(user=self.user, role="customer")

        Notification.objects.create(
            user=self.user,
            message="Test notification 1",
            is_read=False,
        )
        Notification.objects.create(
            user=self.user,
            message="Test notification 2",
            is_read=False,
        )

    def test_notifications_require_login(self):
        """Non-logged-in users should be redirected."""
        response = self.client.get(reverse("notifications"))
        self.assertEqual(response.status_code, 302)

    def test_list_notifications(self):
        """Logged-in user should see their notifications."""
        self.client.login(username="notif_user", password="dummy_password_for_tests")
        response = self.client.get(reverse("notifications"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test notification")

    def test_mark_as_read(self):
        """POST should mark notifications as read."""
        self.client.login(username="notif_user", password="dummy_password_for_tests")

        self.client.post(reverse("mark_notifications_read"))

        self.assertEqual(
            Notification.objects.filter(
                user=self.user,
                is_read=False
            ).count(),
            0,
    )
