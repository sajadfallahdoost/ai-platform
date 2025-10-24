from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from .models import Plan, Subscription, Wallet, WalletTransaction
from .serializers import (
    PlanSerializer, PlanDetailSerializer, SubscriptionSerializer,
    SubscriptionCreateSerializer, WalletSerializer, WalletTransactionSerializer
)


class PlanListView(generics.ListAPIView):
    """List available subscription plans."""
    queryset = Plan.objects.filter(is_public=True)
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated]


class PlanDetailView(generics.RetrieveAPIView):
    """Get detailed plan information."""
    queryset = Plan.objects.all()
    serializer_class = PlanDetailSerializer
    permission_classes = [IsAuthenticated]


class SubscriptionListView(generics.ListCreateAPIView):
    """List and create user subscriptions."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SubscriptionCreateSerializer
        return SubscriptionSerializer


class SubscriptionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Subscription detail and management."""
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)


class WalletView(generics.RetrieveAPIView):
    """Get user wallet information."""
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        wallet, created = Wallet.objects.get_or_create(user=self.request.user)
        return wallet


class WalletTransactionListView(generics.ListAPIView):
    """List wallet transactions."""
    serializer_class = WalletTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        wallet, created = Wallet.objects.get_or_create(user=self.request.user)
        return WalletTransaction.objects.filter(wallet=wallet).order_by('-created_at')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_subscription_view(request):
    """Get current active subscription."""
    try:
        subscription = Subscription.objects.filter(
            user=request.user,
            status='active'
        ).select_related('plan').first()
        
        if subscription:
            serializer = SubscriptionSerializer(subscription)
            return Response(serializer.data)
        else:
            return Response({'message': 'No active subscription'}, status=status.HTTP_404_NOT_FOUND)
    except Subscription.DoesNotExist:
        return Response({'message': 'No active subscription'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_subscription_view(request, subscription_id):
    """Cancel a subscription."""
    try:
        subscription = Subscription.objects.get(
            id=subscription_id,
            user=request.user
        )
        subscription.cancel_at_period_end = True
        subscription.save()
        
        return Response({'message': 'Subscription will be canceled at the end of the current period'})
    except Subscription.DoesNotExist:
        return Response({'error': 'Subscription not found'}, status=status.HTTP_404_NOT_FOUND)
