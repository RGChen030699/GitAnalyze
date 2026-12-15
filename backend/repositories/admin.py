"""Maintainer-only admin (docs/plans/admin-auth.md). Visitors never sign in; the team does."""

from django.conf import settings
from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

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
