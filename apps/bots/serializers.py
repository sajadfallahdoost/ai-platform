from rest_framework import serializers
from .models import BotTemplate, BotTemplateParam, ConversationBot
from apps.providers.serializers import ModelListSerializer


class BotTemplateParamSerializer(serializers.ModelSerializer):
    """Serializer for BotTemplateParam model."""
    
    class Meta:
        model = BotTemplateParam
        fields = ['id', 'key', 'value']


class BotTemplateSerializer(serializers.ModelSerializer):
    """Serializer for BotTemplate model."""
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    default_model_name = serializers.CharField(source='default_model.display_name', read_only=True)
    params = BotTemplateParamSerializer(many=True, read_only=True)
    fork_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BotTemplate
        fields = [
            'id', 'name', 'description', 'system_prompt', 'default_model',
            'default_model_name', 'is_public', 'forked_from', 'params',
            'fork_count', 'owner_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_fork_count(self, obj):
        return obj.forks.count()


class BotTemplateCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bot templates."""
    params = BotTemplateParamSerializer(many=True, required=False)
    
    class Meta:
        model = BotTemplate
        fields = [
            'name', 'description', 'system_prompt', 'default_model',
            'is_public', 'forked_from', 'params'
        ]

    def create(self, validated_data):
        params_data = validated_data.pop('params', [])
        user = self.context['request'].user
        organization = self.context.get('organization')
        
        validated_data.update({
            'owner': user,
            'organization': organization
        })
        
        bot_template = super().create(validated_data)
        
        # Create parameters
        for param_data in params_data:
            BotTemplateParam.objects.create(
                bot_template=bot_template,
                **param_data
            )
        
        return bot_template


class BotTemplateDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for BotTemplate."""
    params = BotTemplateParamSerializer(many=True, read_only=True)
    default_model = ModelListSerializer(read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    
    class Meta:
        model = BotTemplate
        fields = [
            'id', 'name', 'description', 'system_prompt', 'default_model',
            'is_public', 'forked_from', 'params', 'owner_email',
            'created_at', 'updated_at'
        ]


class ConversationBotSerializer(serializers.ModelSerializer):
    """Serializer for ConversationBot model."""
    bot_template_name = serializers.CharField(source='bot_template.name', read_only=True)
    
    class Meta:
        model = ConversationBot
        fields = ['id', 'bot_template', 'bot_template_name', 'conversation']
        read_only_fields = ['id']


class ConversationBotCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating conversation bots."""
    
    class Meta:
        model = ConversationBot
        fields = ['bot_template']

    def create(self, validated_data):
        conversation = self.context['conversation']
        validated_data['conversation'] = conversation
        return super().create(validated_data)
