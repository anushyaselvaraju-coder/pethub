"""
Forms for user registration, pets, appointments, and rescheduling.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=too-few-public-methods

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Appointment, Pet, Profile


class UserRegisterForm(UserCreationForm):
    """Form for registering a new user."""

    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('vendor', 'Vendor'),
        ('doctor', 'Doctor'),
    ]

    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        """Meta settings for UserRegisterForm."""
        model = User
        fields = ["username", "email", "password1", "password2", "role"]

    def save(self, commit=True):
        """Save user and create profile."""
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()
            Profile.objects.create(user=user, role=self.cleaned_data["role"])
        return user


class AppointmentForm(forms.ModelForm):
    """Form for booking an appointment."""

    def __init__(self, *args, user=None, **kwargs):
        """Filter pets and doctors for the user."""
        super().__init__(*args, **kwargs)

        if user:
            self.fields["pet"].queryset = Pet.objects.filter(
                order__customer=user
            ).distinct()

            self.fields["doctor"].queryset = User.objects.filter(
                profile__role="doctor"
            )

    class Meta:
        """Meta settings for AppointmentForm."""
        model = Appointment
        fields = ["doctor", "pet", "appointment_date", "description"]
        widgets = {
            "appointment_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class PetForm(forms.ModelForm):
    """Form for creating or editing pets."""

    class Meta:
        """Meta settings for PetForm."""
        model = Pet
        fields = [
            "name", "pet_type", "breed", "age",
            "price", "description", "image"
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "age": forms.NumberInput(attrs={"min": 0, "max": 30}),
            "price": forms.NumberInput(attrs={"min": 0, "step": "0.01"}),
        }


class RescheduleForm(forms.ModelForm):
    """Form for rescheduling an appointment."""

    class Meta:
        """Meta settings for RescheduleForm."""
        model = Appointment
        fields = ["appointment_date"]
        widgets = {
            "appointment_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            )
        }

    def __init__(self, *args, **kwargs):
        """Set allowed date formats."""
        super().__init__(*args, **kwargs)
        self.fields["appointment_date"].input_formats = ["%Y-%m-%dT%H:%M"]
        