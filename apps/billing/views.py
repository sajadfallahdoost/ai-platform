from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Payment, Invoice, Coupon, Redemption
from .serializers import (
    PaymentSerializer, PaymentCreateSerializer, InvoiceSerializer,
    CouponSerializer, RedemptionSerializer, CouponValidateSerializer
)


class PaymentListView(generics.ListCreateAPIView):
    """List and create payments."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PaymentCreateSerializer
        return PaymentSerializer


class PaymentDetailView(generics.RetrieveAPIView):
    """Payment detail."""
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)


class InvoiceListView(generics.ListAPIView):
    """List user invoices."""
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)


class CouponListView(generics.ListAPIView):
    """List available coupons."""
    queryset = Coupon.objects.filter(valid_to__isnull=False)
    serializer_class = CouponSerializer
    permission_classes = [IsAuthenticated]


class CouponDetailView(generics.RetrieveAPIView):
    """Coupon detail."""
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    permission_classes = [IsAuthenticated]


class RedemptionListView(generics.ListAPIView):
    """List user coupon redemptions."""
    serializer_class = RedemptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Redemption.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_coupon_view(request):
    """Validate a coupon code."""
    serializer = CouponValidateSerializer(data=request.data)
    if serializer.is_valid():
        code = serializer.validated_data['code']
        coupon = Coupon.objects.get(code=code)
        return Response(CouponSerializer(coupon).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def redeem_coupon_view(request):
    """Redeem a coupon code."""
    serializer = CouponValidateSerializer(data=request.data)
    if serializer.is_valid():
        code = serializer.validated_data['code']
        coupon = Coupon.objects.get(code=code)
        
        # Check if user has already redeemed this coupon
        if Redemption.objects.filter(coupon=coupon, user=request.user).exists():
            return Response(
                {'error': 'Coupon already redeemed by this user'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create redemption
        redemption = Redemption.objects.create(
            coupon=coupon,
            user=request.user
        )
        
        # Update coupon redemption count
        coupon.times_redeemed += 1
        coupon.save()
        
        return Response(RedemptionSerializer(redemption).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
