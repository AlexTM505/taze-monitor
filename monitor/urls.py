from django.urls import path

from .views import (
    DashboardView,
    SiteCreateView,
    SiteDeleteView,
    SiteDetailView,
    SiteUpdateView,
    refresh_all_sites,
    run_site_check,
    toggle_site_status,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("sites/add/", SiteCreateView.as_view(), name="site-add"),
    path("sites/<int:pk>/", SiteDetailView.as_view(), name="site-detail"),
    path("sites/<int:pk>/edit/", SiteUpdateView.as_view(), name="site-edit"),
    path("sites/<int:pk>/delete/", SiteDeleteView.as_view(), name="site-delete"),
    path("sites/<int:pk>/toggle/", toggle_site_status, name="site-toggle"),
    path("sites/<int:pk>/check/", run_site_check, name="site-check"),
    path("refresh-all/", refresh_all_sites, name="refresh-all"),
]
