from django.db import models
from django.contrib.auth.models import User


class Salon(models.Model):
    TYPES = [
        ("Femmes", "Femmes"),
        ("Hommes", "Hommes"),
        ("Mixte", "Mixte"),
        ("Enfants", "Enfants"),
    ]

    nom = models.CharField(max_length=100)
    ile = models.CharField(max_length=50)
    ville = models.CharField(max_length=100)
    quartier = models.CharField(max_length=100, blank=True)
    type_salon = models.CharField(max_length=20, choices=TYPES, default="Mixte")
    description = models.TextField(blank=True)

    telephone = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)
    whatsapp_actif = models.BooleanField(default=False, help_text="Autoriser le contact direct par WhatsApp")
    email = models.EmailField(blank=True)
    lien_position = models.URLField(blank=True, help_text="Lien Google Maps ou partage de position WhatsApp")

    horaire_ouverture = models.CharField(max_length=20, blank=True, help_text="Ex : 08:00")
    horaire_fermeture = models.CharField(max_length=20, blank=True, help_text="Ex : 18:00")

    logo = models.ImageField(upload_to="logos/", blank=True, null=True)
    disponible = models.BooleanField(default=True)
    proprietaire = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="salons")

    def __str__(self):
        return self.nom


class Service(models.Model):
    salon = models.ForeignKey(Salon, related_name="services", on_delete=models.CASCADE)
    nom = models.CharField(max_length=100)
    prix = models.PositiveIntegerField(help_text="Prix en Francs comoriens (KMF)")
    prix_promo = models.PositiveIntegerField(null=True, blank=True, help_text="Prix promo (barre l'ancien prix)")

    def __str__(self):
        return f"{self.nom} — {self.prix} KMF"


class RendezVous(models.Model):
    STATUTS = [
        ("en_attente", "En attente"),
        ("confirme", "Confirmé"),
        ("annule", "Annulé"),
    ]

    salon = models.ForeignKey(Salon, related_name="rendez_vous", on_delete=models.CASCADE)
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL)
    coiffeur = models.ForeignKey("Coiffeur", null=True, blank=True, on_delete=models.SET_NULL)
    nom_client = models.CharField(max_length=100)
    telephone_client = models.CharField(max_length=30)
    date = models.DateField()
    heure = models.CharField(max_length=20)
    message = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default="en_attente")
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom_client} — {self.salon.nom} ({self.date})"


class Profil(models.Model):
    ROLES = [
        ("client", "Client"),
        ("salon", "Salon"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profil")
    role = models.CharField(max_length=10, choices=ROLES, default="client")
    prenom = models.CharField(max_length=100, blank=True)
    nom = models.CharField(max_length=100, blank=True)
    telephone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Publication(models.Model):
    salon = models.ForeignKey(Salon, related_name="publications", on_delete=models.CASCADE)
    contenu = models.TextField(blank=True)
    photo = models.ImageField(upload_to="publications/", blank=True, null=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.salon.nom} — {self.cree_le:%d/%m/%Y}"


class Avis(models.Model):
    salon = models.ForeignKey(Salon, related_name="avis", on_delete=models.CASCADE)
    auteur = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    nom_affiche = models.CharField(max_length=100, default="Anonyme")
    anonyme = models.BooleanField(default=False)
    note = models.PositiveSmallIntegerField(default=5)
    commentaire = models.TextField(blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom_affiche} - {self.salon.nom} ({self.note}/5)"


class Message(models.Model):
    salon = models.ForeignKey(Salon, related_name="messages", on_delete=models.CASCADE)
    nom_client = models.CharField(max_length=100)
    telephone_client = models.CharField(max_length=30, blank=True)
    contenu = models.TextField()
    lu = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom_client} -> {self.salon.nom}"


class Coiffeur(models.Model):
    salon = models.ForeignKey(Salon, related_name="coiffeurs", on_delete=models.CASCADE)
    nom = models.CharField(max_length=100)
    specialite = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to="coiffeurs/", blank=True, null=True)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nom} ({self.salon.nom})"


class Indisponibilite(models.Model):
    coiffeur = models.ForeignKey(Coiffeur, related_name="jours_off", on_delete=models.CASCADE)
    date = models.DateField()
    motif = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"{self.coiffeur.nom} indisponible le {self.date}"


class Configuration(models.Model):
    THEMES = [
        ("", "Aucun"),
        ("noel", "Noel"),
        ("halloween", "Halloween"),
        ("independance", "Fete de l'independance"),
    ]
    theme = models.CharField(max_length=20, choices=THEMES, blank=True, default="",
                             help_text="Theme de fete affiche sur le site")

    class Meta:
        verbose_name = "Configuration du site"
        verbose_name_plural = "Configuration du site"

    def __str__(self):
        return "Configuration du site"
