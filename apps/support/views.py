from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import SupportTicket, SupportMessage, AuditLog
from .serializers import (
    SupportTicketSerializer, SupportTicketDetailSerializer, SupportTicketCreateSerializer,
    SupportMessageSerializer, SupportMessageCreateSerializer, AuditLogSerializer
)


class SupportTicketListView(generics.ListCreateAPIView):
    """List and create support tickets."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SupportTicket.objects.filter(user=self.request.user).order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SupportTicketCreateSerializer
        return SupportTicketSerializer

    def create(self, request, *args, **kwargs):
        serializer = SupportTicketCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        
        return Response(
            SupportTicketDetailSerializer(ticket).data,
            status=status.HTTP_201_CREATED
        )


class SupportTicketDetailView(generics.RetrieveUpdateAPIView):
    """Support ticket detail and update."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SupportTicket.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return SupportTicketDetailSerializer
        return SupportTicketSerializer


class SupportMessageListView(generics.ListCreateAPIView):
    """List and create support messages."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        ticket_id = self.kwargs['ticket_id']
        return SupportMessage.objects.filter(
            ticket_id=ticket_id,
            ticket__user=self.request.user
        ).order_by('created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SupportMessageCreateSerializer
        return SupportMessageSerializer

    def create(self, request, *args, **kwargs):
        ticket_id = self.kwargs['ticket_id']
        ticket = get_object_or_404(
            SupportTicket,
            id=ticket_id,
            user=request.user
        )
        
        serializer = SupportMessageCreateSerializer(
            data=request.data,
            context={'ticket': ticket, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        
        # Update ticket status to open if it was closed
        if ticket.status == 'closed':
            ticket.status = 'open'
            ticket.save()
        
        return Response(
            SupportMessageSerializer(message).data,
            status=status.HTTP_201_CREATED
        )


class AuditLogListView(generics.ListAPIView):
    """List audit logs for the user."""
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AuditLog.objects.filter(user=self.request.user).order_by('-created_at')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def close_ticket_view(request, ticket_id):
    """Close a support ticket."""
    ticket = get_object_or_404(
        SupportTicket,
        id=ticket_id,
        user=request.user
    )
    
    ticket.status = 'closed'
    ticket.save()
    
    return Response({'message': 'Ticket closed successfully'})
