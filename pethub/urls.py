"""
Main URL configuration for the PetHub project.

"""

from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static


def redirect_to_login(_request):
    """Redirects users to the login page."""
    return redirect('login')


urlpatterns = [
    path('admin/', admin.site.urls),

    # Login & Logout
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),

    # Root opens login page
    path('', redirect_to_login),

    # Core URLs now cleanly separated
    path('app/', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
