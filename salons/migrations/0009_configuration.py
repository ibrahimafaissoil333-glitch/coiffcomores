from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("salons", "0008_coiffeurs"),
    ]

    operations = [
        migrations.CreateModel(
            name="Configuration",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("theme", models.CharField(blank=True, choices=[("", "Aucun"), ("noel", "Noel"), ("halloween", "Halloween"), ("independance", "Fete de l'independance")], default="", help_text="Theme de fete affiche sur le site", max_length=20)),
            ],
            options={"verbose_name": "Configuration du site", "verbose_name_plural": "Configuration du site"},
        ),
    ]
