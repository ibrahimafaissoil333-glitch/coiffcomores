# ✂️ Coiff'Comores

**Coiff'Comores** est une application web qui met en relation les salons de coiffure des Comores (Ngazidja, Ndzuwani, Mwali) et de Mayotte (Maoré) avec leurs clients. Les clients trouvent un salon, consultent les services, les coiffeurs et les tarifs, et réservent un rendez-vous — **le tout directement dans l'application**.

> Développé avec **Python** et **Django**.

---

## ✨ Fonctionnalités

### Côté client
- 🔍 **Recherche** par nom, ville ou quartier
- 🏝️ **Filtres** par île et par type de salon (Femmes, Hommes, Mixte, Enfants)
- 📄 **Fiche salon** : description, horaires, services & tarifs (avec **prix barrés** en promo), localisation
- 👥 **Coiffeurs** : photo, spécialité, disponibilité et jours d'absence
- 📅 **Réservation de rendez-vous** en ligne (choix du service, du coiffeur et de la date)
- 💬 **Messagerie interne** (les coordonnées du salon restent privées : tout passe par l'app)
- ⭐ **Avis & notes** en étoiles (avec option anonyme)
- 📣 **Fil d'actualités** des salons (promotions, photos, nouveautés)
- 👤 **Compte client** (email et téléphone uniques)

### Côté salon (espace propriétaire)
- 🏪 **Création et modification** de son salon (+ logo)
- 💶 **Gestion des services & tarifs** (avec prix promo)
- 👥 **Gestion des coiffeurs** (photos, disponibilités, jours d'absence)
- 📅 **Suivi des rendez-vous** (confirmer / annuler)
- 💬 **Boîte de réception** des messages clients
- 📣 **Publication d'actualités** avec photos

### Confort & finitions
- 🌙 **Mode sombre** automatique (suit le réglage de l'appareil)
- 📱 **Responsive** (téléphone, tablette, ordinateur)
- 🍪 Bandeau **cookies** (accepter / refuser)
- ❓ **Centre d'aide** (FAQ)
- 🎉 **Thèmes de fêtes** (Noël, Halloween, Fête de l'indépendance) activables par l'administrateur
- 🔐 Authentification sécurisée (mots de passe chiffrés), changement de mot de passe

---

## 🛠️ Technologies

- **Python 3.14** · **Django**
- **PostgreSQL** (base de données)
- **HTML / CSS** (templates Django), **Pillow** (images)
- Système d'authentification intégré de Django

---

## 🚀 Lancer le projet en local

```bash
# 1. Cloner le dépôt
git clone https://github.com/<votre-compte>/coiffcomores.git
cd coiffcomores

# 2. Créer et activer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate

# 3. Installer les dépendances
pip install django psycopg2-binary python-dotenv pillow

# 4. Configurer PostgreSQL : copier .env.example en .env, y mettre vos
# identifiants, puis créer la base de données
createdb coiffcomores

# 5. Appliquer les migrations
python manage.py migrate

# 6. Créer un compte administrateur
python manage.py createsuperuser

# 7. Lancer le serveur
python manage.py runserver
```

Site : **http://127.0.0.1:8000/** · Administration : **http://127.0.0.1:8000/admin/**

---

## 📁 Structure du projet

```
coiffcomores/
├── config/            # Réglages du projet Django (settings, urls)
├── salons/            # Application principale
│   ├── models.py      # Salon, Service, RendezVous, Profil, Publication,
│   │                  # Avis, Message, Coiffeur, Indisponibilite, Configuration
│   ├── views.py       # Logique des pages
│   ├── admin.py       # Interface d'administration
│   ├── migrations/    # Historique de la base de données
│   └── templates/     # Pages HTML
├── manage.py
└── README.md
```

---

## 👤 Auteur

Projet réalisé par **Ibrahima Faissoil**.
