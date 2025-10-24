from django.core.management.base import BaseCommand
from apps.subscriptions.models import Plan, PlanModelAccess
from apps.providers.models import Model


class Command(BaseCommand):
    help = 'Setup initial subscription plans'

    def handle(self, *args, **options):
        self.stdout.write('Setting up subscription plans...')

        # Create Free plan
        free_plan, created = Plan.objects.get_or_create(
            code='FREE',
            defaults={
                'name': 'Free Plan',
                'price_cents': 0,
                'currency': 'USD',
                'billing_interval': 'monthly',
                'daily_credits': 100,
                'monthly_credits': 3000,
                'trial_days': 0,
                'is_public': True
            }
        )
        if created:
            self.stdout.write(f'Created plan: {free_plan.name}')

        # Create Basic plan
        basic_plan, created = Plan.objects.get_or_create(
            code='BASIC',
            defaults={
                'name': 'Basic Plan',
                'price_cents': 1000,  # $10
                'currency': 'USD',
                'billing_interval': 'monthly',
                'daily_credits': 1000,
                'monthly_credits': 30000,
                'trial_days': 7,
                'is_public': True
            }
        )
        if created:
            self.stdout.write(f'Created plan: {basic_plan.name}')

        # Create Pro plan
        pro_plan, created = Plan.objects.get_or_create(
            code='PRO',
            defaults={
                'name': 'Pro Plan',
                'price_cents': 3000,  # $30
                'currency': 'USD',
                'billing_interval': 'monthly',
                'daily_credits': 5000,
                'monthly_credits': 150000,
                'trial_days': 7,
                'is_public': True
            }
        )
        if created:
            self.stdout.write(f'Created plan: {pro_plan.name}')

        # Create Enterprise plan
        enterprise_plan, created = Plan.objects.get_or_create(
            code='ENTERPRISE',
            defaults={
                'name': 'Enterprise Plan',
                'price_cents': 10000,  # $100
                'currency': 'USD',
                'billing_interval': 'monthly',
                'daily_credits': 20000,
                'monthly_credits': 600000,
                'trial_days': 14,
                'is_public': True
            }
        )
        if created:
            self.stdout.write(f'Created plan: {enterprise_plan.name}')

        # Set up model access for plans
        models = Model.objects.filter(status='active')
        
        # Free plan - limited access
        for model in models:
            if model.code in ['gpt-3.5-turbo', 'claude-3-haiku-20240307', 'gemini-pro']:
                PlanModelAccess.objects.get_or_create(
                    plan=free_plan,
                    model=model,
                    defaults={
                        'policy': 'allow',
                        'daily_cap': 10,
                        'monthly_cap': 300,
                        'points_multiplier': 1.0
                    }
                )

        # Basic plan - most models
        for model in models:
            if model.code != 'gpt-4o' and model.code != 'claude-3-opus-20240229':
                PlanModelAccess.objects.get_or_create(
                    plan=basic_plan,
                    model=model,
                    defaults={
                        'policy': 'allow',
                        'daily_cap': 100,
                        'monthly_cap': 3000,
                        'points_multiplier': 0.8
                    }
                )

        # Pro plan - all models
        for model in models:
            PlanModelAccess.objects.get_or_create(
                plan=pro_plan,
                model=model,
                defaults={
                    'policy': 'allow',
                    'daily_cap': 500,
                    'monthly_cap': 15000,
                    'points_multiplier': 0.7
                }
            )

        # Enterprise plan - unlimited
        for model in models:
            PlanModelAccess.objects.get_or_create(
                plan=enterprise_plan,
                model=model,
                defaults={
                    'policy': 'allow',
                    'points_multiplier': 0.5
                }
            )

        self.stdout.write(
            self.style.SUCCESS('Successfully setup subscription plans!')
        )
