from django.db import migrations, models


def corporate_to_group(apps, schema_editor):
    """Corporate travel is no longer offered. Keep any existing packages visible as group tours."""
    Package = apps.get_model("packages", "Package")
    Package.objects.filter(category="corporate").update(category="group")


class Migration(migrations.Migration):

    dependencies = [
        ("packages", "0006_catalogue_fields"),
    ]

    operations = [
        migrations.RunPython(corporate_to_group, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="package",
            name="category",
            field=models.CharField(
                choices=[("holiday", "General holiday"), ("honeymoon", "Honeymoon"), ("family", "Family"),
                         ("group", "Group tour"), ("custom", "Customised itinerary")],
                default="holiday", help_text="Trip type", max_length=20),
        ),
    ]
