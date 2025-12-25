from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import UserProfile


class Command(BaseCommand):
    help = 'Создает профили для пользователей без профилей'

    def handle(self, *args, **options):
        users_without_profile = User.objects.filter(profile__isnull=True)

        count = 0
        for user in users_without_profile:
            UserProfile.objects.create(user=user, role='customer')
            count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Создано {count} профилей пользователей')
        )