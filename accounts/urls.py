# accounts/urls.py
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Admin login/logout
    path('loginAdmin/', views.admin_login_view, name='admin_login'),
    path('logoutAdmin/', views.admin_logout_view, name='admin_logout'),
]