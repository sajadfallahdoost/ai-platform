from django.contrib import admin

from .models import AuditLog, SupportMessage, SupportTicket


class SupportMessageInline(admin.TabularInline):
    model = SupportMessage
    extra = 1
    readonly_fields = ("created_at",)
    autocomplete_fields = ("sender_user",)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "status", "created_at", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("subject", "user__email")
    autocomplete_fields = ("user",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [SupportMessageInline]


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ("ticket", "sender_kind", "sender_user", "created_at")
    list_filter = ("sender_kind", "created_at")
    search_fields = ("ticket__subject", "sender_user__email", "body")
    autocomplete_fields = ("ticket", "sender_user")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "actor_kind",
        "user",
        "organization",
        "action",
        "target_type",
        "target_id",
        "created_at",
    )
    list_filter = ("actor_kind", "created_at")
    search_fields = ("user__email", "organization__name", "action", "target_type")
    autocomplete_fields = ("user", "organization")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

