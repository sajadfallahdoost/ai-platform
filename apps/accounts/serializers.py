from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, AuthIdentity, APIKey


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'display_name', 'role', 
            'locale', 'timezone', 'is_email_verified', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'email', 'username', 'display_name', 'password', 
            'password_confirm', 'locale', 'timezone'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include email and password.')

        return attrs


class AuthIdentitySerializer(serializers.ModelSerializer):
    """Serializer for AuthIdentity model."""
    
    class Meta:
        model = AuthIdentity
        fields = [
            'id', 'provider', 'provider_uid', 'email', 
            'token_expires_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class APIKeySerializer(serializers.ModelSerializer):
    """Serializer for APIKey model."""
    
    class Meta:
        model = APIKey
        fields = [
            'id', 'name', 'is_active', 'last_used_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'last_used_at']


class APIKeyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating API keys."""
    api_key = serializers.CharField(read_only=True)

    class Meta:
        model = APIKey
        fields = ['name', 'api_key']

    def create(self, validated_data):
        user = self.context['request'].user
        api_key = APIKey.objects.create(user=user, **validated_data)
        # Return the actual key (not hash) for the user to save
        validated_data['api_key'] = APIKey.generate_key()
        return api_key
