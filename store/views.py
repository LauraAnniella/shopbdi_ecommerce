from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import Http404
from django.db import IntegrityError
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.text import slugify
from django.core.exceptions import FieldError
from django.db.models import Count
import json
from django.http import JsonResponse
from .models import (
    Produit, Categorie, Panier, ArticlePanier,
    Commande, ArticleCommande, Avis, ListeSouhaits, Profil
)
from .forms import (
    InscriptionForm, ProfilForm, CommandeForm,
    AvisForm, RechercheForm
)


def accueil(request):
    produits_vedette = Produit.objects.filter(vedette=True, disponible=True)[:8]
    nouveautes = Produit.objects.filter(disponible=True).order_by('-created_at')[:8]
    categories = Categorie.objects.all()[:6]
    promotions = Produit.objects.filter(prix_promo__isnull=False, disponible=True)[:4]

    context = {
        'produits_vedette': produits_vedette,
        'nouveautes': nouveautes,
        'categories': categories,
        'promotions': promotions,
    }
    return render(request, 'store/accueil.html', context)


def catalogue(request):
    produits = Produit.objects.filter(disponible=True)
    categories = Categorie.objects.all()

    # Filtres
    categorie_slug = request.GET.get('categorie')
    recherche = request.GET.get('q', '')
    prix_min = request.GET.get('prix_min')
    prix_max = request.GET.get('prix_max')
    tri = request.GET.get('tri', '-created_at')
    en_promo = request.GET.get('promo')

    categorie_active = None
    if categorie_slug:
        categorie_active = get_object_or_404(Categorie, slug=categorie_slug)
        produits = produits.filter(categorie=categorie_active)

    if recherche:
        produits = produits.filter(
            Q(nom__icontains=recherche) |
            Q(description__icontains=recherche) |
            Q(categorie__nom__icontains=recherche)
        )

    if prix_min:
        produits = produits.filter(prix__gte=prix_min)
    if prix_max:
        produits = produits.filter(prix__lte=prix_max)
    if en_promo:
        produits = produits.filter(prix_promo__isnull=False)

    # Tri
    tri_options = {
        '-created_at': '-created_at',
        'prix_asc': 'prix',
        'prix_desc': '-prix',
        'nom': 'nom',
    }
    produits = produits.order_by(tri_options.get(tri, '-created_at'))

    # Pagination
    paginator = Paginator(produits, 12)
    page = request.GET.get('page')
    produits_page = paginator.get_page(page)

    context = {
        'produits': produits_page,
        'categories': categories,
        'categorie_active': categorie_active,
        'recherche': recherche,
        'tri': tri,
        'total_produits': produits.count(),
    }
    return render(request, 'store/catalogue.html', context)


def produit_detail(request, slug):
    produit = get_object_or_404(Produit, slug=slug, disponible=True)
    avis_liste = produit.avis.filter(approuve=True)
    note_moyenne = avis_liste.aggregate(Avg('note'))['note__avg']
    produits_similaires = Produit.objects.filter(
        categorie=produit.categorie, disponible=True
    ).exclude(pk=produit.pk)[:4]

    en_liste_souhaits = False
    avis_form = None
    if request.user.is_authenticated:
        en_liste_souhaits = ListeSouhaits.objects.filter(
            utilisateur=request.user, produit=produit
        ).exists()
        if not avis_liste.filter(utilisateur=request.user).exists():
            avis_form = AvisForm()

    if request.method == 'POST' and request.user.is_authenticated:
        avis_form = AvisForm(request.POST)
        if avis_form.is_valid():
            avis = avis_form.save(commit=False)
            avis.produit = produit
            avis.utilisateur = request.user
            avis.save()
            messages.success(request, "Votre avis a été publié !")
            return redirect('produit_detail', slug=slug)

    context = {
        'produit': produit,
        'avis_liste': avis_liste,
        'note_moyenne': note_moyenne,
        'produits_similaires': produits_similaires,
        'en_liste_souhaits': en_liste_souhaits,
        'avis_form': avis_form,
    }
    return render(request, 'store/produit_detail.html', context)


def categorie_detail(request, slug):
    return redirect(f'/catalogue/?categorie={slug}')


@login_required
def panier(request):
    panier_obj, _ = Panier.objects.get_or_create(utilisateur=request.user)
    articles = panier_obj.articles.select_related('produit').all()
    context = {
        'panier': panier_obj,
        'articles': articles,
    }
    return render(request, 'store/panier.html', context)


@login_required
def ajouter_panier(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id, disponible=True)
    panier_obj, _ = Panier.objects.get_or_create(utilisateur=request.user)
    article, created = ArticlePanier.objects.get_or_create(
        panier=panier_obj, produit=produit
    )
    if not created:
        if article.quantite < produit.stock:
            article.quantite += 1
            article.save()
            messages.success(request, f"Quantité mise à jour pour {produit.nom}")
        else:
            messages.warning(request, "Stock insuffisant")
    else:
        messages.success(request, f"{produit.nom} ajouté au panier !")

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'count': panier_obj.nombre_articles})

    return redirect('panier')


@login_required
def supprimer_panier(request, article_id):
    article = get_object_or_404(ArticlePanier, id=article_id, panier__utilisateur=request.user)
    nom = article.produit.nom
    article.delete()
    messages.success(request, f"{nom} retiré du panier.")
    return redirect('panier')


@login_required
def modifier_quantite(request, article_id):
    article = get_object_or_404(ArticlePanier, id=article_id, panier__utilisateur=request.user)
    quantite = int(request.POST.get('quantite', 1))
    if quantite > 0 and quantite <= article.produit.stock:
        article.quantite = quantite
        article.save()
    elif quantite <= 0:
        article.delete()
    return redirect('panier')


@login_required
def checkout(request):
    panier_obj = get_object_or_404(Panier, utilisateur=request.user)
    articles = panier_obj.articles.all()

    if not articles.exists():
        messages.warning(request, "Votre panier est vide.")
        return redirect('panier')

    profil = getattr(request.user, 'profil', None)
    initial_data = {}
    if profil:
        initial_data = {
            'nom_livraison': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'adresse': profil.adresse,
            'ville': profil.ville,
            'pays': profil.pays,
            'telephone': profil.telephone,
        }

    form = CommandeForm(request.POST or None, initial=initial_data)
    if request.method == 'POST' and form.is_valid():
        commande = form.save(commit=False)
        commande.utilisateur = request.user
        commande.sous_total = panier_obj.total
        commande.frais_livraison = 2000  # 2000 BIF
        commande.total = commande.sous_total + commande.frais_livraison
        commande.save()

        # Créer les articles de commande
        for article in articles:
            ArticleCommande.objects.create(
                commande=commande,
                produit=article.produit,
                nom_produit=article.produit.nom,
                prix_unitaire=article.produit.prix_actuel,
                quantite=article.quantite,
            )
            # Décrémenter le stock
            article.produit.stock -= article.quantite
            article.produit.save()

        # Vider le panier
        articles.delete()

        messages.success(request, f"🎉 Commande {commande.numero} passée avec succès !")
        return redirect('commande_detail', numero=commande.numero)

    frais_livraison = 2000
    context = {
        'form': form,
        'panier': panier_obj,
        'articles': articles,
        'frais_livraison': frais_livraison,
        'total_final': panier_obj.total + frais_livraison,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def mes_commandes(request):
    commandes = Commande.objects.filter(utilisateur=request.user)
    return render(request, 'store/mes_commandes.html', {'commandes': commandes})


@login_required
def commande_detail(request, numero):
    commande = get_object_or_404(Commande, numero=numero, utilisateur=request.user)
    return render(request, 'store/commande_detail.html', {'commande': commande})


def inscription(request):
    if request.user.is_authenticated:
        return redirect('accueil')
    form = InscriptionForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        Profil.objects.create(utilisateur=user)
        Panier.objects.create(utilisateur=user)
        login(request, user)
        messages.success(request, f"Bienvenue {user.username} ! Votre compte a été créé.")
        return redirect('accueil')
    return render(request, 'registration/inscription.html', {'form': form})


@login_required
def mon_profil(request):
    profil, _ = Profil.objects.get_or_create(utilisateur=request.user)
    form = ProfilForm(request.POST or None, request.FILES or None, instance=profil)
    if form.is_valid():
        form.save()
        messages.success(request, "Profil mis à jour avec succès !")
        return redirect('mon_profil')
    return render(request, 'store/mon_profil.html', {'form': form, 'profil': profil})


@login_required
def liste_souhaits(request):
    souhaits = ListeSouhaits.objects.filter(utilisateur=request.user).select_related('produit')
    return render(request, 'store/liste_souhaits.html', {'souhaits': souhaits})


@login_required
def toggle_souhait(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    souhait, created = ListeSouhaits.objects.get_or_create(
        utilisateur=request.user, produit=produit
    )
    if not created:
        souhait.delete()
        messages.info(request, f"{produit.nom} retiré de votre liste de souhaits.")
    else:
        messages.success(request, f"{produit.nom} ajouté à vos souhaits !")
    return redirect(request.META.get('HTTP_REFERER', 'liste_souhaits'))

def loginAdmin(request):
    return render(request, 'admin_login.html')


def dashboard(request):
    return render(request, 'dashboard.html')

def avis(request):
    avis_list = Avis.objects.all()
    
    # Pour déboguer dans la console
    print(f"Nombre d'avis : {avis_list.count()}")
    for avis in avis_list:
        print(f"Utilisateur: {avis.utilisateur}, Produit: {avis.produit}")
    
    context = {
        'Avis': avis_list,  # Notez la majuscule
    }
    return render(request, 'avis.html', context)

def ajouter_avis(request):
    if request.method == 'POST':
        utilisateur_id = request.POST.get('utilisateur')
        produit_id = request.POST.get('produit')
        note = request.POST.get('note')
        commentaire = request.POST.get('commentaire')
        approuve = request.POST.get('approuve') == 'on'
        
        Avis.objects.create(
            utilisateur_id=utilisateur_id,
            produit_id=produit_id,
            note=note,
            commentaire=commentaire,
            approuve=approuve
        )
        return redirect('liste_avis')
    
    context = {
        'utilisateurs': Utilisateur.objects.all(),
        'produits': Produit.objects.all(),
    }
    return render(request, 'template_avis.html', context)

def modifier_avis(request, avis_id):
    avis = get_object_or_404(Avis, id=avis_id)
    
    if request.method == 'POST':
        avis.utilisateur_id = request.POST.get('utilisateur')
        avis.produit_id = request.POST.get('produit')
        avis.note = request.POST.get('note')
        avis.commentaire = request.POST.get('commentaire')
        avis.approuve = request.POST.get('approuve') == 'on'
        avis.save()
        return redirect('liste_avis')
    
    context = {
        'avis_edit': avis,
        'utilisateurs': Utilisateur.objects.all(),
        'produits': Produit.objects.all(),
        'Avis': Avis.objects.all().select_related('utilisateur', 'produit'),
    }
    return render(request, 'avis.html', context)

def supprimer_avis(request, avis_id):
    avis = get_object_or_404(Avis, id=avis_id)
    avis.delete()
    return redirect('liste_avis')

# CATEGORIE



@login_required
def category_list(request):
    """
    Affiche la liste des catégories avec pagination, filtres et statistiques
    """
    # Récupérer toutes les catégories
    categories = Categorie.objects.all()
    
    # ===== STATISTIQUES CORRIGÉES =====
    stats = {
        'total': Categorie.objects.count(),  # Nombre total de catégories
        'active': Categorie.objects.filter(status='active').count(),  # Catégories actives
        'inactive': Categorie.objects.filter(status='inactive').count(),  # Catégories inactives
        'total_products': 0,  # Total des produits (à calculer)
    }
    
    # Compter les produits si la relation existe
    try:
        from .models import Produit
        stats['total_products'] = Produit.objects.count()
    except (ImportError, AttributeError):
        stats['total_products'] = 0
    
    # ===== FILTRES =====
    search_query = request.GET.get('search', '').strip()
    
    # Appliquer la recherche UNIQUEMENT sur les champs qui existent
    if search_query:
        # Option 1 : Recherche sur le nom seulement
        categories = categories.filter(
            Q(nom__icontains=search_query)
        )
    
    # Filtre par statut
    status_filter = request.GET.get('status', '')
    if status_filter in ['active', 'inactive']:
        categories = categories.filter(status=status_filter)
        # Mettre à jour les stats pour le filtre
        stats['filtered_count'] = categories.count()
    
    # ===== TRI =====
    sort_by = request.GET.get('sort', '-created_at')
    allowed_sorts = [
        'nom', '-nom', 
        'slug', '-slug', 
        'created_at', '-created_at', 
        'status', '-status',
        'updated_at', '-updated_at'
    ]
    if sort_by in allowed_sorts:
       categories = categories.order_by(sort_by)

    # Essayer différentes possibilités
    try:
        # Option 1 : Relation par défaut
        categories = categories.annotate(
            nb_produits=Count('produit_set', distinct=True)
        )
    except FieldError:
        try:
            # Option 2 : Relation avec related_name
            categories = categories.annotate(
                nb_produits=Count('produits', distinct=True)
            )
        except FieldError:
            # Option 3 : Compter directement dans une boucle
            for cat in categories:
                cat.nb_produits = cat.produit_set.count()
    
    # ===== PAGINATION =====
    page = request.GET.get('page', 1)
    per_page = request.GET.get('per_page', 10)
    
    try:
        per_page = int(per_page)
        if per_page not in [10, 25, 50, 100]:
            per_page = 10
    except:
        per_page = 10
    
    paginator = Paginator(categories, per_page)
    
    try:
        categories_page = paginator.page(page)
    except PageNotAnInteger:
        categories_page = paginator.page(1)
    except EmptyPage:
        categories_page = paginator.page(paginator.num_pages)
    
    # ===== PRÉPARATION DU CONTEXTE =====
    context = {
        'categories': categories_page,
        'stats': stats,
        'search_query': search_query,
        'status_filter': status_filter,
        'sort_by': sort_by,
        'per_page': per_page,
        'total_count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': categories_page.number,
        'has_previous': categories_page.has_previous(),
        'has_next': categories_page.has_next(),
        'previous_page_number': categories_page.previous_page_number() if categories_page.has_previous() else None,
        'next_page_number': categories_page.next_page_number() if categories_page.has_next() else None,
        'start_index': (categories_page.number - 1) * per_page + 1,
        'end_index': min(categories_page.number * per_page, paginator.count),
    }
    
    return render(request, 'categorie.html', context)

@login_required
def category_create(request):
    """Créer une nouvelle catégorie"""
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        status = request.POST.get('status', 'active')
        color = request.POST.get('color', '#667eea')
        icon = request.POST.get('icon', 'fa-tag')
        
        if not nom:
            messages.error(request, 'Le nom de la catégorie est requis.')
            return redirect('categories:category_create')
        
        # Vérifier si le nom existe déjà
        if Categorie.objects.filter(nom=nom).exists():
            messages.error(request, f'Une catégorie nommée "{nom}" existe déjà.')
            return redirect('categories:category_create')
        
        # Créer la catégorie
        category = Categorie.objects.create(
            nom=nom,
            description=description,
            status=status,
            color=color,
            icon=icon,
        )
        
        messages.success(request, f'Catégorie "{category.nom}" créée avec succès!')
        return redirect('categories:category_list')
    
    return render(request, 'categories/form.html', {
        'title': 'Créer une catégorie',
        'action': 'create'
    })

@login_required
def category_edit(request, pk):
    """Modifier une catégorie existante"""
    category = get_object_or_404(Categorie, pk=pk)
    
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        status = request.POST.get('status', 'active')
        color = request.POST.get('color', '#667eea')
        icon = request.POST.get('icon', 'fa-tag')
        
        if not nom:
            messages.error(request, 'Le nom de la catégorie est requis.')
            return redirect('categories:category_edit', pk=pk)
        
        # Vérifier si le nom existe déjà (sauf pour cette catégorie)
        if Categorie.objects.filter(nom=nom).exclude(id=pk).exists():
            messages.error(request, f'Une catégorie nommée "{nom}" existe déjà.')
            return redirect('categories:category_edit', pk=pk)
        
        # Mettre à jour
        category.nom = nom
        category.description = description
        category.status = status
        category.color = color
        category.icon = icon
        category.save()
        
        messages.success(request, f'Catégorie "{category.nom}" mise à jour avec succès!')
        return redirect('categories:category_list')
    
    return render(request, 'categories.html', {
        'title': 'Modifier la catégorie',
        'category': category,
        'action': 'edit'
    })

@login_required
def category_delete(request, pk):
    """Supprimer une catégorie"""
    category = get_object_or_404(Categorie, pk=pk)
    
    if request.method == 'POST':
        # Vérifier si la catégorie peut être supprimée
        if not category.can_delete():
            messages.error(request, f'La catégorie "{category.nom}" contient des produits et ne peut pas être supprimée.')
            return redirect('categories:category_list')
        
        nom = category.nom
        category.delete()
        messages.success(request, f'Catégorie "{nom}" supprimée avec succès!')
        return redirect('categories:category_list')
    
    return render(request, 'categories/delete_confirm.html', {
        'category': category,
        'can_delete': category.can_delete()
    })

# ===== API VIEWS =====

@require_http_methods(["GET"])
def get_categories_api(request):
    """API pour récupérer les catégories en JSON"""
    page = request.GET.get('page', 1)
    per_page = request.GET.get('per_page', 20)
    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')
    
    categories = Categorie.objects.all().order_by('-created_at')
    
    if search:
        categories = categories.filter(
            Q(nom__icontains=search) |
            Q(slug__icontains=search) |
            Q(description__icontains=search)
        )
    
    if status in ['active', 'inactive']:
        categories = categories.filter(status=status)
    
    paginator = Paginator(categories, per_page)
    
    try:
        categories_page = paginator.page(page)
    except:
        categories_page = paginator.page(1)
    
    data = []
    for cat in categories_page:
        data.append({
            'id': cat.id,
            'nom': cat.nom,
            'slug': cat.slug,
            'description': cat.description or '',
            'image': cat.image.url if cat.image else None,
            'status': cat.status,
            'status_display': cat.get_status_display(),
            'color': cat.color,
            'icon': cat.icon,
            'nb_produits': cat.get_product_count(),
            'created_at': cat.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': cat.updated_at.strftime('%Y-%m-%d %H:%M:%S') if hasattr(cat, 'updated_at') else None,
        })
    
    return JsonResponse({
        'success': True,
        'data': data,
        'pagination': {
            'current_page': categories_page.number,
            'total_pages': paginator.num_pages,
            'total_items': paginator.count,
            'per_page': per_page,
        }
    })

@csrf_exempt
@require_http_methods(["POST"])
def create_category_api(request):
    """API pour créer une catégorie"""
    try:
        data = json.loads(request.body)
        nom = data.get('nom')
        
        if not nom:
            return JsonResponse({'success': False, 'error': 'Le nom est requis'}, status=400)
        
        # Générer le slug automatiquement (le modèle le fera)
        category = Categorie.objects.create(
            nom=nom,
            description=data.get('description', ''),
            status=data.get('status', 'active'),
            color=data.get('color', '#667eea'),
            icon=data.get('icon', 'fa-tag'),
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Catégorie créée avec succès',
            'data': {
                'id': category.id,
                'nom': category.nom,
                'slug': category.slug,
                'description': category.description,
                'status': category.status,
                'status_display': category.get_status_display(),
                'color': category.color,
                'icon': category.icon,
                'created_at': category.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            }
        })
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Données JSON invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def update_category_api(request, category_id):
    """API pour mettre à jour une catégorie"""
    try:
        category = get_object_or_404(Categorie, id=category_id)
        data = json.loads(request.body)
        
        if 'nom' in data:
            category.nom = data['nom']
        
        if 'description' in data:
            category.description = data['description']
        
        if 'status' in data and data['status'] in ['active', 'inactive']:
            category.status = data['status']
        
        if 'color' in data:
            category.color = data['color']
        
        if 'icon' in data:
            category.icon = data['icon']
        
        category.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Catégorie mise à jour avec succès',
            'data': {
                'id': category.id,
                'nom': category.nom,
                'slug': category.slug,
                'description': category.description,
                'status': category.status,
                'status_display': category.get_status_display(),
                'color': category.color,
                'icon': category.icon,
                'updated_at': category.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            }
        })
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Données JSON invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_category_api(request, category_id):
    """API pour supprimer une catégorie"""
    try:
        category = get_object_or_404(Categorie, id=category_id)
        
        if not category.can_delete():
            return JsonResponse({
                'success': False, 
                'error': 'Cette catégorie contient des produits et ne peut pas être supprimée'
            }, status=400)
        
        nom = category.nom
        category.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Catégorie "{nom}" supprimée avec succès'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

def category_detail(request, category_id):
    """Vue détaillée d'une catégorie"""
    category = get_object_or_404(Categorie, id=category_id)
    
    # Récupérer les produits de cette catégorie (si la relation existe)
    produits = []
    try:
        from .models import Produit
        produits = Produit.objects.filter(categorie=category)[:10]
    except (ImportError, AttributeError):
        pass
    
    # Catégories similaires (même statut)
    similar_categories = Categorie.objects.filter(status='active').exclude(id=category.id)[:4]
    
    context = {
        'category': category,
        'produits': produits,
        'similar_categories': similar_categories,
        'nb_produits': len(produits),
    }
    
    return render(request, 'store/category_detail.html', context)
    
def create_category(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        slug = request.POST.get('slug')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        status = request.POST.get('status', 'active')
        color = request.POST.get('color', '#667eea')
        icon = request.POST.get('icon', 'fa-tag')
        
        if not nom:
            messages.error(request, 'Le nom de la catégorie est requis !')
            return render(request, 'categorie.html')
        
        # Générer le slug si non fourni
        if not slug:
            slug = slugify(nom)
        
        # Rendre le slug unique
        original_slug = slug
        counter = 1
        while Categorie.objects.filter(slug=slug).exists():
            slug = f"{original_slug}-{counter}"
            counter += 1
        
        try:
            categorie = Categorie.objects.create(
                nom=nom,
                slug=slug,
                description=description,
                image=image,
                status=status,
                color=color,
                icon=icon
            )
            messages.success(request, f'Catégorie "{categorie.nom}" créée avec succès !')
            return redirect('category_list')
        except IntegrityError as e:
            # Si l'erreur persiste, générer un nouveau slug
            if 'UNIQUE constraint failed' in str(e):
                slug = f"{slugify(nom)}-{Categorie.objects.count() + 1}"
                categorie = Categorie.objects.create(
                    nom=nom,
                    slug=slug,
                    description=description,
                    image=image,
                    status=status,
                    color=color,
                    icon=icon
                )
                messages.success(request, f'Catégorie "{categorie.nom}" créée avec succès !')
                return redirect('category_list')
            else:
                messages.error(request, f'Erreur : {str(e)}')
        
    return render(request, 'categorie.html')

def edit_categorie(request, id):
    """
    Version simplifiée de la modification
    """
    categorie = get_object_or_404(Categorie, id=id)
    
    if request.method == 'POST':
        # Récupérer les données manuellement
        nom = request.POST.get('nom')
        slug = request.POST.get('slug')
        description = request.POST.get('description')
        status = request.POST.get('status', 'active')
        color = request.POST.get('color', '#667eea')
        icon = request.POST.get('icon', 'fa-tag')
        image = request.FILES.get('image')
        
        # Validation
        if not nom:
            messages.error(request, 'Le nom est requis !')
            return render(request, 'categorie.html', {'categorie': categorie})
        
        # Mettre à jour
        categorie.nom = nom
        categorie.slug = slug if slug else slugify(nom)
        categorie.description = description
        categorie.status = status
        categorie.color = color
        categorie.icon = icon
        
        if image:
            categorie.image = image
        
        try:
            categorie.save()
            messages.success(request, f'Catégorie "{categorie.nom}" mise à jour avec succès !')
            return redirect('category_list')
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')
    
    context = {
        'categorie': categorie,
        'is_edit': True,
    }
    
    return render(request, 'categorie.html', context)

def delete_category(request, id):
    """
    Vue pour supprimer une catégorie
    """
    categorie = get_object_or_404(Categorie, id=id)
    
    if request.method == 'POST':
        nom = categorie.nom
        try:
            categorie.delete()
            messages.success(request, f'Catégorie "{nom}" supprimée avec succès !')
            return redirect('category_list')
        except Exception as e:
            messages.error(request, f'Erreur : {str(e)}')
    
    return render(request, 'categorie.html', {'categorie': categorie})


from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# ============================================================
# CONFIGURATION CENTRALISÉE (DOIT ÊTRE AVANT LES VUES)
# ============================================================

STATUS_CONFIG = {
    'pending': {'class': 'pending', 'icon': '⏳', 'label': 'En attente'},
    'confirmed': {'class': 'confirmed', 'icon': '✅', 'label': 'Confirmée'},
    'preparing': {'class': 'preparing', 'icon': '📦', 'label': 'En préparation'},
    'shipped': {'class': 'shipped', 'icon': '🚚', 'label': 'Expédiée'},
    'delivered': {'class': 'delivered', 'icon': '🎉', 'label': 'Livrée'},
    'cancelled': {'class': 'cancelled', 'icon': '❌', 'label': 'Annulée'},
}

PAYMENT_CONFIG = {
    'card': {'icon': '💳', 'label': 'Carte bancaire'},
    'transfer': {'icon': '🏦', 'label': 'Virement'},
    'mobile': {'icon': '📱', 'label': 'Mobile Money'},
    'delivery': {'icon': '💵', 'label': 'Paiement à la livraison'},
}

# ============================================================
# VUE PRINCIPALE
# ============================================================

@login_required
def liste_commandes(request):
    """
    Vue pour afficher la liste des commandes avec statistiques automatiques
    """
    # Récupérer les paramètres
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all')
    payment_filter = request.GET.get('payment', 'all')
    paid_filter = request.GET.get('paid', 'all')
    date_filter = request.GET.get('date', 'all')
    page = request.GET.get('page', 1)
    per_page = request.GET.get('per_page', 10)

    try:
        per_page = max(1, int(per_page))
    except (ValueError, TypeError):
        per_page = 10

    # Récupérer les commandes
    commandes = Commande.objects.select_related('utilisateur').all().order_by('-created_at')

    # --- FILTRES ---
    if search_query:
        commandes = commandes.filter(
            Q(numero__icontains=search_query) |
            Q(utilisateur__username__icontains=search_query) |
            Q(utilisateur__email__icontains=search_query) |
            Q(nom_livraison__icontains=search_query)
        )

    if status_filter and status_filter != 'all':
        commandes = commandes.filter(statut=status_filter)

    if payment_filter and payment_filter != 'all':
        commandes = commandes.filter(methode_paiement=payment_filter)

    if paid_filter and paid_filter != 'all':
        commandes = commandes.filter(paiement_effectue=(paid_filter == 'yes'))

    if date_filter and date_filter != 'all':
        today = timezone.now().date()
        if date_filter == 'today':
            commandes = commandes.filter(created_at__date=today)
        elif date_filter == 'week':
            commandes = commandes.filter(created_at__date__gte=today - timedelta(days=7))
        elif date_filter == 'month':
            commandes = commandes.filter(created_at__date__gte=today - timedelta(days=30))
        elif date_filter == 'year':
            commandes = commandes.filter(created_at__date__gte=today - timedelta(days=365))

    # ============================================================
    # 📊 CALCUL AUTOMATIQUE DES STATISTIQUES
    # ============================================================
    
    # 1. Statistiques de base
    total_commandes = Commande.objects.count()
    
    # 2. Statistiques par statut (calcul automatique)
    stats = {
        # Total général
        'total': total_commandes,
        
        # Par statut (comptage automatique)
        'pending': Commande.objects.filter(statut='pending').count(),
        'confirmed': Commande.objects.filter(statut='confirmed').count(),
        'preparing': Commande.objects.filter(statut='preparing').count(),
        'shipped': Commande.objects.filter(statut='shipped').count(),
        'delivered': Commande.objects.filter(statut='delivered').count(),
        'cancelled': Commande.objects.filter(statut='cancelled').count(),
        
        # Statistiques financières
        'total_revenue': Commande.objects.filter(paiement_effectue=True).aggregate(
            total=Sum('total')
        )['total'] or 0,
        
        'total_revenue_all': Commande.objects.aggregate(
            total=Sum('total')
        )['total'] or 0,
        
        'average_order': Commande.objects.aggregate(
            avg=Sum('total') / Count('id')
        )['avg'] or 0,
        
        # Statistiques de paiement
        'paid_count': Commande.objects.filter(paiement_effectue=True).count(),
        'unpaid_count': Commande.objects.filter(paiement_effectue=False).count(),
        
        # Statistiques par méthode de paiement
        'payment_card': Commande.objects.filter(methode_paiement='card').count(),
        'payment_transfer': Commande.objects.filter(methode_paiement='transfer').count(),
        'payment_mobile': Commande.objects.filter(methode_paiement='mobile').count(),
        'payment_delivery': Commande.objects.filter(methode_paiement='delivery').count(),
        
        # Statistiques par date (aujourd'hui)
        'today_count': Commande.objects.filter(created_at__date=timezone.now().date()).count(),
        'today_revenue': Commande.objects.filter(
            created_at__date=timezone.now().date(),
            paiement_effectue=True
        ).aggregate(total=Sum('total'))['total'] or 0,
        
        # Statistiques par date (7 derniers jours)
        'week_count': Commande.objects.filter(
            created_at__date__gte=timezone.now().date() - timedelta(days=7)
        ).count(),
        'week_revenue': Commande.objects.filter(
            created_at__date__gte=timezone.now().date() - timedelta(days=7),
            paiement_effectue=True
        ).aggregate(total=Sum('total'))['total'] or 0,
        
        # Statistiques par date (30 derniers jours)
        'month_count': Commande.objects.filter(
            created_at__date__gte=timezone.now().date() - timedelta(days=30)
        ).count(),
        'month_revenue': Commande.objects.filter(
            created_at__date__gte=timezone.now().date() - timedelta(days=30),
            paiement_effectue=True
        ).aggregate(total=Sum('total'))['total'] or 0,
    }
    
    # Ajouter les pourcentages
    if stats['total'] > 0:
        stats['pending_percent'] = (stats['pending'] / stats['total']) * 100
        stats['confirmed_percent'] = (stats['confirmed'] / stats['total']) * 100
        stats['delivered_percent'] = (stats['delivered'] / stats['total']) * 100
        stats['cancelled_percent'] = (stats['cancelled'] / stats['total']) * 100
        stats['paid_percent'] = (stats['paid_count'] / stats['total']) * 100
        stats['unpaid_percent'] = (stats['unpaid_count'] / stats['total']) * 100
    else:
        stats['pending_percent'] = 0
        stats['confirmed_percent'] = 0
        stats['delivered_percent'] = 0
        stats['cancelled_percent'] = 0
        stats['paid_percent'] = 0
        stats['unpaid_percent'] = 0

    # --- PAGINATION ---
    paginator = Paginator(commandes, per_page)
    total_orders_count = commandes.count()

    try:
        commandes_page = paginator.page(page)
    except PageNotAnInteger:
        commandes_page = paginator.page(1)
    except EmptyPage:
        commandes_page = paginator.page(paginator.num_pages)

    start_index = (commandes_page.number - 1) * per_page + 1
    end_index = min(start_index + per_page - 1, total_orders_count)

    # --- PRÉPARER LES DONNÉES ---
    orders_with_metadata = []
    for commande in commandes_page:
        status_config = STATUS_CONFIG.get(commande.statut, {})
        payment_config = PAYMENT_CONFIG.get(commande.methode_paiement, {})
        
        if hasattr(commande, 'utilisateur'):
            user_name = commande.utilisateur.get_full_name() or commande.utilisateur.username
            user_initial = commande.utilisateur.username[:1].upper()
        else:
            user_name = str(commande.utilisateur)
            user_initial = user_name[:1].upper()

        order_data = {
            'id': commande.id,
            'numero': commande.numero,
            'user': user_name,
            'user_initial': user_initial,
            'statut': commande.statut,
            'status_class': status_config.get('class', 'pending'),
            'status_icon': status_config.get('icon', ''),
            'status_label': status_config.get('label', commande.statut),
            'total': f"{commande.total:,.0f} FCFA",
            'payment_method': payment_config.get('label', commande.methode_paiement),
            'payment_icon': payment_config.get('icon', ''),
            'paid': commande.paiement_effectue,
            'created_at': commande.created_at.strftime('%d/%m/%Y %H:%M'),
            'nom_livraison': commande.nom_livraison,
            'telephone': commande.telephone,
            'ville': commande.ville,
        }
        orders_with_metadata.append(order_data)

    # --- CONTEXTE ---
    context = {
        'orders': orders_with_metadata,
        'stats': stats,  # ✅ Toutes les statistiques calculées automatiquement
        'search_query': search_query,
        'current_page': commandes_page.number,
        'total_pages': paginator.num_pages,
        'total_orders': total_orders_count,
        'start_index': start_index,
        'end_index': end_index,
        'per_page': per_page,
        'has_previous': commandes_page.has_previous(),
        'has_next': commandes_page.has_next(),
        'previous_page_number': commandes_page.previous_page_number() if commandes_page.has_previous() else None,
        'next_page_number': commandes_page.next_page_number() if commandes_page.has_next() else None,
        'current_status': status_filter,
        'current_payment': payment_filter,
        'current_paid': paid_filter,
        'current_date': date_filter,
    }

    return render(request, 'commande.html', context)