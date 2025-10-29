from django.contrib import admin

from .models import Plan, PlanModelAccess, Subscription, Wallet, WalletTransaction


class PlanModelAccessInline(admin.TabularInline):
    model = PlanModelAccess
    extra = 1
    autocomplete_fields = ("model",)


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "price_cents",
        "currency",
        "billing_interval",
        "daily_credits",
        "monthly_credits",
        "trial_days",
        "is_public",
        "created_at",
    )
    list_filter = ("currency", "billing_interval", "is_public", "created_at")
    search_fields = ("name", "code")
    ordering = ("name",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [PlanModelAccessInline]


@admin.register(PlanModelAccess)
class PlanModelAccessAdmin(admin.ModelAdmin):
    list_display = (
        "plan",
        "model",
        "policy",
        "daily_cap",
        "monthly_cap",
        "max_tokens_per_call",
        "points_multiplier",
    )
    list_filter = ("policy",)
    search_fields = ("plan__name", "model__display_name")
    autocomplete_fields = ("plan", "model")
    ordering = ("plan", "model")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "plan",
        "status",
        "current_period_start",
        "current_period_end",
        "cancel_at_period_end",
        "external_ref",
        "created_at",
    )
    list_filter = ("status", "cancel_at_period_end", "plan", "created_at")
    search_fields = ("user__email", "organization__name", "plan__name", "external_ref")
    autocomplete_fields = ("user", "organization", "plan")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")


class WalletTransactionInline(admin.TabularInline):
    model = WalletTransaction
    extra = 1
    readonly_fields = ("created_at",)
    autocomplete_fields = ("payment", "usage_event")


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "organization", "balance_credits", "updated_at")
    list_filter = ("updated_at",)
    search_fields = ("user__email", "organization__name")
    autocomplete_fields = ("user", "organization")
    ordering = ("user",)
    readonly_fields = ("updated_at",)
    inlines = [WalletTransactionInline]


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "wallet",
        "txn_type",
        "credits_delta",
        "usd_delta_cents",
        "reason",
        "payment",
        "usage_event",
        "created_at",
    )
    list_filter = ("txn_type", "created_at")
    search_fields = ("wallet__user__email", "reason")
    autocomplete_fields = ("wallet", "payment", "usage_event")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

