from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class Regle(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    montant = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.nom} - {self.montant} €"


class Joueur(AbstractUser):
    ROLE_CHOICES = [
        ('JOUEUR', 'Joueur'),
        ('BALANCE', 'Balance'),
        ('ADMIN', 'Administrateur'),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='JOUEUR')

    must_change_password = models.BooleanField(default=False, verbose_name="Doit changer son mot de passe",)

    @property
    def total_amendes(self):
        # somme de toutes ses amendes
        total = sum(a.montant() for a in self.amendes.all())
        return total

    @property
    def total_paye(self):
        # somme de tous ses paiements
        total = sum(p.montant for p in self.paiements.all())
        return total

    @property
    def solde(self):
        # ce qu'il doit encore
        return self.total_amendes - self.total_paye

    def __str__(self):
        return self.username


class Amende(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="amendes"
    )
    regle = models.ForeignKey(Regle, on_delete=models.CASCADE)
    jour_match = models.BooleanField(default=False, verbose_name="Jour de match")
    date = models.DateField(auto_now_add=True)

    def montant(self):
        base = self.regle.montant
        if self.jour_match:
            return base * 2
        return base

    def __str__(self):
        return f"{self.joueur.username} - {self.regle.nom} - {self.montant()} €"


class Paiement(models.Model):
    joueur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="paiements"
    )
    montant = models.DecimalField(max_digits=6, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    commentaire = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.joueur.username} - {self.montant} € le {self.date}"
