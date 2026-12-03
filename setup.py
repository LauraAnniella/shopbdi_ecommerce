#!/usr/bin/env python3
"""
Script de configuration initiale du projet e-commerce ShopBDI.
Lance ce script une fois après avoir installé les dépendances.
"""
import os
import sys
import subprocess

def run(cmd, **kwargs):
    print(f"\n▶ {cmd}")
    result = subprocess.run(cmd, shell=True, **kwargs)
    if result.returncode != 0:
        print(f"❌ Erreur: {cmd}")
        sys.exit(1)
    return result

print("🚀 Configuration de ShopBDI E-Commerce")
print("=" * 50)

# Migrations
run("python manage.py makemigrations store")
run("python manage.py migrate")

# Données de démonstration
run("python manage.py loaddata store/fixtures/donnees_demo.json")

# Superuser (admin / admin123)
print("\n▶ Création du compte administrateur...")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
import django
django.setup()

from django.contrib.auth.models import User
from store.models import Profil, Panier

if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@shopbdi.bi', 'admin123')
    Profil.objects.get_or_create(utilisateur=admin)
    Panier.objects.get_or_create(utilisateur=admin)
    print("✅ Admin créé : admin / admin123")
else:
    print("ℹ️  Admin existe déjà")

print("\n" + "=" * 50)
print("✅ Configuration terminée !")
print("\n📌 Pour démarrer le serveur :")
print("   python manage.py runserver")
print("\n🔗 URLs :")
print("   Boutique   : http://127.0.0.1:8000/")
print("   Admin      : http://127.0.0.1:8000/admin/")
print("   Login      : admin / admin123")
print("=" * 50)
