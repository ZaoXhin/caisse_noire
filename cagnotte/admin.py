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
    fieldsets = UserAdmin.fieldsets + (
        ("Rôle et statut", {"fields": ("role", "must_change_password")}),
    )

    list_display = ("username", "first_name", "last_name", "role", "must_change_password")
