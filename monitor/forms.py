from django import forms

from .models import MonitoredSite


class MonitoredSiteForm(forms.ModelForm):
    class Meta:
        model = MonitoredSite
        fields = [
            "url",
            "check_interval",
            "expected_status",
            "fail_threshold",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Meselem: Esasy sahypa"}),
            "url": forms.URLInput(attrs={"placeholder": "https://example.com"}),
            "check_interval": forms.NumberInput(attrs={"min": 10, "step": 10}),
            "expected_status": forms.NumberInput(attrs={"min": 100, "max": 599}),
            "fail_threshold": forms.NumberInput(attrs={"min": 1, "max": 10}),
        }
