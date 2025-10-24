from rest_framework import serializers
from .models import Provider, Model, ModelCapability, ModelPricing, ModelRegion


class ProviderSerializer(serializers.ModelSerializer):
    """Serializer for Provider model."""
    model_count = serializers.SerializerMethodField()

    class Meta:
        model = Provider
        fields = [
            'id', 'name', 'code', 'website', 'status', 
            'model_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_model_count(self, obj):
        return obj.models.count()


class ModelCapabilitySerializer(serializers.ModelSerializer):
    """Serializer for ModelCapability model."""
    
    class Meta:
        model = ModelCapability
        fields = ['id', 'capability', 'enabled']


class ModelPricingSerializer(serializers.ModelSerializer):
    """Serializer for ModelPricing model."""
    
    class Meta:
        model = ModelPricing
        fields = [
            'id', 'pricing_mode', 'points_per_call', 'points_per_input_token',
            'points_per_output_token', 'min_points', 'effective_from', 'effective_to'
        ]


class ModelRegionSerializer(serializers.ModelSerializer):
    """Serializer for ModelRegion model."""
    
    class Meta:
        model = ModelRegion
        fields = ['id', 'region_code', 'is_available']


class ModelSerializer(serializers.ModelSerializer):
    """Serializer for Model model."""
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    capabilities = ModelCapabilitySerializer(many=True, read_only=True)
    pricing = ModelPricingSerializer(many=True, read_only=True)
    regions = ModelRegionSerializer(many=True, read_only=True)

    class Meta:
        model = Model
        fields = [
            'id', 'provider', 'provider_name', 'code', 'display_name', 'status',
            'max_context_tokens', 'default_capability', 'capabilities', 
            'pricing', 'regions', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ModelListSerializer(serializers.ModelSerializer):
    """Simplified serializer for model listing."""
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    
    class Meta:
        model = Model
        fields = [
            'id', 'provider', 'provider_name', 'code', 'display_name', 
            'status', 'default_capability'
        ]


class ModelCapabilityCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating model capabilities."""
    
    class Meta:
        model = ModelCapability
        fields = ['capability', 'enabled']

    def create(self, validated_data):
        model = self.context['model']
        validated_data['model'] = model
        return super().create(validated_data)


class ModelPricingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating model pricing."""
    
    class Meta:
        model = ModelPricing
        fields = [
            'pricing_mode', 'points_per_call', 'points_per_input_token',
            'points_per_output_token', 'min_points', 'effective_from', 'effective_to'
        ]

    def create(self, validated_data):
        model = self.context['model']
        validated_data['model'] = model
        return super().create(validated_data)
