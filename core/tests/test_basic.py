"""
Basic unit tests for the Pet model and homepage view in the PetHub application.

"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Pet


class PetModelTests(TestCase):
    """
    Tests for validating the Pet model functionality.
    """

    def setUp(self):
        """
        Create a test vendor user to associate with Pet objects.
        """
        self.vendor = User.objects.create_user(
            username="vendor_test",
            password="dummy_password_for_tests"
        )

    def test_create_pet_success(self):
        """
        Test that a Pet instance can be created with valid required fields.
        """
        pet = Pet.objects.create(
            name="Testy",
            pet_type="dog",
            breed="Labrador",
            age=3,
            price=200.00,
            description="A friendly test pet.",
            vendor=self.vendor,
        )

        # Validate attributes
        self.assertEqual(pet.name, "Testy")
        self.assertEqual(pet.pet_type, "dog")
        self.assertEqual(pet.breed, "Labrador")
        self.assertEqual(pet.age, 3)
        self.assertEqual(float(pet.price), 200.00)

        # Validate string representation
        self.assertEqual(str(pet), "Testy")


class HomePageTests(TestCase):
    """
    Tests for validating the homepage view behavior.
    """

    def setUp(self):
        """
        Create an authenticated user to access the login_required home view.
        """
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

    def test_home_page_status_code(self):
        """
        Ensure the homepage returns HTTP 200 for logged-in users.
        """
        self.client.login(username="testuser", password="testpassword123")

        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_home_page_contains_expected_content(self):
        """
        Verify the homepage contains expected content strings.
        """
        self.client.login(username="testuser", password="testpassword123")

        response = self.client.get(reverse("home"))
        self.assertContains(response, "Welcome to PetHub")
        self.assertContains(response, "Browse All type of Pets")
