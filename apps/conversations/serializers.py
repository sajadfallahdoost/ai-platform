from rest_framework import serializers
from .models import Conversation, Message, Attachment, UsageEvent, ModerationEvent
from apps.providers.serializers import ModelListSerializer


class AttachmentSerializer(serializers.ModelSerializer):
    """Serializer for Attachment model."""
    
    class Meta:
        model = Attachment
        fields = [
            'id', 'kind', 'url', 'mime_type', 'size_bytes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model."""
    attachments = AttachmentSerializer(many=True, read_only=True)
    model_name = serializers.CharField(source='model.display_name', read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'role', 'content', 'tool_name', 'model', 'model_name',
            'token_in', 'token_out', 'points_charged', 'attachments', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating messages."""
    
    class Meta:
        model = Message
        fields = ['role', 'content', 'tool_name']

    def create(self, validated_data):
        conversation = self.context['conversation']
        user = self.context['request'].user
        model = self.context.get('model')
        
        validated_data.update({
            'conversation': conversation,
            'user': user,
            'model': model
        })
        
        return super().create(validated_data)


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for Conversation model."""
    active_model_name = serializers.CharField(source='active_model.display_name', read_only=True)
    message_count = serializers.SerializerMethodField()
    last_message_at = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'active_model', 'active_model_name', 'is_archived',
            'message_count', 'last_message_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_message_count(self, obj):
        return obj.messages.count()

    def get_last_message_at(self, obj):
        last_message = obj.messages.last()
        return last_message.created_at if last_message else None


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Conversation with messages."""
    messages = MessageSerializer(many=True, read_only=True)
    active_model_name = serializers.CharField(source='active_model.display_name', read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'active_model', 'active_model_name', 'is_archived',
            'messages', 'created_at', 'updated_at'
        ]


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating conversations."""
    
    class Meta:
        model = Conversation
        fields = ['title', 'active_model']

    def create(self, validated_data):
        user = self.context['request'].user
        organization = self.context.get('organization')
        
        validated_data.update({
            'user': user,
            'organization': organization
        })
        
        return super().create(validated_data)


class UsageEventSerializer(serializers.ModelSerializer):
    """Serializer for UsageEvent model."""
    model_name = serializers.CharField(source='model.display_name', read_only=True)
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    
    class Meta:
        model = UsageEvent
        fields = [
            'id', 'model', 'model_name', 'provider', 'provider_name',
            'token_in', 'token_out', 'points_charged', 'usd_cost_cents_estimate',
            'latency_ms', 'status', 'error_code', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ModerationEventSerializer(serializers.ModelSerializer):
    """Serializer for ModerationEvent model."""
    
    class Meta:
        model = ModerationEvent
        fields = [
            'id', 'outcome', 'provider', 'details', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
