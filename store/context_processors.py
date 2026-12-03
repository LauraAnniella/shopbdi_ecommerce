from .models import Panier


def cart_count(request):
    """Injecte le nombre d'articles du panier dans tous les templates."""
    count = 0
    if request.user.is_authenticated:
        try:
            panier = Panier.objects.get(utilisateur=request.user)
            count = panier.nombre_articles
        except Panier.DoesNotExist:
            pass
    return {'cart_count': count}
