from django.contrib import admin

from .models import Model, ModelCapability, ModelPricing, ModelRegion, Provider, ProviderCredential


class ProviderCredentialInline(admin.TabularInline):
    model = ProviderCredential
    extra = 1
    readonly_fields = ("created_at",)


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "status", "website", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "code")
    ordering = ("name",)
    readonly_fields = ("created_at",)
    inlines = [ProviderCredentialInline]


@admin.register(ProviderCredential)
class ProviderCredentialAdmin(admin.ModelAdmin):
    list_display = ("provider", "key_alias", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("provider__name", "key_alias")
    autocomplete_fields = ("provider",)
    ordering = ("provider", "key_alias")
    readonly_fields = ("created_at",)


class ModelCapabilityInline(admin.TabularInline):
    model = ModelCapability
    extra = 1
    readonly_fields = ()


class ModelPricingInline(admin.TabularInline):
    model = ModelPricing
    extra = 1
    readonly_fields = ()


class ModelRegionInline(admin.TabularInline):
    model = ModelRegion
    extra = 1
    readonly_fields = ()


@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    list_display = (
        "display_name",
        "provider",
        "code",
        "default_capability",
        "status",
        "max_context_tokens",
        "created_at",
    )
    list_filter = ("status", "default_capability", "provider", "created_at")
    search_fields = ("display_name", "code", "provider__name")
    autocomplete_fields = ("provider",)
    ordering = ("provider", "display_name")
    readonly_fields = ("created_at",)
    inlines = [ModelCapabilityInline, ModelPricingInline, ModelRegionInline]


@admin.register(ModelCapability)
class ModelCapabilityAdmin(admin.ModelAdmin):
    list_display = ("model", "capability", "enabled")
    list_filter = ("capability", "enabled")
    search_fields = ("model__display_name",)
    autocomplete_fields = ("model",)
    ordering = ("model", "capability")


@admin.register(ModelPricing)
class ModelPricingAdmin(admin.ModelAdmin):
    list_display = (
        "model",
        "pricing_mode",
        "points_per_call",
        "points_per_input_token",
        "points_per_output_token",
        "min_points",
        "effective_from",
        "effective_to",
    )
    list_filter = ("pricing_mode", "effective_from")
    search_fields = ("model__display_name",)
    autocomplete_fields = ("model",)
    ordering = ("model", "effective_from")


@admin.register(ModelRegion)
class ModelRegionAdmin(admin.ModelAdmin):
    list_display = ("model", "region_code", "is_available")
    list_filter = ("is_available", "region_code")
    search_fields = ("model__display_name", "region_code")
    autocomplete_fields = ("model",)
    ordering = ("model", "region_code")

