"""
Models for the PetHub application.

"""
# pylint: disable=no-member

from datetime import timedelta

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone



class Profile(models.Model):
    """Stores extra user information such as role, phone, bio and verification."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=20,
        choices=[
            ('customer', 'Customer'),
            ('vendor', 'Vendor'),
            ('doctor', 'Doctor'),
            ('admin', 'Admin'),
        ],
        default='customer'
    )
    bio = models.TextField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Pet(models.Model):
    """Represents a pet that can be viewed or purchased."""
    PET_TYPES = [
        ('dog', 'Dog'), ('cat', 'Cat'), ('bird', 'Bird'),
        ('fish', 'Fish'), ('other', 'Other')
    ]
    name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=10, choices=PET_TYPES)
    breed = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='pets/', blank=True, null=True)
    available = models.BooleanField(default=True)
    vendor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pets')

    def __str__(self):
        return str(self.name)


class Order(models.Model):
    """Stores a customer's purchase order for a pet."""
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('completed', 'Completed')],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.pet.name}"


class Appointment(models.Model):
    """Represents an appointment between a customer and a doctor."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ]

    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doctor_appointments')
    appointment_date = models.DateTimeField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_rescheduled = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.pet.name} - {self.appointment_date}"


class Notification(models.Model):
    """Stores system notifications for users."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.message)


class Feedback(models.Model):
    """Customer feedback and rating for a pet."""
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name='feedbacks')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.pet.name} ({self.rating}★)"


class OTP(models.Model):
    """Stores a one-time password for account verification."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6,blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def is_expired(self):
        """Returns True if OTP is older than 5 minutes."""
        return timezone.now() > self.created_at + timedelta(minutes=5)

    def __str__(self):
        return f"OTP for {self.user.username}"


class Invoice(models.Model):
    """Stores invoice information for completed purchases."""
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=20, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.invoice_number)


class ChatMessage(models.Model):
    """Represents a single message between doctor and customer."""
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Msg from {self.sender.username} at {self.timestamp}"
        