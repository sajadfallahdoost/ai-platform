from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Provider, Model, ModelCapability, ModelPricing
from .serializers import (
    ProviderSerializer, ModelSerializer, ModelListSerializer,
    ModelCapabilitySerializer, ModelPricingSerializer,
    ModelCapabilityCreateSerializer, ModelPricingCreateSerializer
)


class ProviderListView(generics.ListAPIView):
    """List all providers."""
    queryset = Provider.objects.filter(status='active')
    serializer_class = ProviderSerializer
    permission_classes = [IsAuthenticated]


class ModelListView(generics.ListAPIView):
    """List all available models."""
    queryset = Model.objects.filter(status='active').select_related('provider')
    serializer_class = ModelListSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['provider', 'default_capability', 'status']
    search_fields = ['display_name', 'code']


class ModelDetailView(generics.RetrieveAPIView):
    """Get detailed model information."""
    queryset = Model.objects.all()
    serializer_class = ModelSerializer
    permission_classes = [IsAuthenticated]


class ModelCapabilityListCreateView(generics.ListCreateAPIView):
    """List and create model capabilities."""
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        model_id = self.kwargs['model_id']
        return ModelCapability.objects.filter(model_id=model_id)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ModelCapabilityCreateSerializer
        return ModelCapabilitySerializer

    def create(self, request, *args, **kwargs):
        model_id = self.kwargs['model_id']
        model = get_object_or_404(Model, id=model_id)
        
        serializer = ModelCapabilityCreateSerializer(
            data=request.data,
            context={'model': model}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ModelPricingListCreateView(generics.ListCreateAPIView):
    """List and create model pricing."""
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        model_id = self.kwargs['model_id']
        return ModelPricing.objects.filter(model_id=model_id)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ModelPricingCreateSerializer
        return ModelPricingSerializer

    def create(self, request, *args, **kwargs):
        model_id = self.kwargs['model_id']
        model = get_object_or_404(Model, id=model_id)
        
        serializer = ModelPricingCreateSerializer(
            data=request.data,
            context={'model': model}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def available_models_view(request):
    """Get available models for the current user."""
    # This would check user's subscription and return available models
    # For now, return all active models
    models = Model.objects.filter(status='active').select_related('provider')
    serializer = ModelListSerializer(models, many=True)
    return Response(serializer.data)
