from rest_framework import serializers
from .models import Organization, OrganizationMember
from apps.accounts.serializers import UserSerializer


class OrganizationSerializer(serializers.ModelSerializer):
    """Serializer for Organization model."""
    owner = UserSerializer(read_only=True)
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'owner', 'member_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_member_count(self, obj):
        return obj.members.count()


class OrganizationMemberSerializer(serializers.ModelSerializer):
    """Serializer for OrganizationMember model."""
    user = UserSerializer(read_only=True)
    organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = OrganizationMember
        fields = [
            'id', 'organization', 'user', 'role', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class OrganizationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating organizations."""
    
    class Meta:
        model = Organization
        fields = ['name']

    def create(self, validated_data):
        user = self.context['request'].user
        organization = Organization.objects.create(
            owner=user,
            **validated_data
        )
        # Add owner as member
        OrganizationMember.objects.create(
            organization=organization,
            user=user,
            role='owner'
        )
        return organization


class OrganizationMemberCreateSerializer(serializers.ModelSerializer):
    """Serializer for adding members to organization."""
    email = serializers.EmailField(write_only=True)

    class Meta:
        model = OrganizationMember
        fields = ['email', 'role']

    def create(self, validated_data):
        from apps.accounts.models import User
        
        email = validated_data.pop('email')
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this email does not exist.")
        
        organization = self.context['organization']
        validated_data.update({
            'organization': organization,
            'user': user
        })
        
        return super().create(validated_data)
