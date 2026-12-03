from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse


class Categorie(models.Model):
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
    ]
    nom = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='active', 
        verbose_name="Statut"
    )
    color = models.CharField(
        max_length=7, 
        default='#667eea', 
        verbose_name="Couleur"
    )
    icon = models.CharField(
        max_length=50, 
        default='fa-tag', 
        verbose_name="Icône"
    )

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse('categorie_detail', kwargs={'slug': self.slug})
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['-created_at']
    
    def get_product_count(self):
        """
        Retourne le nombre de produits dans cette catégorie
        """
        # Si vous avez une relation avec Produit via ForeignKey
        if hasattr(self, 'produits'):
            return self.produits.count()
        # Si vous avez une relation via ManyToMany
        elif hasattr(self, 'produit_set'):
            return self.produit_set.count()
        # Sinon retourner 0
        return 0
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['slug']),
            models.Index(fields=['nom']),
        ]
    
    def __str__(self):
        return self.nom
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
            # Rendre le slug unique
            original_slug = self.slug
            counter = 1
            while Categorie.objects.filter(slug=self.slug).exclude(id=self.id).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)
    
    def get_product_count(self):
        """Compter les produits associés à cette catégorie"""
        try:
            # Si la relation existe (ForeignKey vers Categorie)
            from .models import Produit
            return Produit.objects.filter(categorie=self).count()
        except (ImportError, AttributeError):
            return 0
    
    def can_delete(self):
        """Vérifier si la catégorie peut être supprimée"""
        return self.get_product_count() == 0
    
    def get_status_display(self):
        """Retourner le statut en français"""
        return dict(self.STATUS_CHOICES).get(self.status, self.status)
    
    def get_status_badge(self):
        """Retourner le badge HTML pour le statut"""
        if self.status == 'active':
            return '<span class="badge bg-success"><i class="fas fa-check-circle"></i> Actif</span>'
        return '<span class="badge bg-danger"><i class="fas fa-times-circle"></i> Inactif</span>'


class Produit(models.Model):
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name='produits')
    nom = models.CharField(max_length=300)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    prix_promo = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    image = models.ImageField(upload_to='produits/', blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    disponible = models.BooleanField(default=True)
    vedette = models.BooleanField(default=False, verbose_name="Produit vedette")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse('produit_detail', kwargs={'slug': self.slug})

    @property
    def prix_actuel(self):
        return self.prix_promo if self.prix_promo else self.prix

    @property
    def en_promotion(self):
        return self.prix_promo is not None and self.prix_promo < self.prix

    @property
    def reduction_pourcent(self):
        if self.en_promotion:
            return int((1 - self.prix_promo / self.prix) * 100)
        return 0

    @property
    def en_stock(self):
        return self.stock > 0


class ImageProduit(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='produits/galerie/')
    alt = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Image Produit"

    def __str__(self):
        return f"Image de {self.produit.nom}"


class Avis(models.Model):
    NOTE_CHOICES = [(i, f"{i} étoile{'s' if i > 1 else ''}") for i in range(1, 6)]

    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='avis')
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.IntegerField(choices=NOTE_CHOICES)
    commentaire = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    approuve = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Avis"
        verbose_name_plural = "Avis"
        ordering = ['-created_at']
        unique_together = ('produit', 'utilisateur')

    def __str__(self):
        return f"Avis de {self.utilisateur.username} sur {self.produit.nom}"


class Panier(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='panier')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Panier"

    def __str__(self):
        return f"Panier de {self.utilisateur.username}"

    @property
    def total(self):
        return sum(item.sous_total for item in self.articles.all())

    @property
    def nombre_articles(self):
        return sum(item.quantite for item in self.articles.all())


class ArticlePanier(models.Model):
    panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='articles')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Article du Panier"
        unique_together = ('panier', 'produit')

    def __str__(self):
        return f"{self.quantite}x {self.produit.nom}"

    @property
    def sous_total(self):
        return self.produit.prix_actuel * self.quantite


class Commande(models.Model):
    STATUT_CHOICES = [
        ('en_attente', '⏳ En attente'),
        ('confirmee', '✅ Confirmée'),
        ('en_preparation', '📦 En préparation'),
        ('expediee', '🚚 Expédiée'),
        ('livree', '🎉 Livrée'),
        ('annulee', '❌ Annulée'),
    ]

    PAIEMENT_CHOICES = [
        ('carte', '💳 Carte bancaire'),
        ('virement', '🏦 Virement'),
        ('mobile', '📱 Mobile Money'),
        ('livraison', '💵 Paiement à la livraison'),
    ]

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commandes')
    numero = models.CharField(max_length=20, unique=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    methode_paiement = models.CharField(max_length=20, choices=PAIEMENT_CHOICES, default='livraison')
    paiement_effectue = models.BooleanField(default=False)

    # Adresse de livraison
    nom_livraison = models.CharField(max_length=200)
    adresse = models.CharField(max_length=300)
    ville = models.CharField(max_length=100)
    code_postal = models.CharField(max_length=20, blank=True)
    pays = models.CharField(max_length=100, default='Burundi')
    telephone = models.CharField(max_length=20)

    # Totaux
    sous_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    frais_livraison = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.numero:
            import random
            self.numero = f"CMD-{random.randint(100000, 999999)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Commande {self.numero} - {self.utilisateur.username}"

    def get_absolute_url(self):
        return reverse('commande_detail', kwargs={'numero': self.numero})


class ArticleCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='articles')
    produit = models.ForeignKey(Produit, on_delete=models.SET_NULL, null=True)
    nom_produit = models.CharField(max_length=300)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    quantite = models.PositiveIntegerField()

    class Meta:
        verbose_name = "Article de Commande"

    def __str__(self):
        return f"{self.quantite}x {self.nom_produit}"

    @property
    def sous_total(self):
        return self.prix_unitaire * self.quantite


class Profil(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.CharField(max_length=300, blank=True)
    ville = models.CharField(max_length=100, blank=True)
    pays = models.CharField(max_length=100, default='Burundi')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Profil"

    def __str__(self):
        return f"Profil de {self.utilisateur.username}"


class ListeSouhaits(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='liste_souhaits')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Liste de Souhaits"
        unique_together = ('utilisateur', 'produit')

    def __str__(self):
        return f"{self.utilisateur.username} → {self.produit.nom}"
