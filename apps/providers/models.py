from django.db import models
from django.utils import timezone as django_timezone
from decimal import Decimal


class Provider(models.Model):
    """AI provider model (OpenAI, Anthropic, Google, etc.)."""
    name = models.CharField(max_length=80, unique=True)
    code = models.CharField(max_length=40, unique=True)  # 'openai', 'anthropic', 'google'
    website = models.URLField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('inactive', 'Inactive'),
            ('maintenance', 'Maintenance'),
        ],
        default='active'
    )
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'providers'

    def __str__(self):
        return self.name


class ProviderCredential(models.Model):
    """Encrypted API credentials for providers."""
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='credentials')
    key_alias = models.CharField(max_length=80, blank=True)
    encrypted_api_key = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'provider_credentials'

    def __str__(self):
        return f"{self.provider.name} - {self.key_alias or 'Default'}"


class Model(models.Model):
    """AI model definition."""
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='models')
    code = models.CharField(max_length=120)  # 'gpt-4o', 'claude-3-5-sonnet'
    display_name = models.CharField(max_length=160)
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('preview', 'Preview'),
            ('disabled', 'Disabled'),
        ],
        default='active'
    )
    max_context_tokens = models.IntegerField(null=True, blank=True)
    default_capability = models.CharField(
        max_length=20,
        choices=[
            ('chat', 'Chat'),
            ('completion', 'Completion'),
            ('embeddings', 'Embeddings'),
            ('image_generate', 'Image Generate'),
            ('image_edit', 'Image Edit'),
            ('tts', 'Text to Speech'),
            ('stt', 'Speech to Text'),
            ('tool_use', 'Tool Use'),
        ],
        default='chat'
    )
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'models'
        unique_together = [['provider', 'code']]

    def __str__(self):
        return f"{self.provider.name} - {self.display_name}"


class ModelCapability(models.Model):
    """Model capabilities mapping."""
    model = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='capabilities')
    capability = models.CharField(
        max_length=20,
        choices=[
            ('chat', 'Chat'),
            ('completion', 'Completion'),
            ('embeddings', 'Embeddings'),
            ('image_generate', 'Image Generate'),
            ('image_edit', 'Image Edit'),
            ('tts', 'Text to Speech'),
            ('stt', 'Speech to Text'),
            ('tool_use', 'Tool Use'),
        ]
    )
    enabled = models.BooleanField(default=True)

    class Meta:
        db_table = 'model_capabilities'
        unique_together = [['model', 'capability']]

    def __str__(self):
        return f"{self.model.display_name} - {self.capability}"


class ModelPricing(models.Model):
    """Model pricing configuration."""
    PRICING_MODE_CHOICES = [
        ('per_call', 'Per Call'),
        ('per_token', 'Per Token'),
    ]

    model = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='pricing')
    pricing_mode = models.CharField(max_length=20, choices=PRICING_MODE_CHOICES)
    points_per_call = models.IntegerField(null=True, blank=True)
    points_per_input_token = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    points_per_output_token = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    min_points = models.IntegerField(default=1)
    effective_from = models.DateTimeField(default=django_timezone.now)
    effective_to = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'model_pricing'

    def __str__(self):
        return f"{self.model.display_name} - {self.pricing_mode}"


class ModelRegion(models.Model):
    """Model regional availability."""
    model = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='regions')
    region_code = models.CharField(max_length=40)  # 'global', 'eu', 'us', 'apac'
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = 'model_regions'
        unique_together = [['model', 'region_code']]

    def __str__(self):
        return f"{self.model.display_name} - {self.region_code}"
