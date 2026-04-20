from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.timesince import timesince
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import MonitoredSiteForm
from .models import CheckLog, MonitoredSite
from .services import perform_check


class DashboardView(ListView):
    model = MonitoredSite
    template_name = "monitor/dashboard.html"
    context_object_name = "sites"

    def get_queryset(self):
        return MonitoredSite.objects.prefetch_related("logs")

    def _build_chart_data(self, logs):
        chart_logs = list(reversed(list(logs[:8])))
        if not chart_logs:
            return {"path": "", "points": [], "max_value": 0}

        response_values = [int((log.response_time or 0) * 1000) for log in chart_logs]
        max_value = max(response_values) if any(response_values) else 1000
        width = 520
        height = 220
        step_x = width / max(len(chart_logs) - 1, 1)
        points = []

        for index, log in enumerate(chart_logs):
            value = int((log.response_time or 0) * 1000)
            x = round(index * step_x, 2)
            y = round(height - ((value / max_value) * (height - 18)) if max_value else height, 2)
            points.append(
                {
                    "x": x,
                    "y": y,
                    "value": value,
                    "label": log.checked_at.strftime("%H:%M"),
                }
            )

        path = " ".join(
            f"{'M' if index == 0 else 'L'} {point['x']} {point['y']}" for index, point in enumerate(points)
        )
        return {"path": path, "points": points, "max_value": max_value}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sites = list(context["sites"])
        selected_site = None
        selected_id = self.request.GET.get("site")

        if selected_id:
            selected_site = next((site for site in sites if str(site.pk) == selected_id), None)

        site_stats = MonitoredSite.objects.aggregate(
            total=Count("id"),
            active=Count("id", filter=Q(is_active=True)),
            healthy=Count("id", filter=Q(last_status="UP")),
            down=Count("id", filter=Q(last_status="DOWN")),
            alerts=Count("id", filter=Q(is_alerting=True)),
        )
        context["site_stats"] = site_stats
        context["recent_logs"] = CheckLog.objects.select_related("site")[:10]
        context["avg_response"] = (
            CheckLog.objects.filter(response_time__isnull=False).aggregate(avg=Avg("response_time"))["avg"] or 0
        )
        context["selected_site"] = selected_site
        context["selected_logs"] = selected_site.logs.all()[:8] if selected_site else []
        context["selected_chart"] = self._build_chart_data(selected_site.logs.all()[:8]) if selected_site else {}
        context["selected_last_checked_human"] = (
            f"{timesince(selected_site.last_checked_at)} öň" if selected_site and selected_site.last_checked_at else "Heniz barlanmady"
        )
        return context


class SiteCreateView(CreateView):
    model = MonitoredSite
    form_class = MonitoredSiteForm
    template_name = "monitor/site_form.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        messages.success(self.request, "Täze sahypa üstünlikli goşuldy.")
        return super().form_valid(form)


class SiteUpdateView(UpdateView):
    model = MonitoredSite
    form_class = MonitoredSiteForm
    template_name = "monitor/site_form.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        messages.success(self.request, "Sahypa maglumatlary täzelendi.")
        return super().form_valid(form)


class SiteDeleteView(DeleteView):
    model = MonitoredSite
    template_name = "monitor/site_confirm_delete.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        messages.success(self.request, "Sahypa pozuldy.")
        return super().form_valid(form)


class SiteDetailView(DetailView):
    model = MonitoredSite
    template_name = "monitor/site_detail.html"
    context_object_name = "site"


def toggle_site_status(request, pk):
    site = get_object_or_404(MonitoredSite, pk=pk)
    site.is_active = not site.is_active
    site.save(update_fields=["is_active", "updated_at"])
    state = "aktiwleşdirildi" if site.is_active else "deaktiwleşdirildi"
    messages.info(request, f'"{site.name}" {state}.')
    return redirect("dashboard")


def run_site_check(request, pk):
    site = get_object_or_404(MonitoredSite, pk=pk)
    perform_check(site)
    messages.success(request, f'"{site.name}" üçin el bilen barlag edildi.')
    return HttpResponseRedirect(reverse("site-detail", args=[site.pk]))


def refresh_all_sites(request):
    selected_id = request.GET.get("site")
    refreshed_count = 0
    for site in MonitoredSite.objects.filter(is_active=True):
        perform_check(site)
        refreshed_count += 1

    messages.success(request, f"{refreshed_count} sahypa täzeden barlanyldy.")
    redirect_url = reverse("dashboard")
    if selected_id:
        redirect_url = f"{redirect_url}?site={selected_id}"
    return redirect(redirect_url)
