from django.test import TestCase
from django.urls import reverse

from .models import MonitoredSite


class DashboardTests(TestCase):
    def test_dashboard_loads(self):
        MonitoredSite.objects.create(name="Test", url="https://example.com")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MANA MONITORING")
        self.assertContains(response, "Sahypalar")

# Create your tests here.
