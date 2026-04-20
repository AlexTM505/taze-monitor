from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="MonitoredSite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, verbose_name="Sahypa ady")),
                ("url", models.URLField(verbose_name="URL")),
                ("check_interval", models.PositiveIntegerField(default=60, verbose_name="Barlag aralygy (sekunt)")),
                ("is_active", models.BooleanField(default=True, verbose_name="Aktiw")),
                ("expected_status", models.PositiveIntegerField(default=200, verbose_name="Garaşylýan HTTP status")),
                ("fail_threshold", models.PositiveIntegerField(default=3, verbose_name="Alert üçin fail sany")),
                ("last_checked_at", models.DateTimeField(blank=True, null=True, verbose_name="Soňky barlag")),
                ("last_status", models.CharField(blank=True, default="UNKNOWN", max_length=10, verbose_name="Soňky ýagdaý")),
                ("last_status_code", models.PositiveIntegerField(blank=True, null=True, verbose_name="Soňky HTTP status")),
                ("last_response_time", models.FloatField(blank=True, null=True, verbose_name="Soňky jogap wagty")),
                ("consecutive_failures", models.PositiveIntegerField(default=0, verbose_name="Yzygiderli fail")),
                ("is_alerting", models.BooleanField(default=False, verbose_name="Alert ýagdaýy")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Monitor edilýän sahypa",
                "verbose_name_plural": "Monitor edilýän sahypalar",
                "ordering": ["name"],
            },
        ),
        migrations.CreateModel(
            name="CheckLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("checked_at", models.DateTimeField(auto_now_add=True, verbose_name="Barlanan wagt")),
                ("is_up", models.BooleanField(default=False, verbose_name="UP ýagdaýy")),
                ("status_label", models.CharField(max_length=10, verbose_name="Status ýazgysy")),
                ("status_code", models.PositiveIntegerField(blank=True, null=True, verbose_name="HTTP status")),
                ("response_time", models.FloatField(blank=True, null=True, verbose_name="Jogap wagty")),
                ("error_message", models.CharField(blank=True, max_length=255, verbose_name="Ýalňyşlyk")),
                (
                    "site",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="logs",
                        to="monitor.monitoredsite",
                        verbose_name="Sahypa",
                    ),
                ),
            ],
            options={
                "verbose_name": "Barlag logy",
                "verbose_name_plural": "Barlag loglary",
                "ordering": ["-checked_at"],
            },
        ),
    ]
