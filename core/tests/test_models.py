"""
Unit tests for all database models in the PetHub application.

"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime

from core.models import (
    Pet,
    Order,
    Appointment,
    Feedback,
    OTP,
    Invoice,
)


class PetModelTests(TestCase):
    """
    Tests for validating the Pet model functionality.
    """

    def setUp(self):
        """
        Create a vendor user for associating with Pet objects.
        """
        self.vendor = User.objects.create_user(
            username="vendor_user",
            password="password123",
        )

        self.default_pet_data = {
            "name": "Testy",
            "pet_type": "dog",
            "breed": "Labrador",
            "age": 3,
            "price": 200.00,
            "description": "Friendly dog",
            "vendor": self.vendor,
        }

    def test_create_pet(self):
        """
        Ensure a Pet instance is created correctly with required fields.
        """
        pet = Pet.objects.create(**self.default_pet_data)

        expected_values = {
            pet.name: "Testy",
            pet.pet_type: "dog",
            str(pet): "Testy",
        }

        for actual, expected in expected_values.items():
            with self.subTest(actual=actual, expected=expected):
                self.assertEqual(actual, expected)


class OrderModelTests(TestCase):
    """
    Tests for validating the Order model behavior.
    """

    def setUp(self):
        """
        Create a customer, vendor, and a pet for order testing.
        """
        self.customer = User.objects.create_user("customer", password="dummy_password_for_tests")
        self.vendor = User.objects.create_user("vendor", password="dummy_password_for_tests")

        self.pet = Pet.objects.create(
            name="Doggo",
            pet_type="dog",
            breed="Pug",
            age=2,
            price=150.00,
            description="Cute pug",
            vendor=self.vendor,
        )

    def test_create_order(self):
        """
        Ensure an Order instance is created successfully.
        """
        order = Order.objects.create(
            customer=self.customer,
            pet=self.pet,
            quantity=1,
            total_price=150.00,
        )

        expected_str = f"Order {order.id} - {self.pet.name}"
        self.assertEqual(str(order), expected_str)


class AppointmentModelTests(TestCase):
    """
    Tests for validating Appointment model functionality.
    """

    def setUp(self):
        """
        Create customer, vendor, doctor, and pet for appointment creation.
        """
        self.customer = User.objects.create_user("customer", password="dummy_password_for_tests")
        self.vendor = User.objects.create_user("vendor", password="dummy_password_for_tests")
        self.doctor = User.objects.create_user("doctor", password="dummy_password_for_tests")

        self.pet = Pet.objects.create(
            name="Kitty",
            pet_type="cat",
            breed="Persian",
            age=1,
            price=100.00,
            description="White cat",
            vendor=self.vendor,
        )

    def test_create_appointment(self):
        """
        Verify appointment creation and string output.
        """
        appointment_date = timezone.make_aware(
            datetime(2025, 1, 1, 10, 0, 0)  
        )

        appt = Appointment.objects.create(
            customer=self.customer,
            pet=self.pet,
            doctor=self.doctor,
            appointment_date=appointment_date,
            description="Checkup",
        )

        self.assertIn(self.pet.name, str(appt))


class FeedbackModelTests(TestCase):
    """
    Tests for validating Feedback model behavior.
    """

    def setUp(self):
        """
        Prepare user, vendor, and pet for feedback testing.
        """
        self.user = User.objects.create_user("user", password="dummy_password_for_tests")
        self.vendor = User.objects.create_user("vendor", password="dummy_password_for_tests")

        self.pet = Pet.objects.create(
            name="Bunny",
            pet_type="other",
            breed="Rabbit",
            age=1,
            price=50.00,
            description="White rabbit",
            vendor=self.vendor,
        )

    def test_feedback(self):
        """
        Ensure feedback object is created properly.
        """
        feedback = Feedback.objects.create(
            pet=self.pet,
            user=self.user,
            rating=5,
            comment="Excellent pet!",
        )

        expected_str_part = "5★"
        self.assertIn(expected_str_part, str(feedback))


class OTPModelTests(TestCase):
    """
    Tests for validating OTP model behavior.
    """

    def setUp(self):
        """
        Create a test user for OTP creation.
        """
        self.user = User.objects.create_user("user", password="dummy_password_for_tests")

    def test_otp_not_expired_initially(self):
        """
        Ensure OTP is not expired immediately upon creation.
        """
        otp = OTP.objects.create(user=self.user, code="123456")
        self.assertFalse(otp.is_expired())


class InvoiceModelTests(TestCase):
    """
    Tests for validating Invoice model behavior.
    """

    def setUp(self):
        """
        Create customer, vendor, and pet for invoice testing.
        """
        self.customer = User.objects.create_user("customer", password="dummy_password_for_tests")
        self.vendor = User.objects.create_user("vendor", password="dummy_password_for_tests")

        self.pet = Pet.objects.create(
            name="Max",
            pet_type="dog",
            breed="Husky",
            age=2,
            price=250.00,
            description="Fluffy dog",
            vendor=self.vendor,
        )

    def test_invoice_string_output(self):
        """
        Verify string conversion of Invoice model.
        """
        invoice = Invoice.objects.create(
            customer=self.customer,
            pet=self.pet,
            invoice_number="INV123",
            amount=250.00,
        )

        self.assertEqual(str(invoice), "INV123")
