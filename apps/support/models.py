from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User


class SupportTicket(models.Model):
    """Support tickets."""
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('pending', 'Pending'),
        ('closed', 'Closed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets')
    subject = models.CharField(max_length=180)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'support_tickets'

    def __str__(self):
        return f"{self.user.email} - {self.subject}"


class SupportMessage(models.Model):
    """Support ticket messages."""
    SENDER_CHOICES = [
        ('user', 'User'),
        ('agent', 'Agent'),
    ]

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages')
    sender_kind = models.CharField(max_length=20, choices=SENDER_CHOICES)
    sender_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='support_messages')
    body = models.TextField()
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'support_messages'

    def __str__(self):
        return f"{self.ticket.subject} - {self.sender_kind}"


class AuditLog(models.Model):
    """Audit logging for system events."""
    ACTOR_KIND_CHOICES = [
        ('system', 'System'),
        ('user', 'User'),
        ('admin', 'Admin'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    organization = models.ForeignKey('organizations.Organization', on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    actor_kind = models.CharField(max_length=20, choices=ACTOR_KIND_CHOICES)
    action = models.CharField(max_length=120)  # 'login', 'create_payment', 'debit_wallet', 'message_sent'
    target_type = models.CharField(max_length=60)  # 'conversation', 'message', 'subscription', 'wallet'
    target_id = models.BigIntegerField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'audit_logs'

    def __str__(self):
        return f"{self.actor_kind} - {self.action} - {self.created_at}"
