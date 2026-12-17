from django.contrib import admin
from .models import Salon, Service, RendezVous


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 3


@admin.register(Salon)
class SalonAdmin(admin.ModelAdmin):
    list_display = ("nom", "ile", "ville", "type_salon", "disponible")
    list_filter = ("ile", "type_salon", "disponible")
    search_fields = ("nom", "ville", "quartier")
    inlines = [ServiceInline]


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("nom", "salon", "prix")
    list_filter = ("salon",)
    search_fields = ("nom",)


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ("nom_client", "salon", "service", "date", "heure", "statut", "cree_le")
    list_filter = ("statut", "salon", "date")
    search_fields = ("nom_client", "telephone_client")
    list_editable = ("statut",)


from .models import Profil


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "telephone")
    list_filter = ("role",)


from .models import Publication


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ("salon", "cree_le")
    list_filter = ("salon",)
    search_fields = ("contenu",)


from .models import Avis


@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ("nom_affiche", "salon", "note", "cree_le")
    list_filter = ("note", "salon")
    search_fields = ("commentaire",)


from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("nom_client", "salon", "lu", "cree_le")
    list_filter = ("lu", "salon")
    search_fields = ("nom_client", "contenu")


from .models import Coiffeur, Indisponibilite


class IndispoInline(admin.TabularInline):
    model = Indisponibilite
    extra = 1


@admin.register(Coiffeur)
class CoiffeurAdmin(admin.ModelAdmin):
    list_display = ("nom", "salon", "specialite", "disponible")
    list_filter = ("salon", "disponible")
    inlines = [IndispoInline]


from .models import Configuration


@admin.register(Configuration)
class ConfigurationAdmin(admin.ModelAdmin):
    list_display = ("__str__", "theme")
