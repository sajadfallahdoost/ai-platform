from django.core.management.base import BaseCommand
from apps.providers.models import Provider, Model, ModelCapability, ModelPricing


class Command(BaseCommand):
    help = 'Setup initial AI providers and models'

    def handle(self, *args, **options):
        self.stdout.write('Setting up AI providers and models...')

        # Create providers
        openai_provider, created = Provider.objects.get_or_create(
            code='openai',
            defaults={
                'name': 'OpenAI',
                'website': 'https://openai.com',
                'status': 'active'
            }
        )
        if created:
            self.stdout.write(f'Created provider: {openai_provider.name}')

        anthropic_provider, created = Provider.objects.get_or_create(
            code='anthropic',
            defaults={
                'name': 'Anthropic',
                'website': 'https://anthropic.com',
                'status': 'active'
            }
        )
        if created:
            self.stdout.write(f'Created provider: {anthropic_provider.name}')

        google_provider, created = Provider.objects.get_or_create(
            code='google',
            defaults={
                'name': 'Google AI',
                'website': 'https://ai.google',
                'status': 'active'
            }
        )
        if created:
            self.stdout.write(f'Created provider: {google_provider.name}')

        # Create OpenAI models
        openai_models = [
            {
                'code': 'gpt-3.5-turbo',
                'display_name': 'GPT-3.5 Turbo',
                'default_capability': 'chat',
                'max_context_tokens': 4096
            },
            {
                'code': 'gpt-4',
                'display_name': 'GPT-4',
                'default_capability': 'chat',
                'max_context_tokens': 8192
            },
            {
                'code': 'gpt-4o',
                'display_name': 'GPT-4o',
                'default_capability': 'chat',
                'max_context_tokens': 128000
            },
            {
                'code': 'dall-e-3',
                'display_name': 'DALL-E 3',
                'default_capability': 'image_generate',
                'max_context_tokens': None
            }
        ]

        for model_data in openai_models:
            model, created = Model.objects.get_or_create(
                provider=openai_provider,
                code=model_data['code'],
                defaults=model_data
            )
            if created:
                self.stdout.write(f'Created model: {model.display_name}')

        # Create Anthropic models
        anthropic_models = [
            {
                'code': 'claude-3-haiku-20240307',
                'display_name': 'Claude 3 Haiku',
                'default_capability': 'chat',
                'max_context_tokens': 200000
            },
            {
                'code': 'claude-3-sonnet-20240229',
                'display_name': 'Claude 3 Sonnet',
                'default_capability': 'chat',
                'max_context_tokens': 200000
            },
            {
                'code': 'claude-3-opus-20240229',
                'display_name': 'Claude 3 Opus',
                'default_capability': 'chat',
                'max_context_tokens': 200000
            }
        ]

        for model_data in anthropic_models:
            model, created = Model.objects.get_or_create(
                provider=anthropic_provider,
                code=model_data['code'],
                defaults=model_data
            )
            if created:
                self.stdout.write(f'Created model: {model.display_name}')

        # Create Google models
        google_models = [
            {
                'code': 'gemini-pro',
                'display_name': 'Gemini Pro',
                'default_capability': 'chat',
                'max_context_tokens': 30720
            },
            {
                'code': 'gemini-pro-vision',
                'display_name': 'Gemini Pro Vision',
                'default_capability': 'chat',
                'max_context_tokens': 30720
            }
        ]

        for model_data in google_models:
            model, created = Model.objects.get_or_create(
                provider=google_provider,
                code=model_data['code'],
                defaults=model_data
            )
            if created:
                self.stdout.write(f'Created model: {model.display_name}')

        # Add capabilities to models
        chat_models = Model.objects.filter(default_capability='chat')
        for model in chat_models:
            ModelCapability.objects.get_or_create(
                model=model,
                capability='chat',
                defaults={'enabled': True}
            )
            ModelCapability.objects.get_or_create(
                model=model,
                capability='completion',
                defaults={'enabled': True}
            )

        # Add image generation capability to DALL-E
        dalle_model = Model.objects.filter(code='dall-e-3').first()
        if dalle_model:
            ModelCapability.objects.get_or_create(
                model=dalle_model,
                capability='image_generate',
                defaults={'enabled': True}
            )

        # Create basic pricing for models
        for model in Model.objects.all():
            if not model.pricing.exists():
                ModelPricing.objects.create(
                    model=model,
                    pricing_mode='per_token',
                    points_per_input_token=0.001,
                    points_per_output_token=0.002,
                    min_points=1
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully setup AI providers and models!')
        )
