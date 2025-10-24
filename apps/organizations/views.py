from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Organization, OrganizationMember
from .serializers import (
    OrganizationSerializer, OrganizationCreateSerializer,
    OrganizationMemberSerializer, OrganizationMemberCreateSerializer
)


class OrganizationListCreateView(generics.ListCreateAPIView):
    """List and create organizations."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Organization.objects.filter(
            members__user=self.request.user
        ).distinct()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrganizationCreateSerializer
        return OrganizationSerializer


class OrganizationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Organization detail, update, and delete."""
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Organization.objects.filter(
            members__user=self.request.user
        ).distinct()


class OrganizationMemberListCreateView(generics.ListCreateAPIView):
    """List and add organization members."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        organization_id = self.kwargs['organization_id']
        return OrganizationMember.objects.filter(
            organization_id=organization_id,
            organization__members__user=self.request.user
        )

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrganizationMemberCreateSerializer
        return OrganizationMemberSerializer

    def create(self, request, *args, **kwargs):
        organization_id = self.kwargs['organization_id']
        organization = get_object_or_404(
            Organization,
            id=organization_id,
            members__user=request.user
        )
        
        serializer = OrganizationMemberCreateSerializer(
            data=request.data,
            context={'organization': organization, 'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrganizationMemberDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Organization member detail and management."""
    serializer_class = OrganizationMemberSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        organization_id = self.kwargs['organization_id']
        return OrganizationMember.objects.filter(
            organization_id=organization_id,
            organization__members__user=self.request.user
        )
