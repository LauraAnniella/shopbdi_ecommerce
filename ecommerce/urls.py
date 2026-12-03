from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),  # Cela donne /loginAdmin/ et /logoutAdmin/
    path('admin_login/', auth_views.LoginView.as_view(
        template_name='registration/admin_login.html'  # <-- Utiliser registration/login.html
    ), name='admin_login'),
    
    path('admin_logout/', auth_views.LogoutView.as_view(
        next_page='/'
    ), name='admin_logout'),
    path('', include('store.urls')),
    path('compte/', include('django.contrib.auth.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "🛒 Administration E-Commerce"
admin.site.site_title = "E-Commerce"
admin.site.index_title = "Tableau de Bord"
