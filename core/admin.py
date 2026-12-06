"""
Django admin configuration for the PetHub application.

"""

from django.contrib import admin
from .models import (
    Profile, Pet, Order, Appointment,
    Notification, Feedback, OTP, Invoice, ChatMessage
)

admin.site.register(Profile)
admin.site.register(Pet)
admin.site.register(Order)
admin.site.register(Appointment)
admin.site.register(Notification)
admin.site.register(Feedback)
admin.site.register(OTP)
admin.site.register(Invoice)
admin.site.register(ChatMessage)
