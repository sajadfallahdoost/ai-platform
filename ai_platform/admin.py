from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from apps.accounts.models import User, AuthIdentity, APIKey
from apps.organizations.models import Organization, OrganizationMember
from apps.subscriptions.models import Plan, Subscription, Wallet, WalletTransaction
from apps.providers.models import Provider, Model, ModelCapability, ModelPricing
from apps.conversations.models import Conversation, Message, UsageEvent
from apps.billing.models import Payment, Invoice, Coupon, Redemption
from apps.bots.models import BotTemplate, BotTemplateParam
from apps.support.models import SupportTicket, SupportMessage, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'display_name', 'role', 'is_email_verified', 'created_at']
    list_filter = ['role', 'is_email_verified', 'created_at']
    search_fields = ['email', 'username', 'display_name']
    ordering = ['-created_at']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('display_name', 'role', 'locale', 'timezone', 'is_email_verified')}),
    )


@admin.register(AuthIdentity)
class AuthIdentityAdmin(admin.ModelAdmin):
    list_display = ['user', 'provider', 'provider_uid', 'created_at']
    list_filter = ['provider', 'created_at']
    search_fields = ['user__email', 'provider_uid']


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'is_active', 'last_used_at', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__email', 'name']


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'created_at']
    search_fields = ['name', 'owner__email']


@admin.register(OrganizationMember)
class OrganizationMemberAdmin(admin.ModelAdmin):
    list_display = ['organization', 'user', 'role', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['organization__name', 'user__email']


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'price_cents', 'currency', 'billing_interval', 'is_public']
    list_filter = ['currency', 'billing_interval', 'is_public']
    search_fields = ['name', 'code']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'current_period_end', 'created_at']
    list_filter = ['status', 'plan', 'created_at']
    search_fields = ['user__email', 'plan__name']


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ['user', 'balance_credits', 'updated_at']
    search_fields = ['user__email']


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['wallet', 'txn_type', 'credits_delta', 'reason', 'created_at']
    list_filter = ['txn_type', 'created_at']
    search_fields = ['wallet__user__email', 'reason']


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'code']


@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'provider', 'code', 'status', 'default_capability']
    list_filter = ['provider', 'status', 'default_capability']
    search_fields = ['display_name', 'code']


@admin.register(ModelCapability)
class ModelCapabilityAdmin(admin.ModelAdmin):
    list_display = ['model', 'capability', 'enabled']
    list_filter = ['capability', 'enabled']


@admin.register(ModelPricing)
class ModelPricingAdmin(admin.ModelAdmin):
    list_display = ['model', 'pricing_mode', 'points_per_call', 'effective_from']
    list_filter = ['pricing_mode', 'effective_from']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'active_model', 'is_archived', 'created_at']
    list_filter = ['is_archived', 'created_at']
    search_fields = ['title', 'user__email']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'model', 'points_charged', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['conversation__title', 'content']


@admin.register(UsageEvent)
class UsageEventAdmin(admin.ModelAdmin):
    list_display = ['user', 'model', 'status', 'points_charged', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__email', 'model__display_name']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['user', 'provider', 'amount_cents', 'currency', 'status', 'created_at']
    list_filter = ['provider', 'status', 'currency', 'created_at']
    search_fields = ['user__email', 'provider_payment_id']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount_cents', 'currency', 'created_at']
    list_filter = ['currency', 'created_at']
    search_fields = ['user__email']


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'percent_off', 'amount_off_cents', 'times_redeemed', 'created_at']
    list_filter = ['created_at']
    search_fields = ['code']


@admin.register(Redemption)
class RedemptionAdmin(admin.ModelAdmin):
    list_display = ['coupon', 'user', 'created_at']
    search_fields = ['coupon__code', 'user__email']


@admin.register(BotTemplate)
class BotTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'is_public', 'created_at']
    list_filter = ['is_public', 'created_at']
    search_fields = ['name', 'owner__email']


@admin.register(BotTemplateParam)
class BotTemplateParamAdmin(admin.ModelAdmin):
    list_display = ['bot_template', 'key', 'value']
    search_fields = ['bot_template__name', 'key']


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['subject', 'user__email']


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'sender_kind', 'sender_user', 'created_at']
    list_filter = ['sender_kind', 'created_at']
    search_fields = ['ticket__subject', 'sender_user__email']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['actor_kind', 'action', 'user', 'created_at']
    list_filter = ['actor_kind', 'action', 'created_at']
    search_fields = ['user__email', 'action']
