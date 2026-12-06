"""
Application configuration for the PetHub core app.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configuration settings for the core application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
