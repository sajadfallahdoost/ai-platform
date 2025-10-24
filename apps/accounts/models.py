from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone as django_timezone
import secrets


class User(AbstractUser):
    """Extended user model with additional fields for AI platform."""
    email = models.EmailField(unique=True)
    is_email_verified = models.BooleanField(default=False)
    role = models.CharField(
        max_length=20,
        choices=[
            ('user', 'User'),
            ('admin', 'Admin'),
            ('support', 'Support'),
        ],
        default='user'
    )
    display_name = models.CharField(max_length=120, blank=True)
    locale = models.CharField(max_length=16, default='en')
    timezone = models.CharField(max_length=64, default='UTC')
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.email


class AuthIdentity(models.Model):
    """OAuth and social login identities."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='auth_identities')
    provider = models.CharField(max_length=40)  # 'google', 'apple', 'github', 'passwordless'
    provider_uid = models.CharField(max_length=255)
    email = models.EmailField(blank=True)
    access_token = models.TextField(blank=True)
    refresh_token = models.TextField(blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'auth_identities'
        unique_together = [['provider', 'provider_uid'], ['user', 'provider']]

    def __str__(self):
        return f"{self.user.email} - {self.provider}"


class APIKey(models.Model):
    """API keys for programmatic access."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='api_keys')
    key_hash = models.CharField(max_length=128, unique=True)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'api_keys'

    def __str__(self):
        return f"{self.user.email} - {self.name}"

    @classmethod
    def generate_key(cls):
        """Generate a new API key."""
        return secrets.token_urlsafe(32)

    def save(self, *args, **kwargs):
        if not self.key_hash:
            import hashlib
            key = self.generate_key()
            self.key_hash = hashlib.sha256(key.encode()).hexdigest()
        super().save(*args, **kwargs)
