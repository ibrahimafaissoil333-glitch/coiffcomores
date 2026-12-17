from datetime import date as date_cls
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Avg
from .models import Salon, Service, RendezVous, Profil, Publication, Avis, Message, Coiffeur, Indisponibilite, Configuration

ILES = ["Ngazidja", "Ndzuwani", "Mwali", "Maoré"]
TYPES = ["Femmes", "Hommes", "Mixte", "Enfants"]


# ---------- Public ----------

def liste_salons(request):
    ile = request.GET.get("ile", "")
    type_salon = request.GET.get("type", "")
    q = request.GET.get("q", "").strip()

    salons = Salon.objects.all()
    if ile:
        salons = salons.filter(ile=ile)
    if type_salon:
        salons = salons.filter(type_salon=type_salon)
    if q:
        salons = salons.filter(
            Q(nom__icontains=q) | Q(ville__icontains=q) | Q(quartier__icontains=q)
        )

    config = Configuration.objects.first()
    themes_map = {
        "noel": ("🎄", "Joyeuses fetes"),
        "halloween": ("🎃", "Halloween"),
        "independance": ("🇰🇲", "Fete de l'independance"),
    }
    theme, theme_nom = themes_map.get(config.theme if config else "", ("", ""))

    return render(request, "salons/liste.html", {
        "salons": salons, "iles": ILES, "ile_active": ile,
        "types": TYPES, "type_active": type_salon, "q": q,
        "theme": theme, "theme_nom": theme_nom,
    })


def detail_salon(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id)
    avis = salon.avis.all()
    agg = avis.aggregate(moy=Avg("note"))
    moyenne = round(agg["moy"], 1) if agg["moy"] else None
    moyenne_arrondie = int(round(agg["moy"])) if agg["moy"] else 0
    return render(request, "salons/detail.html", {
        "salon": salon, "avis": avis, "moyenne": moyenne,
        "moyenne_arrondie": moyenne_arrondie, "nb_avis": avis.count(),
    })


def ajouter_avis(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id)
    if request.method == "POST":
        note = request.POST.get("note", "5")
        note = int(note) if note.isdigit() and 1 <= int(note) <= 5 else 5
        anonyme = bool(request.POST.get("anonyme"))
        commentaire = request.POST.get("commentaire", "").strip()
        if request.user.is_authenticated and not anonyme:
            auteur = request.user
            nom = (request.user.get_full_name() or "").strip() or request.user.username
            est_anonyme = False
        else:
            auteur = None
            nom = "Anonyme"
            est_anonyme = True
        Avis.objects.create(salon=salon, auteur=auteur, nom_affiche=nom,
                            anonyme=est_anonyme, note=note, commentaire=commentaire)
    return redirect("detail_salon", salon_id=salon.id)


def reserver(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id)
    if request.method == "POST":
        rdv = RendezVous.objects.create(
            salon=salon,
            service_id=request.POST.get("service") or None,
            coiffeur_id=request.POST.get("coiffeur") or None,
            nom_client=request.POST.get("nom_client", "").strip(),
            telephone_client=request.POST.get("telephone_client", "").strip(),
            date=request.POST.get("date"),
            heure=request.POST.get("heure", "").strip(),
            message=request.POST.get("message", "").strip(),
        )
        return redirect("reservation_ok", rdv_id=rdv.id)

    nom_defaut = request.user.username if request.user.is_authenticated else ""
    tel_defaut = ""
    if request.user.is_authenticated and hasattr(request.user, "profil"):
        tel_defaut = request.user.profil.telephone

    return render(request, "salons/reserver.html", {
        "salon": salon, "today": date_cls.today().isoformat(),
        "nom_defaut": nom_defaut, "tel_defaut": tel_defaut,
    })


def reservation_ok(request, rdv_id):
    rdv = get_object_or_404(RendezVous, id=rdv_id)
    return render(request, "salons/reservation_ok.html", {"rdv": rdv})


# ---------- Comptes ----------

def inscription(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        role = request.POST.get("role", "client")
        prenom = request.POST.get("prenom", "").strip()
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        telephone = request.POST.get("telephone", "").strip()

        donnees = {"prenom": prenom, "nom": nom, "email": email,
                   "telephone": telephone, "username": username, "role": role}

        def erreur(msg):
            d = dict(donnees)
            d["erreur"] = msg
            return render(request, "salons/inscription.html", d)

        if not username or not password:
            return erreur("Nom d'utilisateur et mot de passe obligatoires.")
        if User.objects.filter(username=username).exists():
            return erreur("Ce nom d'utilisateur existe deja.")
        if not email:
            return erreur("L'adresse email est obligatoire.")
        if not telephone:
            return erreur("Le numero de telephone est obligatoire.")
        if email and User.objects.filter(email__iexact=email).exists():
            return erreur("Cet email est deja utilise par un autre compte.")
        if telephone and Profil.objects.filter(telephone=telephone).exists():
            return erreur("Ce numero de telephone est deja utilise par un autre compte.")

        user = User.objects.create_user(
            username=username, password=password, email=email,
            first_name=prenom, last_name=nom,
        )
        Profil.objects.create(
            user=user, role=role, prenom=prenom, nom=nom,
            telephone=telephone,
        )
        login(request, user)
        if role == "salon":
            return redirect("mon_espace")
        return redirect("liste_salons")

    return render(request, "salons/inscription.html", {})

def connexion(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("liste_salons")
        return render(request, "salons/connexion.html",
                      {"erreur": "Nom d'utilisateur ou mot de passe incorrect."})

    return render(request, "salons/connexion.html", {})


def deconnexion(request):
    logout(request)
    return redirect("liste_salons")


# ---------- Espace salon (propriétaire) ----------

@login_required
def mon_espace(request):
    salons = Salon.objects.filter(proprietaire=request.user)
    return render(request, "salons/espace.html", {"salons": salons})


@login_required
def creer_salon(request):
    if request.method == "POST":
        salon = Salon.objects.create(
            proprietaire=request.user,
            nom=request.POST.get("nom", "").strip(),
            ile=request.POST.get("ile", "").strip(),
            ville=request.POST.get("ville", "").strip(),
            quartier=request.POST.get("quartier", "").strip(),
            type_salon=request.POST.get("type_salon", "Mixte"),
            description=request.POST.get("description", "").strip(),
            telephone=request.POST.get("telephone", "").strip(),
            whatsapp=request.POST.get("whatsapp", "").strip(),
            whatsapp_actif=bool(request.POST.get("whatsapp_actif")),
            email=request.POST.get("email", "").strip(),
            lien_position=request.POST.get("lien_position", "").strip(),
            horaire_ouverture=request.POST.get("horaire_ouverture", "").strip(),
            horaire_fermeture=request.POST.get("horaire_fermeture", "").strip(),
            logo=request.FILES.get("logo"),
            disponible=bool(request.POST.get("disponible")),
        )
        return redirect("gerer_services", salon_id=salon.id)
    return render(request, "salons/salon_form.html",
                  {"salon": None, "iles": ILES, "types": TYPES})


@login_required
def modifier_salon(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    if request.method == "POST":
        salon.nom = request.POST.get("nom", "").strip()
        salon.ile = request.POST.get("ile", "").strip()
        salon.ville = request.POST.get("ville", "").strip()
        salon.quartier = request.POST.get("quartier", "").strip()
        salon.type_salon = request.POST.get("type_salon", "Mixte")
        salon.description = request.POST.get("description", "").strip()
        salon.telephone = request.POST.get("telephone", "").strip()
        salon.whatsapp = request.POST.get("whatsapp", "").strip()
        salon.whatsapp_actif = bool(request.POST.get("whatsapp_actif"))
        salon.email = request.POST.get("email", "").strip()
        salon.lien_position = request.POST.get("lien_position", "").strip()
        salon.horaire_ouverture = request.POST.get("horaire_ouverture", "").strip()
        salon.horaire_fermeture = request.POST.get("horaire_fermeture", "").strip()
        salon.disponible = bool(request.POST.get("disponible"))
        logo = request.FILES.get("logo")
        if logo:
            salon.logo = logo
        salon.save()
        return redirect("mon_espace")
    return render(request, "salons/salon_form.html",
                  {"salon": salon, "iles": ILES, "types": TYPES})


@login_required
def gerer_services(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        prix = request.POST.get("prix", "").strip()
        prix_promo = request.POST.get("prix_promo", "").strip()
        if nom and prix.isdigit():
            Service.objects.create(
                salon=salon, nom=nom, prix=int(prix),
                prix_promo=int(prix_promo) if prix_promo.isdigit() else None,
            )
        return redirect("gerer_services", salon_id=salon.id)
    return render(request, "salons/salon_services.html", {"salon": salon})


@login_required
def supprimer_service(request, service_id):
    service = get_object_or_404(Service, id=service_id, salon__proprietaire=request.user)
    salon_id = service.salon.id
    service.delete()
    return redirect("gerer_services", salon_id=salon_id)


@login_required
def salon_rdv(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    if request.method == "POST":
        rdv = get_object_or_404(RendezVous, id=request.POST.get("rdv_id"), salon=salon)
        nouveau = request.POST.get("statut")
        if nouveau in dict(RendezVous.STATUTS):
            rdv.statut = nouveau
            rdv.save()
        return redirect("salon_rdv", salon_id=salon.id)
    return render(request, "salons/salon_rdv.html",
                  {"salon": salon, "rdvs": salon.rendez_vous.all()})


# ---------- Publications (fil d'actualité) ----------

def publications(request):
    pubs = Publication.objects.select_related("salon").all()
    return render(request, "salons/publications.html", {"pubs": pubs})


@login_required
def gerer_publications(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    if request.method == "POST":
        contenu = request.POST.get("contenu", "").strip()
        photo = request.FILES.get("photo")
        if contenu or photo:
            Publication.objects.create(salon=salon, contenu=contenu, photo=photo)
        return redirect("gerer_publications", salon_id=salon.id)
    return render(request, "salons/salon_publications.html", {"salon": salon})


@login_required
def supprimer_publication(request, pub_id):
    pub = get_object_or_404(Publication, id=pub_id, salon__proprietaire=request.user)
    salon_id = pub.salon.id
    pub.delete()
    return redirect("gerer_publications", salon_id=salon_id)


# ---------- Paramètres ----------

@login_required
def parametres(request):
    return render(request, "salons/parametres.html", {})


@login_required
def changer_mot_de_passe(request):
    if request.method == "POST":
        ancien = request.POST.get("ancien", "")
        nouveau = request.POST.get("nouveau", "")
        confirme = request.POST.get("confirme", "")
        if not request.user.check_password(ancien):
            return render(request, "salons/changer_mdp.html",
                          {"erreur": "Ancien mot de passe incorrect."})
        if len(nouveau) < 4:
            return render(request, "salons/changer_mdp.html",
                          {"erreur": "Le nouveau mot de passe est trop court (4 caractères minimum)."})
        if nouveau != confirme:
            return render(request, "salons/changer_mdp.html",
                          {"erreur": "Les deux mots de passe ne correspondent pas."})
        request.user.set_password(nouveau)
        request.user.save()
        update_session_auth_hash(request, request.user)
        return render(request, "salons/changer_mdp.html",
                      {"succes": "Votre mot de passe a bien été modifié."})
    return render(request, "salons/changer_mdp.html", {})


# ---------- Messagerie interne ----------

def envoyer_message(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id)
    if request.method == "POST":
        nom = request.POST.get("nom_client", "").strip()
        tel = request.POST.get("telephone_client", "").strip()
        contenu = request.POST.get("contenu", "").strip()
        if nom and tel and contenu:
            Message.objects.create(salon=salon, nom_client=nom, telephone_client=tel, contenu=contenu)
            return render(request, "salons/message_ok.html", {"salon": salon})
    nom_defaut = request.user.username if request.user.is_authenticated else ""
    return render(request, "salons/message.html", {"salon": salon, "nom_defaut": nom_defaut})


@login_required
def messages_salon(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    liste = salon.messages.all()
    salon.messages.filter(lu=False).update(lu=True)
    return render(request, "salons/salon_messages.html", {"salon": salon, "liste_messages": liste})


# ---------- Coiffeurs & disponibilités ----------

@login_required
def gerer_coiffeurs(request, salon_id):
    salon = get_object_or_404(Salon, id=salon_id, proprietaire=request.user)
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        specialite = request.POST.get("specialite", "").strip()
        photo = request.FILES.get("photo")
        if nom:
            Coiffeur.objects.create(salon=salon, nom=nom, specialite=specialite, photo=photo)
        return redirect("gerer_coiffeurs", salon_id=salon.id)
    return render(request, "salons/salon_coiffeurs.html", {"salon": salon})


@login_required
def supprimer_coiffeur(request, coiffeur_id):
    c = get_object_or_404(Coiffeur, id=coiffeur_id, salon__proprietaire=request.user)
    sid = c.salon.id
    c.delete()
    return redirect("gerer_coiffeurs", salon_id=sid)


@login_required
def basculer_coiffeur(request, coiffeur_id):
    c = get_object_or_404(Coiffeur, id=coiffeur_id, salon__proprietaire=request.user)
    c.disponible = not c.disponible
    c.save()
    return redirect("gerer_coiffeurs", salon_id=c.salon.id)


@login_required
def ajouter_indispo(request, coiffeur_id):
    c = get_object_or_404(Coiffeur, id=coiffeur_id, salon__proprietaire=request.user)
    if request.method == "POST":
        date = request.POST.get("date")
        motif = request.POST.get("motif", "").strip()
        if date:
            Indisponibilite.objects.create(coiffeur=c, date=date, motif=motif)
    return redirect("gerer_coiffeurs", salon_id=c.salon.id)


@login_required
def supprimer_indispo(request, indispo_id):
    ind = get_object_or_404(Indisponibilite, id=indispo_id, coiffeur__salon__proprietaire=request.user)
    sid = ind.coiffeur.salon.id
    ind.delete()
    return redirect("gerer_coiffeurs", salon_id=sid)


def mot_de_passe_oublie(request):
    envoye = False
    if request.method == "POST":
        envoye = True
    return render(request, "salons/mdp_oublie.html", {"envoye": envoye})


def centre_aide(request):
    return render(request, "salons/aide.html", {})
