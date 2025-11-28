from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Joueur, Regle, Paiement
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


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

class FirstPasswordChangeForm(forms.Form):
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(attrs={"class": "input"}),
    )
    new_password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={"class": "input"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("new_password1")
        p2 = cleaned_data.get("new_password2")

        if p1 and p2 and p1 != p2:
            raise ValidationError("Les deux mots de passe ne correspondent pas.")

        # validations Django (longueur, simplicité, etc.)
        if p1:
            validate_password(p1)

        return cleaned_data
    
class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ["joueur", "montant", "commentaire" ]
        widgets = {
            "joueur": forms.Select(attrs={"class": "input"}),
            "montant": forms.NumberInput(attrs={"class": "input", "step": "0.01"}),
            "date": forms.DateInput(attrs={"type": "date", "class": "input"}),
        }
        labels = {
            "joueur": "Joueur",
            "montant": "Montant payé (€)",
            "date": "Date du paiement",
        }
    