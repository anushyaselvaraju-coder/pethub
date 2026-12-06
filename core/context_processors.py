"""
Custom context processors for the PetHub application.

"""
# pylint: disable=no-member
from .models import Notification
def notification_count(request):
    """
    Return the number of unread notifications for the logged-in user.
    Returns:
        dict: A dictionary containing 'unread_notifications'.
    """
    if request.user.is_authenticated:
        unread = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        return {'unread_notifications': unread}

    return {'unread_notifications': 0}
