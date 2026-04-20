from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("monitor", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="monitoredsite",
            name="ssl_expires_at",
            field=models.DateTimeField(blank=True, null=True, verbose_name="SSL gutarýan wagty"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="ssl_issued_at",
            field=models.DateTimeField(blank=True, null=True, verbose_name="SSL alnan wagty"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="ssl_issuer",
            field=models.CharField(blank=True, max_length=255, verbose_name="SSL beriji"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="ssl_subject",
            field=models.CharField(blank=True, max_length=255, verbose_name="SSL subýekti"),
        ),
    ]
