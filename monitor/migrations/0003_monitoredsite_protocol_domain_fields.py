from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("monitor", "0002_monitoredsite_ssl_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="monitoredsite",
            name="domain_ip",
            field=models.CharField(blank=True, max_length=120, verbose_name="IP salgysy"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="domain_name",
            field=models.CharField(blank=True, max_length=255, verbose_name="Domain ady"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="domain_path",
            field=models.CharField(blank=True, max_length=255, verbose_name="Path"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="domain_port",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="Port"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="http_status_code",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="HTTP status"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="https_status_code",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="HTTPS status"),
        ),
    ]
