from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profil, Panier


@receiver(post_save, sender=User)
def creer_profil_et_panier(sender, instance, created, **kwargs):
    if created:
        Profil.objects.get_or_create(utilisateur=instance)
        Panier.objects.get_or_create(utilisateur=instance)
