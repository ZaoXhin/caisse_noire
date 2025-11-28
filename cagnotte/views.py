from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponseForbidden
from django.contrib.auth import logout as auth_logout
from django.http import HttpResponse
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView


from .models import Joueur, Amende, Paiement, Regle
from .forms import RegleForm, AmendeMultiForm, ProfileForm, FirstPasswordChangeForm, PaiementForm



def classement_payeurs(request):
    joueurs = Joueur.objects.all()
    # On trie en fonction du total d'amendes reçues, du plus grand au plus petit
    joueurs_tries = sorted(joueurs, key=lambda j: j.total_amendes, reverse=True)
    return render(request, "cagnotte/classement.html", {"joueurs": joueurs_tries})

@login_required
def dashboard(request):
    joueur = request.user  # utilisateur connecté

    # Ses amendes et paiements
    amendes = joueur.amendes.select_related("regle").order_by("-date")
    paiements = joueur.paiements.order_by("-date")

    context = {
        "joueur": joueur,
        "role": joueur.role,
        "amendes": amendes,
        "paiements": paiements,
        "total_amendes": joueur.total_amendes,
        "total_paye": joueur.total_paye,
        "solde": joueur.solde,
    }

    # Infos en plus pour Balance et Admin
    if joueur.role in ("BALANCE", "ADMIN"):
        context["tous_les_joueurs"] = Joueur.objects.all()

    # Infos globales pour Admin uniquement
    if joueur.role == "ADMIN":
        toutes_amendes = Amende.objects.all()
        total_amendes_caisse = sum(a.montant() for a in toutes_amendes)
        total_paiements_caisse = Paiement.objects.aggregate(
            total=Sum("montant")
        )["total"] or 0
        context["total_caisse"] = total_amendes_caisse - total_paiements_caisse

    return render(request, "cagnotte/dashboard.html", context)

def logout_view(request):
    auth_logout(request)
    return redirect("login")

def regles(request):
    regles = Regle.objects.all().order_by("nom")
    peut_editer = (
        request.user.is_authenticated
        and request.user.role in ("BALANCE", "ADMIN")
    )
    return render(
        request,
        "cagnotte/regles.html",
        {"regles": regles, "peut_editer": peut_editer},
    )


def _verifier_balance_ou_admin(user):
    return user.is_authenticated and user.role in ("BALANCE", "ADMIN")


@login_required
def regle_add(request):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")
    if request.method == "POST":
        form = RegleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("regles")
    else:
        form = RegleForm()
    return render(request, "cagnotte/regle_form.html", {"form": form, "mode": "add"})


@login_required
def regle_edit(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")
    regle = get_object_or_404(Regle, pk=pk)
    if request.method == "POST":
        form = RegleForm(request.POST, instance=regle)
        if form.is_valid():
            form.save()
            return redirect("regles")
    else:
        form = RegleForm(instance=regle)
    return render(
        request,
        "cagnotte/regle_form.html",
        {"form": form, "mode": "edit", "regle": regle},
    )


@login_required
def regle_delete(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")
    regle = get_object_or_404(Regle, pk=pk)
    if request.method == "POST":
        regle.delete()
        return redirect("regles")
    return render(
        request,
        "cagnotte/regle_delete_confirm.html",
        {"regle": regle},
    )

def _verifier_balance_ou_admin(user):
    return user.is_authenticated and user.role in ("BALANCE", "ADMIN")


@login_required
def amendes_list(request):
    # historique de toutes les amendes, dernier d’abord
    amendes = Amende.objects.select_related("joueur", "regle").order_by("-date", "-id")
    peut_editer = _verifier_balance_ou_admin(request.user)
    return render(
        request,
        "cagnotte/amendes.html",
        {"amendes": amendes, "peut_editer": peut_editer},
    )


@login_required
def amende_add(request):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    if request.method == "POST":
        form = AmendeMultiForm(request.POST)
        if form.is_valid():
            regle = form.cleaned_data["regle"]
            joueurs = form.cleaned_data["joueurs"]
            jour_match = form.cleaned_data["jour_match"]

            # On crée une amende pour chaque joueur sélectionné
            for joueur in joueurs:
                Amende.objects.create(
                    joueur=joueur,
                    regle=regle,
                    jour_match=jour_match,
                )
            return redirect("amendes_list")
    else:
        form = AmendeMultiForm()

    return render(
        request,
        "cagnotte/amende_form.html",
        {"form": form, "mode": "add"},
    )


@login_required
def amende_edit(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    amende = get_object_or_404(Amende, pk=pk)

    # On réutilise le formulaire, mais pour un seul joueur
    if request.method == "POST":
        # On triche un peu : joueur unique
        data = request.POST.copy()
        data.setlist("joueurs", [str(amende.joueur.id)])
        form = AmendeMultiForm(data)
        if form.is_valid():
            regle = form.cleaned_data["regle"]
            jour_match = form.cleaned_data["jour_match"]
            amende.regle = regle
            amende.jour_match = jour_match
            amende.save()
            return redirect("amendes_list")
    else:
        form = AmendeMultiForm(
            initial={
                "regle": amende.regle,
                "joueurs": [amende.joueur],
                "jour_match": amende.jour_match,
            }
        )

    return render(
        request,
        "cagnotte/amende_form.html",
        {"form": form, "mode": "edit", "amende": amende},
    )


@login_required
def amende_delete(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    amende = get_object_or_404(Amende, pk=pk)
    if request.method == "POST":
        amende.delete()
        return redirect("amendes_list")

    return render(
        request,
        "cagnotte/amende_delete_confirm.html",
        {"amende": amende},
    )

 # --- CONNEXION ---

@login_required
def profile(request):
    user = request.user
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = ProfileForm(instance=user)
    return render(request, "cagnotte/profile.html", {"form": form})

def first_setup_admin(request):
    User = get_user_model()
    if User.objects.filter(is_superuser=True).exists():
        return HttpResponse("Un admin existe déjà.")
    
    user = User.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="admin2025!"
    )
    return HttpResponse(
        "Admin créé.<br>"
        "Identifiants : <br>"
        "Utilisateur : admin<br>"
        "Mot de passe : admin2025!<br>"
        "Va sur /admin/ pour te connecter, change ce mot de passe, "
        "puis supprime cette vue du code."
    )
def _verifier_balance_ou_admin(user):
    return user.is_authenticated and user.role in ("BALANCE", "ADMIN")

@login_required
def gestion_joueurs(request):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    joueurs = Joueur.objects.all().order_by("username")
    current = request.user

    if request.method == "POST":
        action = request.POST.get("action")
        user_id = request.POST.get("user_id")

        try:
            cible = Joueur.objects.get(pk=user_id)
        except Joueur.DoesNotExist:
            return redirect("gestion_joueurs")

        # BALANCE et ADMIN peuvent changer des rôles, mais une BALANCE ne touche
        # pas aux admins.
        if action == "set_balance":
            if current.role == "ADMIN" or (current.role == "BALANCE" and cible.role != "ADMIN"):
                cible.role = "BALANCE"
                cible.save()

        elif action == "set_joueur":
            # une balance peut se retirer elle-même ou ramener un autre joueur balance à joueur
            if current.role == "ADMIN" or (current.role == "BALANCE" and cible.role != "ADMIN"):
                # on évite juste de retirer le dernier admin éventuel, au cas où
                if not (cible.role == "ADMIN" and Joueur.objects.filter(role="ADMIN").count() <= 1):
                    cible.role = "JOUEUR"
                    cible.save()

        elif action == "delete" and current.role == "ADMIN":
            # l'admin peut supprimer, sauf lui-même par sécurité
            if cible != current:
                cible.delete()

        return redirect("gestion_joueurs")

    return render(
        request,
        "cagnotte/joueurs.html",
        {
            "joueurs": joueurs,
            "user": current,
        },
    )

class CustomLoginView(LoginView):
    template_name = "cagnotte/login.html"

    def get_success_url(self):
        user = self.request.user
        if getattr(user, "must_change_password", False):
            return reverse_lazy("first_password_change")
        return super().get_success_url()

@login_required
def first_password_change(request):
    user = request.user

    # S'il a déjà changé son mot de passe, on le renvoie au dashboard
    if not getattr(user, "must_change_password", False):
        return redirect("dashboard")

    if request.method == "POST":
        form = FirstPasswordChangeForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data["new_password1"]
            user.set_password(new_password)
            user.must_change_password = False
            user.save()

            # on garde la session ouverte
            update_session_auth_hash(request, user)
            messages.success(request, "Ton mot de passe a bien été mis à jour.")
            return redirect("dashboard")
    else:
        form = FirstPasswordChangeForm()

    return render(
        request,
        "cagnotte/first_password_change.html",
        {"form": form},
    )

# --- PAIEMENTS ---

@login_required
def paiement_list(request):
    # historique de tous les paiements, dernier d’abord
    paiements = Paiement.objects.select_related("joueur").order_by("-date", "-id")
    peut_editer = _verifier_balance_ou_admin(request.user)
    return render(
        request,
        "cagnotte/paiements.html",
        {"paiements": paiements, "peut_editer": peut_editer},
    )


@login_required
def paiement_add(request):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    if request.method == "POST":
        form = PaiementForm(request.POST)
        if form.is_valid():
            form.save()  # crée directement l'objet Paiement
            return redirect("paiement_list")
    else:
        form = PaiementForm()

    return render(
        request,
        "cagnotte/paiement_form.html",
        {"form": form, "mode": "add"},
    )


@login_required
def paiement_edit(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    paiement = get_object_or_404(Paiement, pk=pk)

    if request.method == "POST":
        form = PaiementForm(request.POST, instance=paiement)
        if form.is_valid():
            form.save()
            return redirect("paiement_list")
    else:
        form = PaiementForm(instance=paiement)

    return render(
        request,
        "cagnotte/paiement_form.html",
        {"form": form, "mode": "edit", "paiement": paiement},
    )


@login_required
def paiement_delete(request, pk):
    if not _verifier_balance_ou_admin(request.user):
        return HttpResponseForbidden("Accès réservé aux balances / admins.")

    paiement = get_object_or_404(Paiement, pk=pk)
    if request.method == "POST":
        paiement.delete()
        return redirect("paiement_list")

    return render(
        request,
        "cagnotte/paiement_delete_confirm.html",
        {"paiement": paiement},
    )
