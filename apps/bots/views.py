from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import BotTemplate, BotTemplateParam, ConversationBot
from .serializers import (
    BotTemplateSerializer, BotTemplateCreateSerializer, BotTemplateDetailSerializer,
    ConversationBotSerializer, ConversationBotCreateSerializer
)


class BotTemplateListView(generics.ListCreateAPIView):
    """List and create bot templates."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Show user's own bots and public bots
        return BotTemplate.objects.filter(
            Q(owner=self.request.user) | Q(is_public=True)
        ).select_related('owner', 'default_model').order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BotTemplateCreateSerializer
        return BotTemplateSerializer

    def create(self, request, *args, **kwargs):
        serializer = BotTemplateCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        bot_template = serializer.save()
        
        return Response(
            BotTemplateDetailSerializer(bot_template).data,
            status=status.HTTP_201_CREATED
        )


class BotTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Bot template detail, update, and delete."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BotTemplate.objects.filter(
            Q(owner=self.request.user) | Q(is_public=True)
        )

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BotTemplateDetailSerializer
        return BotTemplateSerializer


class PublicBotTemplateListView(generics.ListAPIView):
    """List public bot templates."""
    queryset = BotTemplate.objects.filter(is_public=True).select_related('owner', 'default_model')
    serializer_class = BotTemplateSerializer
    permission_classes = [IsAuthenticated]


class ConversationBotListView(generics.ListCreateAPIView):
    """List and create conversation bots."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']
        return ConversationBot.objects.filter(
            conversation_id=conversation_id,
            conversation__user=self.request.user
        ).select_related('bot_template')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ConversationBotCreateSerializer
        return ConversationBotSerializer

    def create(self, request, *args, **kwargs):
        conversation_id = self.kwargs['conversation_id']
        conversation = get_object_or_404(
            ConversationBot.conversation.field.related_model,
            id=conversation_id,
            user=request.user
        )
        
        serializer = ConversationBotCreateSerializer(
            data=request.data,
            context={'conversation': conversation}
        )
        serializer.is_valid(raise_exception=True)
        conversation_bot = serializer.save()
        
        return Response(
            ConversationBotSerializer(conversation_bot).data,
            status=status.HTTP_201_CREATED
        )


class ConversationBotDetailView(generics.RetrieveDestroyAPIView):
    """Conversation bot detail and deletion."""
    serializer_class = ConversationBotSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ConversationBot.objects.filter(
            conversation__user=self.request.user
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def fork_bot_template_view(request, bot_template_id):
    """Fork a bot template."""
    bot_template = get_object_or_404(
        BotTemplate,
        id=bot_template_id,
        is_public=True
    )
    
    # Create a copy
    forked_template = BotTemplate.objects.create(
        owner=request.user,
        name=f"{bot_template.name} (Fork)",
        description=bot_template.description,
        system_prompt=bot_template.system_prompt,
        default_model=bot_template.default_model,
        is_public=False,
        forked_from=bot_template
    )
    
    # Copy parameters
    for param in bot_template.params.all():
        BotTemplateParam.objects.create(
            bot_template=forked_template,
            key=param.key,
            value=param.value
        )
    
    return Response(
        BotTemplateDetailSerializer(forked_template).data,
        status=status.HTTP_201_CREATED
    )
