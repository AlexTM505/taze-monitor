from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("monitor", "0003_monitoredsite_protocol_domain_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="monitoredsite",
            name="domain_nameservers",
            field=models.CharField(blank=True, max_length=500, verbose_name="Nameserverler"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="http_www_status_code",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="HTTP WWW status"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="https_www_status_code",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="HTTPS WWW status"),
        ),
        migrations.AddField(
            model_name="monitoredsite",
            name="redirect_url",
            field=models.URLField(blank=True, verbose_name="Soňky redirect URL"),
        ),
    ]
