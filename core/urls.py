"""
URL configuration for the PetHub core application.

"""

from django.urls import path
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/users/", views.admin_users, name="admin_users"),
    path("admin-dashboard/pets/", views.admin_pets, name="admin_pets"),
    path("admin-dashboard/orders/", views.admin_orders, name="admin_orders"),
    path("admin-dashboard/appointments/", views.admin_appointments, name="admin_appointments"),
    path(
        "admin-dashboard/users/edit/<int:user_id>/",
        views.admin_user_edit,
        name="admin_user_edit"
        ),
    path(
        "admin-dashboard/users/delete/<int:user_id>/", 
        views.admin_user_delete,
        name="admin_user_delete"
        ),
    path(
        "admin-dashboard/pets/edit/<int:pet_id>/",
         views.admin_pet_edit,
         name="admin_pet_edit"
         ),
    path(
        "admin-dashboard/pets/delete/<int:pet_id>/",
         views.admin_pet_delete,
         name="admin_pet_delete"
         ),
    path(
        "admin-dashboard/orders/edit/<int:order_id>/",
        views.admin_order_edit,
        name="admin_order_edit"
        ),
    path(
        "admin-dashboard/orders/delete/<int:order_id>/",
        views.admin_order_delete,
        name="admin_order_delete"
        ),
    path(
        "admin-dashboard/appointments/edit/<int:appointment_id>/",
         views.admin_appointment_edit,
         name="admin_appointment_edit"),
    path(
        "admin-dashboard/appointments/delete/<int:appointment_id>/",
         views.admin_appointment_delete,
         name="admin_appointment_delete"),
    # Homepage
    path('home/', login_required(views.home), name='home'),
    path(
        "notifications/read/", 
         views.mark_notifications_read,
         name="mark_notifications_read"
         ),

    # Pets pages
    path('pets/', views.pet_list, name='pet_list'),
    path('pets/<int:pk>/', views.pet_detail, name='pet_detail'),
    path("pet/create/", views.pet_create, name="pet_create"),
    path("pet/create/submit/", views.pet_create_submit, name="pet_create_submit"),
    path("pet/<int:pk>/edit/", views.pet_update, name="pet_update"),
    path("pet/<int:pk>/edit/submit/", views.pet_update_submit, name="pet_update_submit"),
    path('pets/<int:pk>/delete/', views.pet_delete, name='pet_delete'),

    # Search & Profile
    path('search/', views.pet_search, name='pet_search'),
    path('profile/', views.profile, name='profile'),

    # Register / Login / Logout
    path('register/', views.register, name='register'),
    path("login/", views.login_view, name="login"),
    path("login/submit/", views.login_submit, name="login_submit"),
    path('logout/', views.user_logout, name='logout'),

    # Appointments
    path(
        'appointment/create/', 
         views.appointment_create,
         name='appointment_create'
         ),
    path(
        'appointment/create/submit/',
        views.appointment_create_submit,
        name='appointment_create_submit'
        ),

    path('appointment/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path(
        "appointment/<int:pk>/reschedule/",
         views.reschedule_appointment,
         name="reschedule_appointment"
         ),
    path(
        "appointment/<int:pk>/reschedule/submit/",
         views.reschedule_appointment_submit,
         name="reschedule_appointment_submit"
         ),

    # Notifications
    path("notifications/", views.notifications_page, name="notifications"),

    # Password Change
    path("change_password/", views.change_password, name="change_password"),
    path("change_password/submit/", views.change_password_submit, name="change_password_submit"),

    # Password Reset
    path(
        'password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='core/password_reset.html',
            email_template_name='core/password_reset_email.html',
            subject_template_name='core/password_reset_subject.txt',
            success_url='/app/password_reset_done/'
        ),
        name='password_reset'
    ),
    path(
        'password_reset_done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='core/password_reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='core/password_reset_confirm.html',
            success_url='/app/password_reset_complete/'
        ),
        name='password_reset_confirm'
    ),
    path(
        'password_reset_complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='core/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # Payment
    path("pets/<int:pk>/buy/", views.payment_page, name="payment_page"),
    path("pets/<int:pk>/confirm/", views.confirm_order, name="confirm_order"),

    # Feedback
    path('pets/<int:pet_id>/feedback/', views.give_feedback, name='give_feedback'),
    path('feedback/<int:pk>/delete/', views.delete_feedback, name='delete_feedback'),

    #Verify_otp
    path("verify_otp/", views.verify_otp_page, name="verify_otp"),
    path("verify_otp/submit", views.verify_otp, name="verify_otp_submit"),

    # Invoice
    path("invoice/<str:invoice_number>/", views.invoice_detail, name="invoice_detail"),
    path("invoice/<str:invoice_number>/download/", views.invoice_pdf, name="download_invoice_pdf"),

    # Adoption Certificate
    path("certificate/<int:order_id>/", views.adoption_certificate, name="adoption_certificate"),

    # Chat
    path("chat/<int:appointment_id>/", views.chat_room, name="chat_room"),
    path("vendor/<int:vendor_id>/", views.vendor_public_profile, name="vendor_public_profile"),

]
