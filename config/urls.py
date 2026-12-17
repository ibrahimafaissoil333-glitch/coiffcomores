from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from salons import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.liste_salons, name="liste_salons"),
    path("salon/<int:salon_id>/", views.detail_salon, name="detail_salon"),
    path("salon/<int:salon_id>/reserver/", views.reserver, name="reserver"),
    path("salon/<int:salon_id>/avis/", views.ajouter_avis, name="ajouter_avis"),
    path("salon/<int:salon_id>/message/", views.envoyer_message, name="envoyer_message"),
    path("reservation/<int:rdv_id>/ok/", views.reservation_ok, name="reservation_ok"),
    path("actualites/", views.publications, name="publications"),
    path("aide/", views.centre_aide, name="centre_aide"),

    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", views.connexion, name="connexion"),
    path("mot-de-passe-oublie/", views.mot_de_passe_oublie, name="mot_de_passe_oublie"),
    path("deconnexion/", views.deconnexion, name="deconnexion"),
    path("parametres/", views.parametres, name="parametres"),
    path("parametres/mot-de-passe/", views.changer_mot_de_passe, name="changer_mot_de_passe"),

    path("espace/", views.mon_espace, name="mon_espace"),
    path("espace/salon/nouveau/", views.creer_salon, name="creer_salon"),
    path("espace/salon/<int:salon_id>/modifier/", views.modifier_salon, name="modifier_salon"),
    path("espace/salon/<int:salon_id>/services/", views.gerer_services, name="gerer_services"),
    path("espace/service/<int:service_id>/supprimer/", views.supprimer_service, name="supprimer_service"),
    path("espace/salon/<int:salon_id>/rdv/", views.salon_rdv, name="salon_rdv"),
    path("espace/salon/<int:salon_id>/messages/", views.messages_salon, name="messages_salon"),
    path("espace/salon/<int:salon_id>/coiffeurs/", views.gerer_coiffeurs, name="gerer_coiffeurs"),
    path("espace/coiffeur/<int:coiffeur_id>/supprimer/", views.supprimer_coiffeur, name="supprimer_coiffeur"),
    path("espace/coiffeur/<int:coiffeur_id>/basculer/", views.basculer_coiffeur, name="basculer_coiffeur"),
    path("espace/coiffeur/<int:coiffeur_id>/indispo/", views.ajouter_indispo, name="ajouter_indispo"),
    path("espace/indispo/<int:indispo_id>/supprimer/", views.supprimer_indispo, name="supprimer_indispo"),
    path("espace/salon/<int:salon_id>/publications/", views.gerer_publications, name="gerer_publications"),
    path("espace/publication/<int:pub_id>/supprimer/", views.supprimer_publication, name="supprimer_publication"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
