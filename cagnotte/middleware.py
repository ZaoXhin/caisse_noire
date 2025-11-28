# cagnotte/middleware.py
from django.shortcuts import redirect
from django.urls import reverse


class ForcePasswordChangeMiddleware:
    """
    Si l'utilisateur est connecté et que must_change_password = True,
    on le force à rester sur la page de changement de mot de passe.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user

        # utilisateur connecté + flag actif
        if user.is_authenticated and getattr(user, "must_change_password", False):

            # URLs autorisées même si le mot de passe doit être changé
            allowed_urls = {
                reverse("first_password_change"),  # la vue de 1er changement
                reverse("logout"),                # pouvoir se déconnecter
            }

            path = request.path

            # On laisse passer :
            # - la page de changement de mot de passe
            # - la déconnexion
            # - les fichiers statiques
            # - l'admin (optionnel, au cas où)
            if (
                path not in allowed_urls
                and not path.startswith("/static/")
                and not path.startswith("/admin/")
            ):
                return redirect("first_password_change")

        return self.get_response(request)
