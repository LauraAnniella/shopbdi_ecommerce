# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.forms import AuthenticationForm

@csrf_protect
def admin_login_view(request):
    """
    Vue de connexion pour l'administration
    URL: /loginAdmin/
    """
    # Si l'utilisateur est déjà connecté, rediriger vers le dashboard
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('/admin/')
    elif request.user.is_authenticated:
        return redirect('/')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember = request.POST.get('remember')
        
        # Authentification
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            # Connexion réussie pour un admin
            login(request, user)
            
            # Gestion de la session "Se souvenir de moi"
            if not remember:
                request.session.set_expiry(0)  # Expire à la fermeture du navigateur
            else:
                request.session.set_expiry(1209600)  # 2 semaines
            
            messages.success(request, f'Bienvenue {user.username} !')
            
            # Redirection vers l'admin
            next_url = request.GET.get('next', '/admin/')
            return redirect(next_url)
        elif user is not None and not user.is_staff:
            messages.error(request, 'Accès réservé aux administrateurs.')
        else:
            messages.error(request, 'Identifiants incorrects. Veuillez réessayer.')
        
        return render(request, 'accounts/admin_login.html', {'username': username})
    
    return render(request, 'accounts/admin_login.html')

def admin_logout_view(request):
    """Vue de déconnexion pour l'administration"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('admin_login')