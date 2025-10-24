from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User


class Organization(models.Model):
    """Organization/Team model."""
    name = models.CharField(max_length=160)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_organizations')
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'orgs'

    def __str__(self):
        return self.name


class OrganizationMember(models.Model):
    """Organization membership model."""
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('admin', 'Admin'),
        ('member', 'Member'),
        ('billing', 'Billing'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organization_memberships')
    role = models.CharField(max_length=40, choices=ROLE_CHOICES, default='member')
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'org_members'
        unique_together = [['organization', 'user']]

    def __str__(self):
        return f"{self.user.email} - {self.organization.name} ({self.role})"
