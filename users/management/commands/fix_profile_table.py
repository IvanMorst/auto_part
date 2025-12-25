from django.core.management.base import BaseCommand
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


class Command(BaseCommand):
    help = 'Исправляет проблему с таблицей UserProfile'

    def handle(self, *args, **options):
        self.stdout.write('Проверка состояния миграций...')

        # Проверяем есть ли таблица
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'users_userprofile'
                );
            """)
            table_exists = cursor.fetchone()[0]

        if table_exists:
            self.stdout.write(self.style.SUCCESS('Таблица UserProfile уже существует'))
            return

        # Принудительно создаем таблицу
        self.stdout.write('Создание таблицы UserProfile...')

        # SQL для создания таблицы
        sql = """
        CREATE TABLE users_userprofile (
            id SERIAL PRIMARY KEY,
            user_id INTEGER UNIQUE NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
            role VARCHAR(20) NOT NULL DEFAULT 'customer',
            phone VARCHAR(20) DEFAULT '',
            address TEXT DEFAULT '',
            city VARCHAR(100) DEFAULT '',
            postal_code VARCHAR(20) DEFAULT '',
            date_of_birth DATE NULL,
            created TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX users_userprofile_user_id_idx ON users_userprofile(user_id);
        """

        try:
            with connection.cursor() as cursor:
                cursor.execute(sql)
            self.stdout.write(self.style.SUCCESS('Таблица UserProfile успешно создана'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка: {e}'))