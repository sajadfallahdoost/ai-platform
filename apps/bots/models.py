from django.db import models
from django.utils import timezone as django_timezone
from apps.accounts.models import User
from apps.organizations.models import Organization
from apps.providers.models import Model
from apps.conversations.models import Conversation


class BotTemplate(models.Model):
    """User-created bot templates/personas."""
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bot_templates')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name='bot_templates')
    name = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    system_prompt = models.TextField()
    default_model = models.ForeignKey(Model, on_delete=models.SET_NULL, null=True, blank=True, related_name='bot_templates')
    is_public = models.BooleanField(default=False)
    forked_from = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='forks')
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bot_templates'

    def __str__(self):
        return f"{self.owner.email} - {self.name}"


class BotTemplateParam(models.Model):
    """Bot template parameters (temperature, max_tokens, etc.)."""
    bot_template = models.ForeignKey(BotTemplate, on_delete=models.CASCADE, related_name='params')
    key = models.CharField(max_length=60)  # 'temperature', 'max_tokens', etc.
    value = models.CharField(max_length=200)

    class Meta:
        db_table = 'bot_template_params'
        unique_together = [['bot_template', 'key']]

    def __str__(self):
        return f"{self.bot_template.name} - {self.key}: {self.value}"


class ConversationBot(models.Model):
    """Bot assignments to conversations."""
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='bots')
    bot_template = models.ForeignKey(BotTemplate, on_delete=models.CASCADE, related_name='conversations')

    class Meta:
        db_table = 'conversation_bots'
        unique_together = [['conversation', 'bot_template']]

    def __str__(self):
        return f"{self.conversation.title} - {self.bot_template.name}"
