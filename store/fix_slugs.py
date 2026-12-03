from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from store.models import Produit

class Command(BaseCommand):
    help = 'Corrige les slugs en double pour les produits'

    def handle(self, *args, **options):
        self.stdout.write('Correction des slugs en double...')
        
        # Récupérer tous les produits
        produits = Produit.objects.all()
        
        # Compter les modifications
        modified_count = 0
        
        for produit in produits:
            # Si le slug est vide, le générer
            if not produit.slug:
                produit.slug = slugify(produit.nom)
            
            # Vérifier si le slug existe déjà (sauf pour le produit lui-même)
            original_slug = produit.slug
            counter = 1
            
            while Produit.objects.filter(slug=produit.slug).exclude(id=produit.id).exists():
                produit.slug = f"{original_slug}-{counter}"
                counter += 1
            
            # Si le slug a changé, sauvegarder
            if produit.slug != original_slug or not produit.slug:
                produit.save()
                modified_count += 1
                self.stdout.write(f'✓ Produit "{produit.nom}" : {original_slug} → {produit.slug}')
        
        self.stdout.write(self.style.SUCCESS(f'✅ {modified_count} slugs corrigés avec succès !'))