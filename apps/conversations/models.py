from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User
from apps.organizations.models import Organization
from apps.providers.models import Model, Provider


class Conversation(models.Model):
    """Chat conversation model."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='conversations')
    title = models.CharField(max_length=180, blank=True)
    active_model = models.ForeignKey(Model, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversations')
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversations'

    def __str__(self):
        return f"{self.user.email} - {self.title or 'Untitled'}"


class Message(models.Model):
    """Chat message model."""
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
        ('tool', 'Tool'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    model = models.ForeignKey(Model, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
    content = models.TextField()
    tool_name = models.CharField(max_length=120, blank=True)
    token_in = models.IntegerField(null=True, blank=True)
    token_out = models.IntegerField(null=True, blank=True)
    points_charged = models.IntegerField(default=0)
    provider_request_id = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.conversation.title} - {self.role}"


class Attachment(models.Model):
    """Message attachments."""
    KIND_CHOICES = [
        ('image', 'Image'),
        ('file', 'File'),
        ('audio', 'Audio'),
        ('video', 'Video'),
    ]

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='attachments')
    kind = models.CharField(max_length=30, choices=KIND_CHOICES)
    url = models.URLField()
    mime_type = models.CharField(max_length=80, blank=True)
    size_bytes = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'attachments'

    def __str__(self):
        return f"{self.message.id} - {self.kind}"


class UsageEvent(models.Model):
    """Usage tracking for billing and analytics."""
    STATUS_CHOICES = [
        ('ok', 'OK'),
        ('error', 'Error'),
        ('rate_limited', 'Rate Limited'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='usage_events')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='usage_events')
    model = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='usage_events')
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='usage_events')
    conversation = models.ForeignKey(Conversation, on_delete=models.SET_NULL, null=True, blank=True, related_name='usage_events')
    message = models.ForeignKey(Message, on_delete=models.SET_NULL, null=True, blank=True, related_name='usage_events')
    token_in = models.IntegerField(null=True, blank=True)
    token_out = models.IntegerField(null=True, blank=True)
    points_charged = models.IntegerField()
    usd_cost_cents_estimate = models.IntegerField(null=True, blank=True)
    latency_ms = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ok')
    error_code = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'usage_events'

    def __str__(self):
        return f"{self.user.email} - {self.model.display_name} - {self.status}"


class ModerationEvent(models.Model):
    """Content moderation tracking."""
    MODERATION_OUTCOME_CHOICES = [
        ('allowed', 'Allowed'),
        ('flagged', 'Flagged'),
        ('blocked', 'Blocked'),
        ('provider_blocked', 'Provider Blocked'),
    ]

    usage_event = models.ForeignKey(UsageEvent, on_delete=models.CASCADE, null=True, blank=True, related_name='moderation_events')
    message = models.ForeignKey(Message, on_delete=models.CASCADE, null=True, blank=True, related_name='moderation_events')
    outcome = models.CharField(max_length=20, choices=MODERATION_OUTCOME_CHOICES)
    provider = models.CharField(max_length=40, blank=True)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'moderation_events'

    def __str__(self):
        return f"{self.outcome} - {self.created_at}"
