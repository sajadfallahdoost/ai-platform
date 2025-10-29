from django.contrib import admin

from .models import Coupon, Invoice, Payment, PaymentProvider, Redemption


@admin.register(PaymentProvider)
class PaymentProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "created_at")
    search_fields = ("name", "code")
    ordering = ("name",)
    readonly_fields = ("created_at",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "provider",
        "provider_payment_id",
        "status",
        "amount_cents",
        "currency",
        "created_at",
    )
    list_filter = ("status", "currency", "provider", "created_at")
    search_fields = (
        "user__email",
        "organization__name",
        "provider_payment_id",
        "description",
    )
    autocomplete_fields = ("user", "organization", "provider")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "subscription",
        "payment",
        "amount_cents",
        "currency",
        "period_start",
        "period_end",
        "created_at",
    )
    list_filter = ("currency", "created_at")
    search_fields = ("user__email", "organization__name", "subscription__plan__name")
    autocomplete_fields = ("user", "organization", "subscription", "payment")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "percent_off",
        "amount_off_cents",
        "currency",
        "valid_from",
        "valid_to",
        "max_redemptions",
        "times_redeemed",
        "is_valid",
    )
    list_filter = ("currency",)
    search_fields = ("code",)
    ordering = ("code",)
    readonly_fields = ("created_at", "times_redeemed")


@admin.register(Redemption)
class RedemptionAdmin(admin.ModelAdmin):
    list_display = ("coupon", "user", "invoice", "created_at")
    list_filter = ("created_at",)
    search_fields = ("coupon__code", "user__email")
    autocomplete_fields = ("coupon", "user", "invoice")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

