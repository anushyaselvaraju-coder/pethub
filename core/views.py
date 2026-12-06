# -*- coding: utf-8 -*-
"""
Core views for PetHub application.
"""
# pylint: disable=no-member
# pylint: disable=too-many-ancestors
# pylint: disable=consider-using-get

import random
import secrets

# Third-party (Django, ReportLab)
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.views import (
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.core.mail import send_mail
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import (
    require_http_methods,
    require_GET,
    require_POST,
)
from django.views.decorators.csrf import csrf_protect
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from core.models import Profile, Pet

# Local app imports
from .forms import AppointmentForm, PetForm, UserRegisterForm
from .models import (
    Appointment,
    ChatMessage,
    Feedback,
    Invoice,
    Notification,
    OTP,
    Order,
    Pet,
    Profile,
)
from .utils import create_notification
PET_FORM_TEMPLATE = "core/pet_form.html"

# Recommended food list for different pet types (global)
FOOD_RECOMMENDATIONS = {
    "dog": ["Pedigree Adult Dry Dog Food", "Royal Canin Dog Food", "Chicken & Rice"],
    "cat": ["Whiskas Wet Food", "Royal Canin Cat Food", "Boiled Fish (No bones)"],
    "bird": ["Mixed Bird Seeds", "Fresh Fruits: Apple, Banana", "Leafy Greens"],
    "fish": ["High-quality Fish Flakes", "Worms / Brine Shrimp"],
    "other": ["Generic Pet Snacks", "Vegetables (depending on species)"],
}


# HOME
@require_GET
def home(request):
    """Render homepage."""
    return render(request, "core/home.html")


# PET LIST + SEARCH
@require_GET
def pet_list(request):
    """List pets, optional search by name."""
    query = request.GET.get("q", "")
    pets = Pet.objects.all()
    if query:
        pets = pets.filter(name__icontains=query)
    return render(
        request,
        "core/pet_list.html",
        {"pets": pets, "query": query},
    )


@require_http_methods(["GET", "POST"])
@csrf_protect
def pet_detail(request, pk):
    """Show pet details and allow feedback posting."""
    pet = get_object_or_404(Pet, pk=pk)
    feedback_list = Feedback.objects.filter(pet=pet)

    if request.method == "POST":
        Feedback.objects.create(
            pet=pet,
            user=request.user,
            rating=request.POST.get("rating"),
            comment=request.POST.get("comment"),
        )
        return redirect("pet_detail", pk=pet.pk)

    return render(
        request,
        "core/pet_detail.html",
        {"pet": pet, "feedback_list": feedback_list},
    )


@require_GET
def pet_search(request):
    """Search pets and show food recommendations for pet types."""
    query = request.GET.get("q", "").strip()
    results = []
    if query:
        results = Pet.objects.filter(
            Q(name__icontains=query)
            | Q(breed__icontains=query)
            | Q(pet_type__icontains=query)
        )

    recommendations = []
    q = query.lower()
    if q in FOOD_RECOMMENDATIONS:
        recommendations = FOOD_RECOMMENDATIONS[q]
    if not recommendations and results:
        pet_type = results.first().pet_type.lower()
        if pet_type in FOOD_RECOMMENDATIONS:
            recommendations = FOOD_RECOMMENDATIONS[pet_type]

    return render(
        request,
        "core/pet_search.html",
        {"query": query, "results": results, "recommendations": recommendations},
    )


# USER REGISTER
@require_http_methods(["GET", "POST"])
@csrf_protect
def register(request):
    """Register user and send OTP for verification."""
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)

            otp_code = str(secrets.randbelow(900000) + 100000)
            OTP.objects.update_or_create(user=user, defaults={"code": otp_code})

            send_mail(
                "Verify Your PetHub Account",
                f"Your OTP is {otp_code}",
                settings.EMAIL_HOST_USER,
                [user.email],
            )

            request.session["otp_user_id"] = user.id
            request.session["otp_purpose"] = "registration"
            return redirect("verify_otp")
    else:
        form = UserRegisterForm()

    return render(request, "core/register.html", {"form": form})


# PROFILE
@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def profile(request):
    """Display profile and related items based on role."""
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)

    appointments = None
    sold_pets = None
    orders = None

    if request.user.profile.role == "vendor":
        sold_pets = Order.objects.filter(pet__vendor=request.user, status="completed")
    elif request.user.profile.role == "customer":
        orders = Order.objects.filter(customer=request.user)
        appointments = Appointment.objects.filter(customer=request.user)
    elif request.user.profile.role == "doctor":
        appointments = Appointment.objects.filter(doctor=request.user)

    if request.method == "POST" and "update_profile" in request.POST:
        profile_obj.bio = request.POST.get("bio", "")
        profile_obj.address = request.POST.get("address", "")
        profile_obj.phone = request.POST.get("phone", "")
        profile_obj.save()
        messages.success(request, "Profile updated!")
        return redirect("profile")

    return render(
        request,
        "core/profile.html",
        {
            "profile": profile_obj,
            "appointments": appointments,
            "sold_pets": sold_pets,
            "orders": orders,
        },
    )


# APPOINTMENT CREATE
@login_required
@csrf_protect
@require_GET
def appointment_create(request):
    """Render appointment form (GET)."""
    if request.user.profile.role != "customer":
        messages.error(request, "Only customers can book appointments.")
        return redirect("pet_list")

    form = AppointmentForm(user=request.user)
    return render(request, "core/appointment_form.html", {"form": form})

@login_required
@csrf_protect
@require_POST
def appointment_create_submit(request):
    """Handle appointment creation (POST)."""
    if request.user.profile.role != "customer":
        messages.error(request, "Only customers can book appointments.")
        return redirect("pet_list")

    form = AppointmentForm(request.POST, user=request.user)
    if form.is_valid():
        appointment = form.save(commit=False)
        appointment.customer = request.user
        appointment.save()
        messages.success(request, "Appointment booked successfully!")
        return redirect("profile")

    return render(request, "core/appointment_form.html", {"form": form})


# PASSWORD CHANGE
@login_required
@csrf_protect
@require_GET
def change_password(request):
    """Render password change page (GET)."""
    form = PasswordChangeForm(request.user)
    return render(request, "core/change_password.html", {"form": form})
@login_required
@csrf_protect
@require_POST
def change_password_submit(request):
    """Handle password change submission (POST)."""
    form = PasswordChangeForm(request.user, request.POST)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Password updated!")
        return redirect("profile")

    return render(request, "core/change_password.html", {"form": form})



class CustomPasswordResetView(PasswordResetView):
    """Handle the initial password reset request and email delivery."""
    template_name = "core/password_reset.html"
    email_template_name = "core/password_reset_email.html"
    success_url = "/password_reset/done/"


class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Display the page shown after the reset email is successfully sent."""
    template_name = "core/password_reset_done.html"


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Allow the user to set a new password after clicking reset link."""
    template_name = "core/password_reset_confirm.html"
    success_url = "/password_reset/complete/"


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Show the confirmation page that password reset is complete."""
    template_name = "core/password_reset_complete.html"



# PET CRUD
@login_required
@csrf_protect
@require_GET
def pet_create(request):
    """Render pet creation form."""
    if request.user.profile.role != "vendor":
        messages.error(request, "Only vendors can add pets.")
        return redirect("pet_list")

    form = PetForm()
    return render(request, PET_FORM_TEMPLATE, {"form": form, "title": "Add Pet"})

@login_required
@csrf_protect
@require_POST
def pet_create_submit(request):
    """Handle pet creation submit."""
    if request.user.profile.role != "vendor":
        messages.error(request, "Only vendors can add pets.")
        return redirect("pet_list")

    form = PetForm(request.POST, request.FILES)
    if form.is_valid():
        pet = form.save(commit=False)
        pet.vendor = request.user
        pet.save()
        messages.success(request, f"{pet.name} added!")
        return redirect("pet_list")

    return render(request, PET_FORM_TEMPLATE, {"form": form, "title": "Add Pet"})

@login_required
@csrf_protect
@require_GET
def pet_update(request, pk):
    """Render pet update form."""
    pet = get_object_or_404(Pet, pk=pk)

    if pet.vendor != request.user:
        messages.error(request, "You can only edit your own pets.")
        return redirect("pet_list")

    form = PetForm(instance=pet)
    return render(request, PET_FORM_TEMPLATE, {"form": form, "title": "Edit Pet"})

@login_required
@csrf_protect
@require_POST
def pet_update_submit(request, pk):
    """Handle pet update."""
    pet = get_object_or_404(Pet, pk=pk)

    if pet.vendor != request.user:
        messages.error(request, "You can only edit your own pets.")
        return redirect("pet_list")

    form = PetForm(request.POST, request.FILES, instance=pet)
    if form.is_valid():
        form.save()
        messages.success(request, f"{pet.name} updated!")
        return redirect("pet_list")

    return render(request, PET_FORM_TEMPLATE, {"form": form, "title": "Edit Pet"})


@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def pet_delete(request, pk):
    """Vendor deletes a pet."""
    pet = get_object_or_404(Pet, pk=pk)
    if pet.vendor != request.user:
        messages.error(request, "You are not allowed to delete this pet.")
        return redirect("pet_detail", pk=pk)

    if request.method == "POST":
        pet.delete()
        messages.success(request, "Pet deleted successfully!")
        return redirect("pet_list")

    return render(request, "core/pet_delete_confirm.html", {"pet": pet})


# PAYMENT
@login_required
@csrf_protect
@require_http_methods(["GET", "POST"]
)
def payment_page(request, pk):
    """Payment confirmation screen."""
    pet = get_object_or_404(Pet, pk=pk)
    if request.method == "POST":
        return redirect("confirm_order", pk=pet.pk)
    return render(request, "core/payment_page.html", {"pet": pet})


@login_required
@require_POST
def confirm_order(request, pk):
    """Create order, invoice, email recommendation."""
    pet = get_object_or_404(Pet, pk=pk)

    order = Order.objects.create(customer=request.user, pet=pet, total_price=pet.price)

    invoice_number = f"INV{random.randint(100000, 999999)}"
    Invoice.objects.create(
        customer=request.user, pet=pet, invoice_number=invoice_number, amount=pet.price
    )

    try:
        send_recommendation_email(request.user.email, pet.pet_type, pet.name)
    except Exception:  # pylint: disable=broad-except
        pass

    order.status = "completed"
    order.save()

    return redirect("invoice_detail", invoice_number=invoice_number)


# APPOINTMENT CANCEL / RESCHEDULE
@login_required
@require_POST
def cancel_appointment(request, pk):
    """Cancel appointment and notify the customer."""
    appointment = get_object_or_404(Appointment, pk=pk)

    appointment.status = "cancelled"
    appointment.is_rescheduled = False
    appointment.save()

    create_notification(
        user=appointment.customer,
        message=f"Your appointment with Dr. {appointment.doctor.username} was cancelled.",
        url="/app/profile/",
    )

    messages.success(request, "Appointment cancelled.")
    return redirect("profile")

@login_required
@csrf_protect
@require_GET
def reschedule_appointment(request, pk):
    """Render reschedule page."""
    appointment = get_object_or_404(Appointment, pk=pk)
    return render(request, "core/reschedule.html", {"appointment": appointment})

@login_required
@csrf_protect
@require_POST
def reschedule_appointment_submit(request, pk):
    """Handle reschedule submit."""
    appointment = get_object_or_404(Appointment, pk=pk)

    new_date = request.POST.get("date")
    appointment.appointment_date = new_date
    appointment.status = "rescheduled"
    appointment.is_rescheduled = True
    appointment.save()

    create_notification(
        user=appointment.customer,
        message=f"Your appointment for {appointment.pet.name} was rescheduled.",
        url="/app/profile/",
    )

    messages.success(request, "Appointment rescheduled successfully!")
    return redirect("profile")

# NOTIFICATIONS
@login_required
@require_GET
def notifications_page(request):
    """List notifications for user."""
    notes = Notification.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "core/notifications.html", {"notifications": notes})


@login_required
@require_POST
def mark_notifications_read(request):
    """Mark notifications as read."""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect("profile")


# FEEDBACK
@login_required
@require_POST
def give_feedback(request, pet_id):
    """Create feedback for a pet."""
    pet = get_object_or_404(Pet, pk=pet_id)
    if request.method == "POST":
        Feedback.objects.create(
            pet=pet,
            user=request.user,
            rating=request.POST.get("rating"),
            comment=request.POST.get("comment"),
        )
    return redirect("pet_detail", pk=pet_id)


@login_required
@require_POST
def delete_feedback(request, pk):
    """Delete user's feedback."""
    feedback = get_object_or_404(Feedback, pk=pk)
    if feedback.user != request.user:
        messages.error(request, "You cannot delete someone else's feedback.")
        return redirect("pet_detail", pk=feedback.pet.pk)

    pet_id = feedback.pet.pk
    feedback.delete()
    messages.success(request, "Your feedback has been deleted.")
    return redirect("pet_detail", pk=pet_id)


# LOGIN WITH OTP
@csrf_protect
@require_GET
def login_view(request):
    """Render login page."""
    return render(request, "core/login.html")

@csrf_protect
@require_POST
def login_submit(request):
    """Handle login submit."""
    username = request.POST.get("username")
    password = request.POST.get("password")
    user = authenticate(username=username, password=password)

    if not user:
        messages.error(request, "Invalid username or password")
        return render(request, "core/login.html")

    # SUPERUSER bypass OTP
    if user.is_superuser:
        Profile.objects.get_or_create(user=user)
        login(request, user)
        return redirect("home")

    Profile.objects.get_or_create(user=user)

    # if not verified, send OTP
    if not user.profile.is_verified:
        otp_code = str(secrets.randbelow(900000) + 100000)
        OTP.objects.update_or_create(
            user=user, defaults={"code": otp_code, "created_at": timezone.now()}
        )
        send_mail(
            "Verify Your PetHub Account",
            f"Your OTP is {otp_code}",
            settings.EMAIL_HOST_USER,
            [user.email],
        )
        request.session["otp_user_id"] = user.id
        request.session["otp_purpose"] = "registration"
        return redirect("verify_otp")

    login(request, user)
    return redirect("home")


@csrf_protect
@require_GET
def verify_otp_page(request):
    """Handle otp page."""
    if "otp_user_id" not in request.session:
        return redirect("register")

    user = get_object_or_404(User, id=request.session["otp_user_id"])
    return render(request, "core/verify_otp.html", {"user": user})

@csrf_protect
@require_POST
def verify_otp(request):
    """To verify OTP."""
    if "otp_user_id" not in request.session:
        return redirect("register")

    user = get_object_or_404(User, id=request.session["otp_user_id"])
    otp_obj = OTP.objects.filter(user=user).first()
    if not otp_obj:
        messages.error(request, "OTP not found.")
        return redirect("register")

    purpose = request.session.get("otp_purpose")
    entered = request.POST.get("otp")

    if otp_obj.is_expired():
        messages.error(request, "OTP expired! Try again.")
        return redirect("register" if purpose == "registration" else "login")

    if entered != otp_obj.code:
        messages.error(request, "Invalid OTP")
        return redirect("verify_otp_page")

    if purpose == "registration" and not user.profile.is_verified:
        user.profile.is_verified = True
        user.profile.save()

    otp_obj.delete()
    del request.session["otp_user_id"]
    del request.session["otp_purpose"]

    login(request, user)
    return redirect("home")



# INVOICE
@login_required()
@require_GET
def invoice_detail(request, invoice_number):
    """Show invoice detail."""
    invoice = get_object_or_404(Invoice, invoice_number=invoice_number)
    return render(request, "core/invoice_detail.html", {"invoice": invoice})

@login_required()
@require_GET
def invoice_pdf(_request, invoice_number):
    """Generate invoice PDF."""
    invoice = get_object_or_404(Invoice, invoice_number=invoice_number)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="Invoice_{invoice_number}.pdf"'
    )

    p = canvas.Canvas(response, pagesize=A4)
    _, height = A4

    p.setFont("Helvetica-Bold", 18)
    p.drawString(30, height - 50, "PETHUB PET STORE")

    p.setFont("Helvetica", 10)
    p.drawString(30, height - 70, "123 PetHub Street")
    p.drawString(30, height - 85, "Chennai, India")
    p.drawString(30, height - 100, "Email: support@pethub.com")

    p.setFont("Helvetica-Bold", 16)
    p.drawString(400, height - 50, "INVOICE")

    y = height - 150
    p.setFont("Helvetica-Bold", 12)
    p.drawString(30, y, f"Invoice Number: {invoice.invoice_number}")

    p.setFont("Helvetica", 12)
    p.drawString(30, y - 20, f"Invoice Date: {invoice.date_created.strftime('%Y-%m-%d')}")
    p.drawString(30, y - 40, f"Customer Name: {invoice.customer.username}")
    p.drawString(30, y - 60, f"Pet Purchased: {invoice.pet.name}")
    p.drawString(30, y - 80, f"Price Paid: ₹{invoice.amount}")

    p.rect(20, y - 100, 560, 140)

    p.setFont("Helvetica-Oblique", 12)
    p.drawString(30, 50, "Thank you for shopping with PetHub!")

    p.showPage()
    p.save()
    return response


# LOGOUT
@login_required
@require_GET
def user_logout(request):
    """Log out user and clear OTP session keys."""
    logout(request)
    request.session.pop("otp_verified", None)
    return render(request, "core/logout_success.html")


# EMAIL RECOMMENDATION
def send_recommendation_email(user_email, pet_type, pet_name):
    """Send recommended food email for purchased pet."""
    foods = FOOD_RECOMMENDATIONS.get(pet_type.lower(), ["General Pet Food"])

    subject = f"Recommended Food for Your {pet_type.title()} ({pet_name})"
    message = (
        f"Hi there,\n\n"
        f"Congratulations on your new {pet_type} named {pet_name}!"
        f" Based on your recent purchase, here are some recommended foods:\n\n"
        + "\n".join(f"- {food}" for food in foods)
        + "\n\nHappy Pet Parenting!\nPetHub Team"
    )

    send_mail(subject, message, settings.EMAIL_HOST_USER, [user_email], fail_silently=False)


# ADOPTION CERTIFICATE
@login_required
@require_GET
def adoption_certificate(request, order_id):
    """Generate adoption certificate PDF."""
    order = get_object_or_404(Order, id=order_id, customer=request.user)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="certificate_{order.id}.pdf"'
    )

    p = canvas.Canvas(response)
    p.setFont("Helvetica-Bold", 24)
    p.drawString(100, 750, "Pet Adoption Certificate")

    p.setFont("Helvetica", 14)
    p.drawString(100, 700, f"Owner: {order.customer.username}")
    p.drawString(100, 670, f"Pet: {order.pet.name}")
    p.drawString(100, 640, f"Breed: {order.pet.breed}")
    p.drawString(100, 610, f"Date: {order.created_at.strftime('%B %d, %Y')}")

    p.showPage()
    p.save()
    return response


# CHAT ROOM
@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def chat_room(request, appointment_id):
    """Chat between doctor and customer for an appointment."""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.user not in (appointment.customer, appointment.doctor):
        messages.error(request, "You are not allowed to access this chat.")
        return redirect("profile")

    if request.method == "POST":
        text = request.POST.get("message", "").strip()
        if text:
            ChatMessage.objects.create(appointment=appointment, sender=request.user, message=text)

    messages_qs = ChatMessage.objects.filter(appointment=appointment).order_by("timestamp")
    return render(
        request,
        "core/chat_room.html",
        {"appointment": appointment, "messages_qs": messages_qs},
    )


# ADMIN DASHBOARD & CRUD
@login_required
@require_GET
def admin_dashboard(request):
    """Render the admin dashboard."""
    return render(request, "core/admin_dashboard.html")


@login_required
@require_GET
def admin_users(request):
    """Show all users for admin."""
    if not request.user.is_superuser:
        return redirect("home")

    users = User.objects.all()
    return render(request, "core/admin_users.html", {"users": users})


@login_required
@require_POST
def admin_user_delete(request, user_id):
    """Delete user from admin table."""
    if not request.user.is_superuser:
        return redirect("home")

    user_obj = get_object_or_404(User, id=user_id)
    user_obj.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("admin_users")


@login_required
@require_POST
def admin_user_edit(request, user_id):
    """Edit user and profile role inline."""
    if not request.user.is_superuser:
        return redirect("home")

    user_obj = get_object_or_404(User, id=user_id)
    user_obj.username = request.POST.get("username")
    user_obj.email = request.POST.get("email")
    user_obj.profile.role = request.POST.get("role")
    user_obj.save()
    user_obj.profile.save()

    messages.success(request, "User updated successfully.")
    return redirect("admin_users")


@login_required
@require_GET
def admin_pets(request):
    """Show all pets to admin."""
    if not request.user.is_superuser:
        return redirect("home")

    pets = Pet.objects.all()
    return render(request, "core/admin_pets.html", {"pets": pets})


@login_required
@require_POST
def admin_pet_delete(request, pet_id):
    """Delete pet from admin dashboard."""
    if not request.user.is_superuser:
        return redirect("home")

    pet = get_object_or_404(Pet, id=pet_id)
    pet.delete()
    messages.success(request, "Pet deleted successfully.")
    return redirect("admin_pets")


@login_required
@require_POST
def admin_pet_edit(request, pet_id):
    """Edit pet details from popup form."""
    if not request.user.is_superuser:
        return redirect("home")

    pet = get_object_or_404(Pet, id=pet_id)
    pet.name = request.POST.get("name")
    pet.pet_type = request.POST.get("pet_type")
    pet.breed = request.POST.get("breed")
    pet.age = request.POST.get("age")
    pet.price = request.POST.get("price")
    pet.available = request.POST.get("available") == "True"
    pet.save()

    messages.success(request, "Pet details updated.")
    return redirect("admin_pets")


@login_required
@require_GET
def admin_orders(request):
    """Show all orders to admin."""
    if not request.user.is_superuser:
        return redirect("home")

    orders = Order.objects.all()
    return render(request, "core/admin_orders.html", {"orders": orders})


@login_required
@require_POST
def admin_order_delete(request, order_id):
    """Delete an order from admin dashboard."""
    if not request.user.is_superuser:
        return redirect("home")

    order = get_object_or_404(Order, id=order_id)
    order.delete()
    messages.success(request, "Order deleted successfully.")
    return redirect("admin_orders")


@login_required
@require_POST
def admin_order_edit(request, order_id):
    """Edit order details (quantity, price, status)."""
    if not request.user.is_superuser:
        return redirect("home")

    order = get_object_or_404(Order, id=order_id)
    order.quantity = request.POST.get("quantity")
    order.total_price = request.POST.get("total_price")
    order.status = request.POST.get("status")
    order.save()

    messages.success(request, "Order updated successfully.")
    return redirect("admin_orders")


@login_required
@require_GET
def admin_appointments(request):
    """Show all appointments to admin."""
    if not request.user.is_superuser:
        return redirect("home")

    appointments = Appointment.objects.all()
    return render(request, "core/admin_appointments.html", {"appointments": appointments})


@login_required
@require_POST
def admin_appointment_delete(request, appointment_id):
    """Delete an appointment from admin dashboard."""
    if not request.user.is_superuser:
        return redirect("home")

    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.delete()
    messages.success(request, "Appointment deleted successfully.")
    return redirect("admin_appointments")


@login_required
@require_POST
def admin_appointment_edit(request, appointment_id):
    """Edit appointment date, status, and description via popup."""
    if not request.user.is_superuser:
        return redirect("home")

    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.appointment_date = request.POST.get("appointment_date")
    appointment.status = request.POST.get("status")
    appointment.description = request.POST.get("description")
    appointment.save()

    messages.success(request, "Appointment updated successfully.")
    return redirect("admin_appointments")

@require_GET
def vendor_public_profile(request, vendor_id):
    """
    Display a public vendor profile along with the pets listed by this vendor.

    Args:
        request: HttpRequest object.
        vendor_id (int): ID of the vendor whose profile should be displayed.

    Returns:
        HttpResponse: Rendered vendor profile page.
    """
    vendor = get_object_or_404(User, id=vendor_id)
    vendor_profile = Profile.objects.filter(user=vendor).first()
    pets = Pet.objects.filter(vendor=vendor, available=True)
    return render(
        request,
        "core/vendor_public_profile.html",
        {
            "vendor": vendor,
            "vendor_profile": vendor_profile,
            "pets": pets,
        },
    )
