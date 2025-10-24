from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User
from apps.organizations.models import Organization
from apps.subscriptions.models import Subscription


class PaymentProvider(models.Model):
    """Payment provider configuration."""
    code = models.CharField(max_length=40, unique=True)  # 'stripe', 'paypal'
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'payment_providers'

    def __str__(self):
        return self.name


class Payment(models.Model):
    """Payment transactions."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('canceled', 'Canceled'),
    ]

    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('IRR', 'Iranian Rial'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    provider = models.ForeignKey(PaymentProvider, on_delete=models.CASCADE, related_name='payments')
    provider_payment_id = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    amount_cents = models.IntegerField()
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        unique_together = [['provider', 'provider_payment_id']]

    def __str__(self):
        return f"{self.user.email} - {self.amount_cents} {self.currency}"


class Invoice(models.Model):
    """Billing invoices."""
    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('IRR', 'Iranian Rial'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='invoices')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='invoices')
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices')
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices')
    amount_cents = models.IntegerField()
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')
    period_start = models.DateTimeField(null=True, blank=True)
    period_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'invoices'

    def __str__(self):
        return f"{self.user.email} - {self.amount_cents} {self.currency}"


class Coupon(models.Model):
    """Discount coupons."""
    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('IRR', 'Iranian Rial'),
    ]

    code = models.CharField(max_length=50, unique=True)
    percent_off = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    amount_off_cents = models.IntegerField(null=True, blank=True)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, null=True, blank=True)
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_to = models.DateTimeField(null=True, blank=True)
    max_redemptions = models.IntegerField(null=True, blank=True)
    times_redeemed = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'coupons'

    def __str__(self):
        return self.code

    @property
    def is_valid(self):
        now = django_timezone.now()
        if self.valid_from and now < self.valid_from:
            return False
        if self.valid_to and now > self.valid_to:
            return False
        if self.max_redemptions and self.times_redeemed >= self.max_redemptions:
            return False
        return True


class Redemption(models.Model):
    """Coupon redemptions."""
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='redemptions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='redemptions')
    invoice = models.ForeignKey(Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name='redemptions')
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'redemptions'
        unique_together = [['coupon', 'user']]

    def __str__(self):
        return f"{self.user.email} - {self.coupon.code}"
