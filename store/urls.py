from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('catalogue/', views.catalogue, name='catalogue'),
    path('produit/<slug:slug>/', views.produit_detail, name='produit_detail'),
    path('categorie/<slug:slug>/', views.categorie_detail, name='categorie_detail'),

    # Panier
    path('panier/', views.panier, name='panier'),
    path('panier/ajouter/<int:produit_id>/', views.ajouter_panier, name='ajouter_panier'),
    path('panier/supprimer/<int:article_id>/', views.supprimer_panier, name='supprimer_panier'),
    path('panier/modifier/<int:article_id>/', views.modifier_quantite, name='modifier_quantite'),

    # Commandes
    path('checkout/', views.checkout, name='checkout'),
    path('commandes/', views.mes_commandes, name='mes_commandes'),
    path('commandes/<str:numero>/', views.commande_detail, name='commande_detail'),

    # Compte
    path('compte/inscription/', views.inscription, name='inscription'),
    path('compte/profil/', views.mon_profil, name='mon_profil'),

    # Souhaits
    path('souhaits/', views.liste_souhaits, name='liste_souhaits'),
    path('souhaits/toggle/<int:produit_id>/', views.toggle_souhait, name='toggle_souhait'),
    
    
    # login pour l'admin
    path('admin_login/', views.loginAdmin, name='loginAdmin'),
    
    # dashboard Admin
    
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # avis admin
    
    path('avis/', views.avis, name='avis'),
    path('avis/ajouter/', views.ajouter_avis, name='ajouter_avis'),
    path('avis/modifier/<int:avis_id>/', views.modifier_avis, name='modifier_avis'),
    path('avis/supprimer/<int:avis_id>/', views.supprimer_avis, name='supprimer_avis'),
    
    
    # categorie Admin
    
    path('categorie/', views.category_list, name='categorie'),
    # path('categories/<int:category_id>/', views.category_detail, name='category_detail'),
    path('categorie/', views.category_list, name='category_list'),
    path('categorie/', views.category_list, name='categorie_list'), 
    path('create-category/', views.create_category, name='create_category'),
    
    
    
    # APIs pour les catégories
    path('api/categories/', views.get_categories_api, name='api_categories'),
    path('api/categories/create/', views.create_category_api, name='api_create_category'),
    path('api/categories/<int:category_id>/update/', views.update_category_api, name='api_update_category'),
    
    
    
    
    path('categorie/', views.category_list, name='categorie'),
    path('categorie/creer/', views.category_create, name='category_create'),
    path('categorie/<int:pk>/modifier/', views.category_edit, name='category_edit'),
    path('categorie/<int:pk>/supprimer/', views.category_delete, name='category_delete'),
    path('categorie/<int:category_id>/detail/', views.category_detail, name='category_detail'),
    
    # API
    path('api/categories/', views.get_categories_api, name='api_categories'),
    path('api/categories/creer/', views.create_category_api, name='api_create_category'),
    path('api/categories/<int:category_id>/modifier/', views.update_category_api, name='api_update_category'),
    path('api/categories/<int:category_id>/supprimer/', views.delete_category_api, name='api_delete_category'),
    
    # Commande 
    
   path('commande/', views.liste_commandes, name='commande'),
    
]
