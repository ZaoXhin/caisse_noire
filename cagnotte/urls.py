from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.views.generic import TemplateView

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("classement/", views.classement_payeurs, name="classement_payeurs"),

    path("signup/", views.signup, name="signup"),

    path("login/", auth_views.LoginView.as_view(
        template_name="cagnotte/login.html"
    ), name="login"),

    path("logout/", views.logout_view, name="logout"),
    
    path("regles/", views.regles, name="regles"),
    path("regles/ajouter/", views.regle_add, name="regle_add"),
    path("regles/<int:pk>/modifier/", views.regle_edit, name="regle_edit"),
    path("regles/<int:pk>/supprimer/", views.regle_delete, name="regle_delete"),

    path("amendes/", views.amendes_list, name="amendes_list"),
    path("amendes/ajouter/", views.amende_add, name="amende_add"),
    path("amendes/<int:pk>/modifier/", views.amende_edit, name="amende_edit"),
    path("amendes/<int:pk>/supprimer/", views.amende_delete, name="amende_delete"),

    path("profil/", views.profile, name="profile"),

    path("setup-admin-super-secret-42/", views.first_setup_admin, name="first_setup_admin"),

    path("joueurs/", views.gestion_joueurs, name="gestion_joueurs"),

    path("service-worker.js", TemplateView.as_view(template_name="cagnotte/service-worker.js", content_type="application/javascript"), name="service_worker",),
]
