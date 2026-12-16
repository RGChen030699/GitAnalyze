"""Maintainer-only admin (docs/plans/admin-auth.md). Visitors never sign in; the team does."""

from django.conf import settings
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.urls import URLPattern, path, reverse
from django.utils.html import format_html
from django.views.decorators.http import require_POST

from repositories.full_refresh import start_full_refresh
from repositories.models import Repository

EDITABLE_FIELDS: set[str] = set()  # AUTH5: everything here comes from GitHub

admin.site.site_header = "GitAnalyze admin"
admin.site.site_title = "GitAnalyze admin"
admin.site.index_title = "Maintainer tools"
admin.site.site_url = f"{settings.FRONTEND_ORIGIN}/"  # "View site" opens the dashboard


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):  # type: ignore[type-arg]  # generic only in stubs
    list_display = ("full_name", "status", "stargazers_count", "language", "archived", "fetched_at")
    list_filter = ("status", "archived", "language")
    search_fields = ("full_name", "description")
    ordering = ("-stargazers_count",)
    actions = ("queue_ai_rescan", "queue_health_refetch")

    def get_readonly_fields(self, request: HttpRequest, obj: Repository | None = None) -> list[str]:
        return [f.name for f in Repository._meta.fields if f.name not in EDITABLE_FIELDS]

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False  # AUTH5: the daily job and lookups add repositories

    @admin.action(description="Queue AI rescan")
    def queue_ai_rescan(self, request: HttpRequest, queryset: QuerySet[Repository]) -> None:
        count = queryset.update(ai_fetched_at=None)
        self.message_user(request, f"{count} queued for the next AI scan.")

    @admin.action(description="Refetch health on next open")
    def queue_health_refetch(self, request: HttpRequest, queryset: QuerySet[Repository]) -> None:
        count = queryset.update(health_fetched_at=None)
        self.message_user(request, f"{count} will refetch health on the next report open.")

    def get_urls(self) -> list[URLPattern]:
        refresh = path(
            "full-refresh/",
            self.admin_site.admin_view(require_POST(self.full_refresh_view)),
            name="repositories_repository_full_refresh",
        )
        return [refresh, *super().get_urls()]

    def full_refresh_view(self, request: HttpRequest) -> HttpResponse:
        if not self.has_change_permission(request):
            raise PermissionDenied
        outcome = start_full_refresh()
        text = outcome.message
        if outcome.link:
            text = format_html('{} <a href="{}">Follow it on GitHub</a>', text, outcome.link)
        level = messages.SUCCESS if outcome.started else messages.WARNING
        self.message_user(request, text, level)
        return HttpResponseRedirect(reverse("admin:repositories_repository_changelist"))
