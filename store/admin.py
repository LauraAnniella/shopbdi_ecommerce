from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Categorie, Produit, ImageProduit, Avis,
    Panier, ArticlePanier, Commande, ArticleCommande,
    Profil, ListeSouhaits
)


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'slug', 'nombre_produits', 'created_at')
    prepopulated_fields = {'slug': ('nom',)}
    search_fields = ('nom',)

    def nombre_produits(self, obj):
        return obj.produits.count()
    nombre_produits.short_description = "Nb Produits"


class ImageProduitInline(admin.TabularInline):
    model = ImageProduit
    extra = 2


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('apercu_image', 'nom', 'categorie', 'prix', 'prix_promo', 'stock', 'disponible', 'vedette')
    list_editable = ('prix', 'stock', 'disponible', 'vedette')
    list_filter = ('categorie', 'disponible', 'vedette')
    search_fields = ('nom', 'description')
    prepopulated_fields = {'slug': ('nom',)}
    inlines = [ImageProduitInline]
    list_per_page = 20

    def apercu_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:5px;" />', obj.image.url)
        return "—"
    apercu_image.short_description = "Image"


class ArticleCommandeInline(admin.TabularInline):
    model = ArticleCommande
    readonly_fields = ('produit', 'nom_produit', 'prix_unitaire', 'quantite', 'sous_total')
    extra = 0

    def sous_total(self, obj):
        return f"{obj.sous_total} BIF"


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ('numero', 'utilisateur', 'statut_badge', 'total', 'methode_paiement', 'paiement_effectue', 'created_at')
    list_editable = ('paiement_effectue',)
    list_filter = ('statut', 'methode_paiement', 'paiement_effectue', 'created_at')
    search_fields = ('numero', 'utilisateur__username', 'nom_livraison')
    readonly_fields = ('numero', 'created_at', 'updated_at')
    inlines = [ArticleCommandeInline]
    list_per_page = 20

    def statut_badge(self, obj):
        colors = {
            'en_attente': '#ffc107',
            'confirmee': '#17a2b8',
            'en_preparation': '#6610f2',
            'expediee': '#fd7e14',
            'livree': '#28a745',
            'annulee': '#dc3545',
        }
        color = colors.get(obj.statut, '#6c757d')
        return format_html(
            '<span style="background:{};color:white;padding:3px 8px;border-radius:10px;font-size:11px;">{}</span>',
            color, obj.get_statut_display()
        )
    statut_badge.short_description = "Statut"


@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ('produit', 'utilisateur', 'note', 'approuve', 'created_at')
    list_editable = ('approuve',)
    list_filter = ('note', 'approuve')


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'telephone', 'ville', 'pays')
    search_fields = ('utilisateur__username', 'telephone')


admin.site.register(ListeSouhaits)
