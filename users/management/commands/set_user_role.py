from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from users.models import UserProfile


class Command(BaseCommand):
    help = 'Назначает роль пользователю'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Имя пользователя')
        parser.add_argument('role', type=str, help='Роль (customer, manager, admin)')

    def handle(self, *args, **options):
        username = options['username']
        role = options['role']

        try:
            user = User.objects.get(username=username)
            profile = user.profile
            profile.role = role
            profile.save()

            # Обновляем группы
            if role == 'manager':
                managers_group = Group.objects.get(name='Managers')
                customers_group = Group.objects.get(name='Customers')
                user.groups.add(managers_group)
                user.groups.remove(customers_group)
            elif role == 'customer':
                customers_group = Group.objects.get(name='Customers')
                managers_group = Group.objects.get(name='Managers')
                user.groups.add(customers_group)
                user.groups.remove(managers_group)

            self.stdout.write(
                self.style.SUCCESS(f'Пользователю {username} назначена роль {role}')
            )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Пользователь {username} не найден')
            )