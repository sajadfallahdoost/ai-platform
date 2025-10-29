from django.contrib import admin

from .models import Attachment, Conversation, Message, ModerationEvent, UsageEvent


class MessageInline(admin.TabularInline):
    model = Message
    extra = 1
    fields = ("role", "model", "content", "created_at")
    readonly_fields = ("created_at",)
    autocomplete_fields = ("model", "user")


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user",
        "organization",
        "active_model",
        "is_archived",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_archived", "organization", "created_at")
    search_fields = ("title", "user__email", "organization__name")
    autocomplete_fields = ("user", "organization", "active_model")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        "conversation",
        "role",
        "user",
        "model",
        "token_in",
        "token_out",
        "points_charged",
        "created_at",
    )
    list_filter = ("role", "model", "created_at")
    search_fields = ("conversation__title", "user__email", "content")
    autocomplete_fields = ("conversation", "user", "model")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("message", "kind", "mime_type", "size_bytes", "created_at")
    list_filter = ("kind", "created_at")
    search_fields = ("message__conversation__title", "mime_type")
    autocomplete_fields = ("message",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)


@admin.register(UsageEvent)
class UsageEventAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "model",
        "provider",
        "conversation",
        "message",
        "points_charged",
        "status",
        "created_at",
    )
    list_filter = ("status", "provider", "model", "created_at")
    search_fields = (
        "user__email",
        "organization__name",
        "conversation__title",
        "message__content",
        "provider__name",
        "model__display_name",
    )
    autocomplete_fields = ("user", "organization", "model", "provider", "conversation", "message")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)


@admin.register(ModerationEvent)
class ModerationEventAdmin(admin.ModelAdmin):
    list_display = ("outcome", "provider", "usage_event", "message", "created_at")
    list_filter = ("outcome", "provider", "created_at")
    search_fields = ("provider", "message__content", "usage_event__user__email")
    autocomplete_fields = ("usage_event", "message")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

