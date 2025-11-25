from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Regle, Amende, Joueur, Paiement


@admin.register(Regle)
class RegleAdmin(admin.ModelAdmin):
    list_display = ("nom", "montant")


@admin.register(Amende)
class AmendeAdmin(admin.ModelAdmin):
    list_display = ("joueur", "regle", "montant", "jour_match", "date")
    list_filter = ("joueur", "regle", "jour_match")


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("joueur", "montant", "date", "commentaire")
    list_filter = ("joueur",)


@admin.register(Joueur)
class JoueurAdmin(UserAdmin):
    # On reprend la config par défaut de Django pour les users
    fieldsets = UserAdmin.fieldsets + (
        ("Rôle", {"fields": ("role",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Rôle", {"fields": ("role",)}),
    )

    list_display = ("username", "email", "role", "total_amendes", "total_paye", "solde", "is_active")
    list_filter = ("role", "is_active")
