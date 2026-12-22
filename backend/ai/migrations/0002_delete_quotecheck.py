from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [("ai", "0001_initial")]

    operations = [
        migrations.DeleteModel(name="QuoteCheck"),
    ]
