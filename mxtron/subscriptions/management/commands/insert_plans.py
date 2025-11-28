from django.core.management.base import BaseCommand
from subscriptions.models import Plan


class Command(BaseCommand):
    help = 'Seed initial subscription plans'

    def handle(self, *args, **options):
        plans_data = [
            {'name': 'Basic', 'price': 199.00, 'duration_days': 30},
            {'name': 'Pro', 'price': 399.00, 'duration_days': 30},
            {'name': 'Enterprise', 'price': 999.00, 'duration_days': 30},
        ]

        for plan_data in plans_data:
            plan, created = Plan.objects.get_or_create(
                name=plan_data['name'],
                defaults={'price': plan_data['price'], 'duration_days': plan_data['duration_days']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created plan: {plan.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Plan already exists: {plan.name}'))

