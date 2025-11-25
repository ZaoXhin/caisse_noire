from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Joueur, Regle


class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse e-mail")
    first_name = forms.CharField(required=True, label="Prénom")
    last_name = forms.CharField(required=True, label="Nom de famille")

    class Meta:
        model = Joueur
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "JOUEUR"  # tous les inscrits sont joueurs de base
        if commit:
            user.save()
        return user


class RegleForm(forms.ModelForm):
    class Meta:
        model = Regle
        fields = ["nom", "description", "montant"]
        labels = {
            "nom": "Nom de la règle",
            "description": "Description",
            "montant": "Montant (€)",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

class AmendeMultiForm(forms.Form):
    regle = forms.ModelChoiceField(
        queryset=Regle.objects.all(),
        label="Règle"
    )
    joueurs = forms.ModelMultipleChoiceField(
        queryset=Joueur.objects.filter(is_active=True).order_by("username"),
        label="Joueurs concernés",
        widget=forms.SelectMultiple(attrs={"size": 8})
    )
    jour_match = forms.BooleanField(
        required=False,
        label="Jour de match"
    )

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Joueur
        fields = ("username", "first_name", "last_name", "email")
        labels = {
            "username": "Pseudo",
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "Adresse e-mail",
        }

