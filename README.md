# 🛒 ShopBDI - Projet E-Commerce Django

Application e-commerce complète développée avec Django 4.2, Bootstrap 5 et SQLite.

## ✨ Fonctionnalités

### 🛍️ Boutique
- **Catalogue produits** avec filtres (catégorie, prix, promotions) et pagination
- **Recherche** plein texte sur les produits
- **Page produit détaillée** avec galerie d'images, avis clients, produits similaires
- **Promotions** avec calcul automatique du pourcentage de réduction
- **Produits vedettes** et nouveautés sur la page d'accueil

### 🛒 Panier & Commandes
- Panier persistant par utilisateur
- Modification des quantités en temps réel
- **Checkout** avec formulaire de livraison
- Suivi des commandes avec statuts
- Plusieurs modes de paiement (carte, Mobile Money, virement, livraison)

### 👤 Compte Utilisateur
- Inscription / Connexion / Déconnexion
- Profil utilisateur (photo, adresse, téléphone)
- Historique des commandes avec détails
- **Liste de souhaits**
- Système d'**avis** notés (1-5 étoiles)

### ⚙️ Administration
- Interface admin Django personnalisée
- Gestion complète des produits, catégories, commandes
- Aperçu des images dans les listes
- Badge coloré par statut de commande
- Statistiques de ventes

## 📁 Structure du Projet

```
ecommerce_project/
├── ecommerce/                  # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   └── templates/
│       ├── base.html           # Template de base (navbar, footer)
│       └── registration/       # Login, inscription
├── store/                      # Application principale
│   ├── models.py               # Modèles (Produit, Commande, Panier...)
│   ├── views.py                # Vues
│   ├── urls.py                 # Routes
│   ├── forms.py                # Formulaires
│   ├── admin.py                # Configuration admin
│   ├── context_processors.py   # Compteur panier global
│   ├── signals.py              # Auto-création profil/panier
│   ├── fixtures/
│   │   └── donnees_demo.json   # Données de démonstration
│   └── templates/store/
│       ├── accueil.html
│       ├── catalogue.html
│       ├── produit_detail.html
│       ├── panier.html
│       ├── checkout.html
│       ├── mes_commandes.html
│       ├── commande_detail.html
│       ├── mon_profil.html
│       ├── liste_souhaits.html
│       └── partials/
│           └── carte_produit.html
├── media/                      # Fichiers uploadés
├── requirements.txt
└── setup.py                    # Script d'installation
```

## 🚀 Installation

### 1. Prérequis
```bash
Python 3.10+ et pip
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Configurer et initialiser
```bash
python setup.py
```
Ce script effectue automatiquement :
- Les migrations de base de données
- Le chargement des données de démonstration
- La création du compte administrateur (`admin` / `admin123`)

### 4. Lancer le serveur
```bash
python manage.py runserver
```

## 🔗 URLs

| Page | URL |
|------|-----|
| Accueil | http://localhost:8000/ |
| Catalogue | http://localhost:8000/catalogue/ |
| Panier | http://localhost:8000/panier/ |
| Mes commandes | http://localhost:8000/commandes/ |
| Administration | http://localhost:8000/admin/ |
| Connexion | http://localhost:8000/compte/connexion/ |
| Inscription | http://localhost:8000/compte/inscription/ |

## 🗃️ Modèles de données

| Modèle | Description |
|--------|-------------|
| `Categorie` | Catégories de produits |
| `Produit` | Produits avec prix, stock, images |
| `ImageProduit` | Galerie d'images par produit |
| `Avis` | Avis et notes des clients |
| `Panier` | Panier d'achat par utilisateur |
| `ArticlePanier` | Articles dans le panier |
| `Commande` | Commandes avec statut et livraison |
| `ArticleCommande` | Détails des articles commandés |
| `Profil` | Profil étendu des utilisateurs |
| `ListeSouhaits` | Favoris des utilisateurs |

## 🔧 Personnalisation

### Changer la devise
Dans `store/templates/` remplacez `BIF` par votre devise.

### Modifier les frais de livraison
Dans `store/views.py`, fonction `checkout()` :
```python
commande.frais_livraison = 2000  # Changer cette valeur
```

### Intégrer Stripe
Remplacez les clés dans `settings.py` :
```python
STRIPE_PUBLIC_KEY = 'pk_live_...'
STRIPE_SECRET_KEY = 'sk_live_...'
```

### Production
1. Changez `SECRET_KEY` et `DEBUG = False`
2. Configurez PostgreSQL à la place de SQLite
3. Utilisez Whitenoise pour les fichiers statiques
4. Configurez un vrai serveur email

## 🛠️ Technologies utilisées

- **Django 4.2** - Framework backend
- **SQLite** - Base de données (dev)
- **Bootstrap 5.3** - Interface utilisateur
- **Bootstrap Icons** - Icônes
- **django-crispy-forms** - Formulaires stylisés
- **Pillow** - Gestion des images

---
*Développé pour le marché burundais 🇧🇮*
