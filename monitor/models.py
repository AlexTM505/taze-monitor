from urllib.parse import urlparse

from django.db import models
from django.utils import timezone


class MonitoredSite(models.Model):
    name = models.CharField("Sahypa ady", max_length=120)
    url = models.URLField("URL")
    check_interval = models.PositiveIntegerField("Barlag aralygy (sekunt)", default=60)
    is_active = models.BooleanField("Aktiw", default=True)
    expected_status = models.PositiveIntegerField("Garaşylýan HTTP status", default=200)
    fail_threshold = models.PositiveIntegerField("Alert üçin fail sany", default=3)
    last_checked_at = models.DateTimeField("Soňky barlag", blank=True, null=True)
    last_status = models.CharField("Soňky ýagdaý", max_length=10, blank=True, default="UNKNOWN")
    last_status_code = models.PositiveIntegerField("Soňky HTTP status", blank=True, null=True)
    last_response_time = models.FloatField("Soňky jogap wagty", blank=True, null=True)
    consecutive_failures = models.PositiveIntegerField("Yzygiderli fail", default=0)
    is_alerting = models.BooleanField("Alert ýagdaýy", default=False)
    ssl_issuer = models.CharField("SSL beriji", max_length=255, blank=True)
    ssl_subject = models.CharField("SSL subýekti", max_length=255, blank=True)
    ssl_issued_at = models.DateTimeField("SSL alnan wagty", blank=True, null=True)
    ssl_expires_at = models.DateTimeField("SSL gutarýan wagty", blank=True, null=True)
    domain_name = models.CharField("Domain ady", max_length=255, blank=True)
    domain_ip = models.CharField("IP salgysy", max_length=120, blank=True)
    domain_port = models.PositiveIntegerField("Port", blank=True, null=True)
    domain_path = models.CharField("Path", max_length=255, blank=True)
    domain_nameservers = models.CharField("Nameserverler", max_length=500, blank=True)
    http_status_code = models.PositiveIntegerField("HTTP status", blank=True, null=True)
    https_status_code = models.PositiveIntegerField("HTTPS status", blank=True, null=True)
    http_www_status_code = models.PositiveIntegerField("HTTP WWW status", blank=True, null=True)
    https_www_status_code = models.PositiveIntegerField("HTTPS WWW status", blank=True, null=True)
    redirect_url = models.URLField("Soňky redirect URL", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Monitor edilýän sahypa"
        verbose_name_plural = "Monitor edilýän sahypalar"

    def __str__(self):
        return f"{self.name} ({self.url})"

    def save(self, *args, **kwargs):
        if not self.name:
            parsed = urlparse(self.url)
            self.name = parsed.netloc or self.url
        super().save(*args, **kwargs)

    @property
    def next_check_at(self):
        if not self.last_checked_at:
            return timezone.now()
        return self.last_checked_at + timezone.timedelta(seconds=self.check_interval)

    @property
    def has_ssl(self):
        return self.url.startswith("https://")

    @property
    def parsed_url(self):
        return urlparse(self.url)

    @property
    def ssl_expires_soon(self):
        if not self.ssl_expires_at:
            return False
        return self.ssl_expires_at <= timezone.now() + timezone.timedelta(days=30)


class CheckLog(models.Model):
    site = models.ForeignKey(
        MonitoredSite,
        on_delete=models.CASCADE,
        related_name="logs",
        verbose_name="Sahypa",
    )
    checked_at = models.DateTimeField("Barlanan wagt", auto_now_add=True)
    is_up = models.BooleanField("UP ýagdaýy", default=False)
    status_label = models.CharField("Status ýazgysy", max_length=10)
    status_code = models.PositiveIntegerField("HTTP status", blank=True, null=True)
    response_time = models.FloatField("Jogap wagty", blank=True, null=True)
    error_message = models.CharField("Ýalňyşlyk", max_length=255, blank=True)

    class Meta:
        ordering = ["-checked_at"]
        verbose_name = "Barlag logy"
        verbose_name_plural = "Barlag loglary"

    def __str__(self):
        return f"{self.site.name} - {self.status_label} - {self.checked_at:%Y-%m-%d %H:%M:%S}"
