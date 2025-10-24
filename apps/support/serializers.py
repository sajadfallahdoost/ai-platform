from rest_framework import serializers
from .models import SupportTicket, SupportMessage, AuditLog


class SupportMessageSerializer(serializers.ModelSerializer):
    """Serializer for SupportMessage model."""
    sender_email = serializers.CharField(source='sender_user.email', read_only=True)
    
    class Meta:
        model = SupportMessage
        fields = [
            'id', 'sender_kind', 'sender_user', 'sender_email', 'body', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class SupportMessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating support messages."""
    
    class Meta:
        model = SupportMessage
        fields = ['body']

    def create(self, validated_data):
        ticket = self.context['ticket']
        user = self.context['request'].user
        
        validated_data.update({
            'ticket': ticket,
            'sender_kind': 'user',
            'sender_user': user
        })
        
        return super().create(validated_data)


class SupportTicketSerializer(serializers.ModelSerializer):
    """Serializer for SupportTicket model."""
    user_email = serializers.CharField(source='user.email', read_only=True)
    message_count = serializers.SerializerMethodField()
    last_message_at = serializers.SerializerMethodField()
    
    class Meta:
        model = SupportTicket
        fields = [
            'id', 'user', 'user_email', 'subject', 'status',
            'message_count', 'last_message_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_message_count(self, obj):
        return obj.messages.count()

    def get_last_message_at(self, obj):
        last_message = obj.messages.last()
        return last_message.created_at if last_message else None


class SupportTicketDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for SupportTicket with messages."""
    messages = SupportMessageSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = SupportTicket
        fields = [
            'id', 'user', 'user_email', 'subject', 'status',
            'messages', 'created_at', 'updated_at'
        ]


class SupportTicketCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating support tickets."""
    initial_message = serializers.CharField(write_only=True)
    
    class Meta:
        model = SupportTicket
        fields = ['subject', 'initial_message']

    def create(self, validated_data):
        user = self.context['request'].user
        initial_message = validated_data.pop('initial_message')
        
        ticket = SupportTicket.objects.create(
            user=user,
            **validated_data
        )
        
        # Create initial message
        SupportMessage.objects.create(
            ticket=ticket,
            sender_kind='user',
            sender_user=user,
            body=initial_message
        )
        
        return ticket


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for AuditLog model."""
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_email', 'organization', 'actor_kind',
            'action', 'target_type', 'target_id', 'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
