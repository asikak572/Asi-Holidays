from django.db import migrations, models

NEW_ABOUT = "ASI Global Travel plans personal holidays and tours for individuals, couples, families and groups."


def clean_about(apps, schema_editor):
    SiteSettings = apps.get_model("content", "SiteSettings")
    for s in SiteSettings.objects.all():
        if "corporate" in (s.about_text or "").lower():
            s.about_text = NEW_ABOUT
            s.save(update_fields=["about_text"])


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0004_terms_only"),
    ]

    operations = [
        migrations.RunPython(clean_about, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="sitesettings",
            name="about_text",
            field=models.TextField(default="ASI Holidays (ASI Global Travel) plans holidays and tours for individuals, couples, families and groups."),
        ),
    ]
