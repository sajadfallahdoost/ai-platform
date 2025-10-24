from rest_framework import serializers
from .models import Plan, PlanModelAccess, Subscription, Wallet, WalletTransaction
from apps.providers.serializers import ModelListSerializer


class PlanSerializer(serializers.ModelSerializer):
    """Serializer for Plan model."""
    
    class Meta:
        model = Plan
        fields = [
            'id', 'code', 'name', 'price_cents', 'currency', 'billing_interval',
            'daily_credits', 'monthly_credits', 'trial_days', 'is_public',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PlanModelAccessSerializer(serializers.ModelSerializer):
    """Serializer for PlanModelAccess model."""
    model = ModelListSerializer(read_only=True)
    
    class Meta:
        model = PlanModelAccess
        fields = [
            'id', 'model', 'policy', 'daily_cap', 'monthly_cap',
            'max_tokens_per_call', 'points_multiplier'
        ]


class PlanDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Plan with model access."""
    model_access = PlanModelAccessSerializer(many=True, read_only=True)
    
    class Meta:
        model = Plan
        fields = [
            'id', 'code', 'name', 'price_cents', 'currency', 'billing_interval',
            'daily_credits', 'monthly_credits', 'trial_days', 'is_public',
            'model_access', 'created_at', 'updated_at'
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for Subscription model."""
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_trialing = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'plan_name', 'status', 'current_period_start',
            'current_period_end', 'cancel_at_period_end', 'external_ref',
            'is_active', 'is_trialing', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class WalletSerializer(serializers.ModelSerializer):
    """Serializer for Wallet model."""
    
    class Meta:
        model = Wallet
        fields = ['id', 'balance_credits', 'updated_at']
        read_only_fields = ['id', 'updated_at']


class WalletTransactionSerializer(serializers.ModelSerializer):
    """Serializer for WalletTransaction model."""
    
    class Meta:
        model = WalletTransaction
        fields = [
            'id', 'txn_type', 'credits_delta', 'usd_delta_cents',
            'reason', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class SubscriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating subscriptions."""
    
    class Meta:
        model = Subscription
        fields = ['plan', 'organization']

    def create(self, validated_data):
        user = self.context['request'].user
        plan = validated_data['plan']
        
        # Calculate period dates
        from datetime import timedelta
        from django.utils import timezone as django_timezone
        now = django_timezone.now()
        if plan.billing_interval == 'weekly':
            period_end = now + timedelta(weeks=1)
        elif plan.billing_interval == 'monthly':
            period_end = now + timedelta(days=30)
        elif plan.billing_interval == 'yearly':
            period_end = now + timedelta(days=365)
        else:
            period_end = now + timedelta(days=30)
        
        # Cancel existing active subscriptions
        Subscription.objects.filter(
            user=user,
            status='active'
        ).update(status='canceled')
        
        subscription = Subscription.objects.create(
            user=user,
            plan=plan,
            current_period_start=now,
            current_period_end=period_end,
            **validated_data
        )
        
        # Create or update wallet
        wallet, created = Wallet.objects.get_or_create(user=user)
        if plan.daily_credits:
            # Add daily credits to wallet
            WalletTransaction.objects.create(
                wallet=wallet,
                txn_type='topup',
                credits_delta=plan.daily_credits,
                reason=f'Daily credits for {plan.name}'
            )
            wallet.balance_credits += plan.daily_credits
            wallet.save()
        
        return subscription
