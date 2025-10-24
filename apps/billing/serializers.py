from rest_framework import serializers
from .models import Payment, Invoice, Coupon, Redemption


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for Payment model."""
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'provider', 'provider_name', 'provider_payment_id',
            'status', 'amount_cents', 'currency', 'description',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InvoiceSerializer(serializers.ModelSerializer):
    """Serializer for Invoice model."""
    subscription_plan = serializers.CharField(source='subscription.plan.name', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'subscription', 'subscription_plan', 'payment',
            'amount_cents', 'currency', 'period_start', 'period_end',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CouponSerializer(serializers.ModelSerializer):
    """Serializer for Coupon model."""
    is_valid = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'percent_off', 'amount_off_cents', 'currency',
            'valid_from', 'valid_to', 'max_redemptions', 'times_redeemed',
            'is_valid', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class RedemptionSerializer(serializers.ModelSerializer):
    """Serializer for Redemption model."""
    coupon_code = serializers.CharField(source='coupon.code', read_only=True)
    
    class Meta:
        model = Redemption
        fields = [
            'id', 'coupon', 'coupon_code', 'invoice', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments."""
    
    class Meta:
        model = Payment
        fields = ['provider', 'amount_cents', 'currency', 'description']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


class CouponValidateSerializer(serializers.Serializer):
    """Serializer for validating coupons."""
    code = serializers.CharField(max_length=50)

    def validate_code(self, value):
        try:
            coupon = Coupon.objects.get(code=value)
            if not coupon.is_valid:
                raise serializers.ValidationError("Coupon is not valid or has expired.")
            return value
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code.")
