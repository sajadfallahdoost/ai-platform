from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User
from apps.organizations.models import Organization
from apps.providers.models import Model


class Plan(models.Model):
    """Subscription plans."""
    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('IRR', 'Iranian Rial'),
    ]

    BILLING_INTERVAL_CHOICES = [
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    code = models.CharField(max_length=50, unique=True)  # 'FREE', 'BASIC', 'PRO'
    name = models.CharField(max_length=120)
    price_cents = models.IntegerField(null=True, blank=True)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')
    billing_interval = models.CharField(max_length=20, choices=BILLING_INTERVAL_CHOICES, default='monthly')
    daily_credits = models.BigIntegerField(null=True, blank=True)
    monthly_credits = models.BigIntegerField(null=True, blank=True)
    trial_days = models.IntegerField(default=0)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'plans'

    def __str__(self):
        return self.name


class PlanModelAccess(models.Model):
    """Model access permissions for plans."""
    ACCESS_POLICY_CHOICES = [
        ('allow', 'Allow'),
        ('deny', 'Deny'),
        ('restricted', 'Restricted'),
    ]

    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name='model_access')
    model = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='plan_access')
    policy = models.CharField(max_length=20, choices=ACCESS_POLICY_CHOICES, default='allow')
    daily_cap = models.IntegerField(null=True, blank=True)
    monthly_cap = models.IntegerField(null=True, blank=True)
    max_tokens_per_call = models.IntegerField(null=True, blank=True)
    points_multiplier = models.DecimalField(max_digits=8, decimal_places=4, default=1.0)

    class Meta:
        db_table = 'plan_model_access'
        unique_together = [['plan', 'model']]

    def __str__(self):
        return f"{self.plan.name} - {self.model.display_name}"


class Subscription(models.Model):
    """User subscriptions."""
    STATUS_CHOICES = [
        ('inactive', 'Inactive'),
        ('active', 'Active'),
        ('past_due', 'Past Due'),
        ('canceled', 'Canceled'),
        ('trialing', 'Trialing'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='subscriptions')
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name='subscriptions')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    current_period_start = models.DateTimeField()
    current_period_end = models.DateTimeField()
    cancel_at_period_end = models.BooleanField(default=False)
    external_ref = models.CharField(max_length=120, blank=True)  # Stripe subscription ID
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'subscriptions'

    def __str__(self):
        return f"{self.user.email} - {self.plan.name}"

    @property
    def is_active(self):
        return self.status == 'active' and self.current_period_end > django_timezone.now()

    @property
    def is_trialing(self):
        return self.status == 'trialing'


class Wallet(models.Model):
    """User wallet for credits/points."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wallet')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='wallets')
    balance_credits = models.BigIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'wallets'
        unique_together = [['user']]

    def __str__(self):
        return f"{self.user.email} - {self.balance_credits} credits"


class WalletTransaction(models.Model):
    """Wallet transaction history."""
    TRANSACTION_TYPE_CHOICES = [
        ('topup', 'Top Up'),
        ('usage_debit', 'Usage Debit'),
        ('refund', 'Refund'),
        ('adjustment', 'Adjustment'),
        ('bonus', 'Bonus'),
        ('expiration', 'Expiration'),
    ]

    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='transactions')
    txn_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    credits_delta = models.BigIntegerField()  # Positive for topup/bonus, negative for usage
    usd_delta_cents = models.IntegerField(null=True, blank=True)
    reason = models.CharField(max_length=200, blank=True)
    payment = models.ForeignKey('billing.Payment', on_delete=models.SET_NULL, null=True, blank=True, related_name='wallet_transactions')
    usage_event = models.ForeignKey('conversations.UsageEvent', on_delete=models.SET_NULL, null=True, blank=True, related_name='wallet_transactions')
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'wallet_transactions'

    def __str__(self):
        return f"{self.wallet.user.email} - {self.txn_type} - {self.credits_delta}"
