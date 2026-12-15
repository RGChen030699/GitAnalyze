from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("repositories", "0005_repository_ai")]

    operations = [
        migrations.AlterModelOptions(
            name="repository",
            options={"verbose_name_plural": "repositories"},
        ),
    ]
