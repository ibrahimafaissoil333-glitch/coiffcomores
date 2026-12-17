import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("salons", "0007_publication_photo_salon_whatsapp_actif_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="salon",
            name="logo",
            field=models.ImageField(blank=True, null=True, upload_to="logos/"),
        ),
        migrations.AddField(
            model_name="service",
            name="prix_promo",
            field=models.PositiveIntegerField(blank=True, help_text="Prix promo (barre l'ancien prix)", null=True),
        ),
        migrations.CreateModel(
            name="Coiffeur",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=100)),
                ("specialite", models.CharField(blank=True, max_length=100)),
                ("photo", models.ImageField(blank=True, null=True, upload_to="coiffeurs/")),
                ("disponible", models.BooleanField(default=True)),
                ("salon", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="coiffeurs", to="salons.salon")),
            ],
        ),
        migrations.AddField(
            model_name="rendezvous",
            name="coiffeur",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="salons.coiffeur"),
        ),
        migrations.CreateModel(
            name="Indisponibilite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField()),
                ("motif", models.CharField(blank=True, max_length=100)),
                ("coiffeur", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="jours_off", to="salons.coiffeur")),
            ],
            options={"ordering": ["date"]},
        ),
    ]
