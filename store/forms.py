from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Commande, Profil, Avis, Categorie
from django import forms
from django.utils.text import slugify




class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse email")
    first_name = forms.CharField(max_length=50, required=True, label="Prénom")
    last_name = forms.CharField(max_length=50, required=True, label="Nom")

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['password1'].label = "Mot de passe"
        self.fields['password2'].label = "Confirmer le mot de passe"


class ProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['telephone', 'adresse', 'ville', 'pays', 'avatar']
        widgets = {
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+257 XX XXX XXX'}),
            'adresse': forms.TextInput(attrs={'class': 'form-control'}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'pays': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'telephone': 'Téléphone',
            'adresse': 'Adresse',
            'ville': 'Ville',
            'pays': 'Pays',
            'avatar': 'Photo de profil',
        }


class CommandeForm(forms.ModelForm):
    class Meta:
        model = Commande
        fields = [
            'nom_livraison', 'adresse', 'ville',
            'code_postal', 'pays', 'telephone',
            'methode_paiement', 'notes'
        ]
        widgets = {
            'nom_livraison': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom complet'}),
            'adresse': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rue, quartier...'}),
            'ville': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bujumbura'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control'}),
            'pays': forms.TextInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+257 XX XXX XXX'}),
            'methode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Instructions de livraison...'}),
        }
        labels = {
            'nom_livraison': 'Nom complet',
            'adresse': 'Adresse de livraison',
            'ville': 'Ville',
            'code_postal': 'Code postal',
            'pays': 'Pays',
            'telephone': 'Téléphone',
            'methode_paiement': 'Mode de paiement',
            'notes': 'Notes (optionnel)',
        }


class AvisForm(forms.ModelForm):
    class Meta:
        model = Avis
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.Select(attrs={'class': 'form-select'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Partagez votre expérience...'}),
        }
        labels = {
            'note': 'Note',
            'commentaire': 'Commentaire',
        }


class RechercheForm(forms.Form):
    q = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Rechercher un produit...',
        }),
        label=''
    )
class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'slug', 'description', 'image', 'status', 'color', 'icon']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Électronique, Vêtements, etc.'
            }),
            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: electronique, vetements, etc.'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description de la catégorie...'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'status': forms.HiddenInput(),
            'color': forms.TextInput(attrs={
                'type': 'color',
                'class': 'color-input'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'fa-tag, fa-box, fa-laptop, etc.'
            }),
        }
    
    def clean_slug(self):
        slug = self.cleaned_data.get('slug')
        if not slug:
            # Générer automatiquement le slug depuis le nom
            nom = self.cleaned_data.get('nom')
            if nom:
                slug = slugify(nom)
        return slug
    
    def clean_nom(self):
        nom = self.cleaned_data.get('nom')
        if not nom:
            raise forms.ValidationError('Le nom de la catégorie est requis !')
        return nom