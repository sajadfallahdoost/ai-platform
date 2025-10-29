from django.contrib import admin

from .models import BotTemplate, BotTemplateParam, ConversationBot


class BotTemplateParamInline(admin.TabularInline):
    model = BotTemplateParam
    extra = 1


@admin.register(BotTemplate)
class BotTemplateAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "organization",
        "default_model",
        "is_public",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_public", "organization", "created_at")
    search_fields = ("name", "owner__email", "organization__name")
    autocomplete_fields = ("owner", "organization", "default_model", "forked_from")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [BotTemplateParamInline]


@admin.register(BotTemplateParam)
class BotTemplateParamAdmin(admin.ModelAdmin):
    list_display = ("bot_template", "key", "value")
    search_fields = ("bot_template__name", "key", "value")
    ordering = ("bot_template", "key")
    autocomplete_fields = ("bot_template",)


@admin.register(ConversationBot)
class ConversationBotAdmin(admin.ModelAdmin):
    list_display = ("conversation", "bot_template")
    search_fields = ("conversation__title", "bot_template__name")
    autocomplete_fields = ("conversation", "bot_template")
    ordering = ("conversation",)

