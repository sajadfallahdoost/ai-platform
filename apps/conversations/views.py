from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Conversation, Message, UsageEvent
from .serializers import (
    ConversationSerializer, ConversationDetailSerializer, ConversationCreateSerializer,
    MessageSerializer, MessageCreateSerializer, UsageEventSerializer
)


class ConversationListView(generics.ListCreateAPIView):
    """List and create conversations."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(
            user=self.request.user,
            is_archived=False
        ).select_related('active_model').order_by('-updated_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ConversationCreateSerializer
        return ConversationSerializer

    def create(self, request, *args, **kwargs):
        serializer = ConversationCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        conversation = serializer.save()
        
        return Response(
            ConversationSerializer(conversation).data,
            status=status.HTTP_201_CREATED
        )


class ConversationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Conversation detail, update, and delete."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ConversationDetailSerializer
        return ConversationSerializer


class MessageListView(generics.ListCreateAPIView):
    """List and create messages in a conversation."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']
        return Message.objects.filter(
            conversation_id=conversation_id,
            conversation__user=self.request.user
        ).select_related('model').order_by('created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MessageCreateSerializer
        return MessageSerializer

    def create(self, request, *args, **kwargs):
        conversation_id = self.kwargs['conversation_id']
        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user
        )
        
        serializer = MessageCreateSerializer(
            data=request.data,
            context={
                'conversation': conversation,
                'request': request,
                'model': conversation.active_model
            }
        )
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        
        # Update conversation timestamp
        conversation.updated_at = message.created_at
        conversation.save()
        
        return Response(
            MessageSerializer(message).data,
            status=status.HTTP_201_CREATED
        )


class MessageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Message detail and management."""
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Message.objects.filter(
            conversation__user=self.request.user
        )


class UsageEventListView(generics.ListAPIView):
    """List usage events for analytics."""
    serializer_class = UsageEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UsageEvent.objects.filter(
            user=self.request.user
        ).select_related('model', 'provider').order_by('-created_at')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message_view(request, conversation_id):
    """Send a message and get AI response."""
    from .services import AIService
    
    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )
    
    if not conversation.active_model:
        return Response(
            {'error': 'No active model selected for this conversation'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    content = request.data.get('content', '')
    if not content:
        return Response(
            {'error': 'Message content is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create user message
    user_message = Message.objects.create(
        conversation=conversation,
        user=request.user,
        role='user',
        content=content,
        model=conversation.active_model
    )
    
    try:
        # Get AI response
        ai_service = AIService()
        response = ai_service.generate_response(
            conversation=conversation,
            user_message=user_message,
            model=conversation.active_model
        )
        
        # Create assistant message
        assistant_message = Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=response['content'],
            model=conversation.active_model,
            token_in=response.get('token_in'),
            token_out=response.get('token_out'),
            points_charged=response.get('points_charged', 0),
            provider_request_id=response.get('request_id')
        )
        
        # Create usage event
        UsageEvent.objects.create(
            user=request.user,
            model=conversation.active_model,
            provider=conversation.active_model.provider,
            conversation=conversation,
            message=assistant_message,
            token_in=response.get('token_in'),
            token_out=response.get('token_out'),
            points_charged=response.get('points_charged', 0),
            latency_ms=response.get('latency_ms'),
            status='ok'
        )
        
        return Response({
            'user_message': MessageSerializer(user_message).data,
            'assistant_message': MessageSerializer(assistant_message).data
        })
        
    except Exception as e:
        # Create error usage event
        UsageEvent.objects.create(
            user=request.user,
            model=conversation.active_model,
            provider=conversation.active_model.provider,
            conversation=conversation,
            message=user_message,
            status='error',
            error_code=str(e)
        )
        
        return Response(
            {'error': f'Failed to generate response: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
