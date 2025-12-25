import os
import django
from decimal import Decimal

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autoparts_store.settings')
django.setup()

from django.contrib.auth.models import User
from store.models import CarBrand, CarModel, Category, Product, ProductImage
from orders.models import Order, OrderItem


def create_test_data():
    print("Создание тестовых данных...")

    # Создаем суперпользователя если нет
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Создан суперпользователь: admin / admin123")

    # Создаем тестового пользователя
    if not User.objects.filter(username='testuser').exists():
        user = User.objects.create_user('testuser', 'user@example.com', 'test123')
        user.first_name = 'Иван'
        user.last_name = 'Тестов'
        user.save()
        print("Создан тестовый пользователь: testuser / test123")

    # Создаем марки автомобилей
    car_brands_data = [
        {'name': 'Toyota'},
        {'name': 'Volkswagen'},
        {'name': 'BMW'},
        {'name': 'Mercedes-Benz'},
        {'name': 'Audi'},
        {'name': 'Ford'},
        {'name': 'Hyundai'},
        {'name': 'Kia'},
        {'name': 'Lada'},
        {'name': 'Renault'},
    ]

    car_brands = {}
    for brand_data in car_brands_data:
        brand, created = CarBrand.objects.get_or_create(**brand_data)
        car_brands[brand.name] = brand
        if created:
            print(f"Создана марка: {brand.name}")

    # Создаем модели автомобилей
    car_models_data = [
        # Toyota
        {'brand': car_brands['Toyota'], 'name': 'Camry', 'production_years': '2012-2017', 'generation': 'XV50'},
        {'brand': car_brands['Toyota'], 'name': 'Corolla', 'production_years': '2014-2019', 'generation': 'E170'},
        {'brand': car_brands['Toyota'], 'name': 'RAV4', 'production_years': '2013-2018', 'generation': 'XA40'},

        # Volkswagen
        {'brand': car_brands['Volkswagen'], 'name': 'Golf', 'production_years': '2013-2020', 'generation': 'VII'},
        {'brand': car_brands['Volkswagen'], 'name': 'Passat', 'production_years': '2011-2015', 'generation': 'B7'},
        {'brand': car_brands['Volkswagen'], 'name': 'Tiguan', 'production_years': '2016-2021', 'generation': 'II'},

        # BMW
        {'brand': car_brands['BMW'], 'name': '3 Series', 'production_years': '2012-2019', 'generation': 'F30'},
        {'brand': car_brands['BMW'], 'name': '5 Series', 'production_years': '2010-2017', 'generation': 'F10'},
        {'brand': car_brands['BMW'], 'name': 'X5', 'production_years': '2013-2018', 'generation': 'F15'},

        # Mercedes-Benz
        {'brand': car_brands['Mercedes-Benz'], 'name': 'C-Class', 'production_years': '2014-2021',
         'generation': 'W205'},
        {'brand': car_brands['Mercedes-Benz'], 'name': 'E-Class', 'production_years': '2016-2023',
         'generation': 'W213'},

        # Audi
        {'brand': car_brands['Audi'], 'name': 'A4', 'production_years': '2015-2019', 'generation': 'B9'},
        {'brand': car_brands['Audi'], 'name': 'A6', 'production_years': '2011-2018', 'generation': 'C7'},

        # Ford
        {'brand': car_brands['Ford'], 'name': 'Focus', 'production_years': '2011-2018', 'generation': 'III'},
        {'brand': car_brands['Ford'], 'name': 'Mondeo', 'production_years': '2014-2022', 'generation': 'V'},

        # Hyundai
        {'brand': car_brands['Hyundai'], 'name': 'Solaris', 'production_years': '2010-2017', 'generation': 'RB'},
        {'brand': car_brands['Hyundai'], 'name': 'Tucson', 'production_years': '2015-2020', 'generation': 'TL'},

        # Kia
        {'brand': car_brands['Kia'], 'name': 'Rio', 'production_years': '2011-2017', 'generation': 'JB'},
        {'brand': car_brands['Kia'], 'name': 'Sportage', 'production_years': '2016-2021', 'generation': 'QL'},

        # Lada
        {'brand': car_brands['Lada'], 'name': 'Vesta', 'production_years': '2015-2020', 'generation': 'I'},
        {'brand': car_brands['Lada'], 'name': 'Granta', 'production_years': '2011-2018', 'generation': 'I'},
        {'brand': car_brands['Lada'], 'name': 'XRAY', 'production_years': '2016-2021', 'generation': 'I'},

        # Renault
        {'brand': car_brands['Renault'], 'name': 'Logan', 'production_years': '2014-2021', 'generation': 'II'},
        {'brand': car_brands['Renault'], 'name': 'Duster', 'production_years': '2010-2015', 'generation': 'I'},
    ]

    car_models = {}
    for model_data in car_models_data:
        model, created = CarModel.objects.get_or_create(**model_data)
        car_models[f"{model.brand.name} {model.name}"] = model
        if created:
            print(f"Создана модель: {model.brand.name} {model.name}")

    # Создаем категории
    categories_data = [
        {'name': 'Двигатель', 'slug': 'engine'},
        {'name': 'Тормозная система', 'slug': 'brakes'},
        {'name': 'Подвеска', 'slug': 'suspension'},
        {'name': 'Электрика', 'slug': 'electrics'},
        {'name': 'Фильтры', 'slug': 'filters'},
        {'name': 'Кузовные детали', 'slug': 'body'},
        {'name': 'Стеклоочистители', 'slug': 'wipers'},
        {'name': 'Освещение', 'slug': 'lighting'},
        {'name': 'Выпускная система', 'slug': 'exhaust'},
        {'name': 'Трансмиссия', 'slug': 'transmission'},
    ]

    categories = {}
    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(**cat_data)
        categories[category.name] = category
        if created:
            print(f"Создана категория: {category.name}")

    # Создаем товары
    products_data = [
        # Двигатель
        {
            'category': categories['Двигатель'],
            'name': 'Масляный фильтр',
            'slug': 'oil-filter-universal',
            'article': 'OF-001',
            'description': 'Качественный масляный фильтр для бензиновых и дизельных двигателей.',
            'price': Decimal('850.00'),
            'stock': 45,
            'compatible_cars': [car_models['Toyota Camry'], car_models['Toyota Corolla'], car_models['Volkswagen Golf']]
        },
        {
            'category': categories['Двигатель'],
            'name': 'Воздушный фильтр',
            'slug': 'air-filter-universal',
            'article': 'AF-001',
            'description': 'Воздушный фильтр салона с угольным элементом.',
            'price': Decimal('650.00'),
            'stock': 32,
            'compatible_cars': [car_models['Toyota Camry'], car_models['Lada Vesta'], car_models['Lada Granta']]
        },
        {
            'category': categories['Двигатель'],
            'name': 'Свечи зажигания',
            'slug': 'spark-plugs',
            'article': 'SP-001',
            'description': 'Иридиевые свечи зажигания для улучшенного воспламенения.',
            'price': Decimal('3200.00'),
            'stock': 18,
            'compatible_cars': [car_models['BMW 3 Series'], car_models['BMW 5 Series'], car_models['Audi A4']]
        },

        # Тормозная система
        {
            'category': categories['Тормозная система'],
            'name': 'Тормозные колодки передние',
            'slug': 'brake-pads-front',
            'article': 'BPF-001',
            'description': 'Передние тормозные колодки с низким уровнем шума и пыли.',
            'price': Decimal('2800.00'),
            'stock': 25,
            'compatible_cars': [car_models['Toyota Camry'], car_models['Volkswagen Passat'], car_models['Lada Vesta']]
        },
        {
            'category': categories['Тормозная система'],
            'name': 'Тормозные диски',
            'slug': 'brake-discs',
            'article': 'BD-001',
            'description': 'Вентилируемые тормозные диски повышенной износостойкости.',
            'price': Decimal('5200.00'),
            'stock': 15,
            'compatible_cars': [car_models['BMW 3 Series'], car_models['Volkswagen Golf'], car_models['Toyota RAV4']]
        },

        # Подвеска
        {
            'category': categories['Подвеска'],
            'name': 'Амортизатор передний',
            'slug': 'front-shock-absorber',
            'article': 'FSA-001',
            'description': 'Масляный амортизатор для комфортной езды.',
            'price': Decimal('4500.00'),
            'stock': 20,
            'compatible_cars': [car_models['Lada Granta'], car_models['Lada Vesta'], car_models['Renault Logan']]
        },
        {
            'category': categories['Подвеска'],
            'name': 'Стойка стабилизатора',
            'slug': 'stabilizer-link',
            'article': 'SL-001',
            'description': 'Стойка стабилизатора поперечной устойчивости.',
            'price': Decimal('1200.00'),
            'stock': 40,
            'compatible_cars': [car_models['Toyota Camry'], car_models['Volkswagen Passat'], car_models['BMW 5 Series']]
        },

        # Фильтры
        {
            'category': categories['Фильтры'],
            'name': 'Салонный фильтр',
            'slug': 'cabin-filter',
            'article': 'CF-001',
            'description': 'Угольный фильтр салона для очистки воздуха от аллергенов и запахов.',
            'price': Decimal('950.00'),
            'stock': 35,
            'compatible_cars': [car_models['Toyota Camry'], car_models['BMW 3 Series'], car_models['Volkswagen Golf']]
        },
        {
            'category': categories['Фильтры'],
            'name': 'Топливный фильтр',
            'slug': 'fuel-filter',
            'article': 'FF-001',
            'description': 'Топливный фильтр тонкой очистки для инжекторных двигателей.',
            'price': Decimal('1500.00'),
            'stock': 22,
            'compatible_cars': [car_models['Lada Vesta'], car_models['Lada Granta'], car_models['Renault Duster']]
        },

        # Освещение
        {
            'category': categories['Освещение'],
            'name': 'Лампа ближнего света H7',
            'slug': 'h7-headlight-bulb',
            'article': 'LB-H7',
            'description': 'Галогенная лампа H7 для ближнего света, 55W.',
            'price': Decimal('450.00'),
            'stock': 60,
            'compatible_cars': [car_models['Volkswagen Golf'], car_models['Volkswagen Passat'],
                                car_models['Toyota Corolla']]
        },
        {
            'category': categories['Освещение'],
            'name': 'Противотуманная фара',
            'slug': 'fog-light',
            'article': 'FL-001',
            'description': 'Комплект противотуманных фар с лампами.',
            'price': Decimal('3800.00'),
            'stock': 12,
            'compatible_cars': [car_models['Toyota RAV4'], car_models['BMW X5'], car_models['Volkswagen Tiguan']]
        },

        # Стеклоочистители
        {
            'category': categories['Стеклоочистители'],
            'name': 'Щетка стеклоочистителя 500mm',
            'slug': 'wiper-blade-500',
            'article': 'WB-500',
            'description': 'Каркасная щетка стеклоочистителя 500mm для водительской стороны.',
            'price': Decimal('850.00'),
            'stock': 50,
            'compatible_cars': [car_models['Toyota Camry'], car_models['BMW 5 Series'],
                                car_models['Mercedes-Benz E-Class']]
        },
        {
            'category': categories['Стеклоочистители'],
            'name': 'Щетка стеклоочистителя 400mm',
            'slug': 'wiper-blade-400',
            'article': 'WB-400',
            'description': 'Каркасная щетка стеклоочистителя 400mm для пассажирской стороны.',
            'price': Decimal('750.00'),
            'stock': 48,
            'compatible_cars': [car_models['Toyota Camry'], car_models['BMW 5 Series'],
                                car_models['Mercedes-Benz E-Class']]
        },
    ]

    for product_data in products_data:
        compatible_cars = product_data.pop('compatible_cars')
        product, created = Product.objects.get_or_create(
            article=product_data['article'],
            defaults=product_data
        )
        if created:
            product.compatible_cars.set(compatible_cars)
            print(f"Создан товар: {product.name} ({product.article})")

    # Создаем тестовые заказы
    user = User.objects.get(username='testuser')
    test_products = Product.objects.all()[:3]

    if not Order.objects.exists():
        order = Order.objects.create(
            user=user,
            first_name='Иван',
            last_name='Тестов',
            email='user@example.com',
            phone='+79161234567',
            address='ул. Примерная, д. 123, кв. 45',
            city='Москва',
            postal_code='123456',
            status='processing',
            paid=True,
            notes='Тестовый заказ'
        )

        for i, product in enumerate(test_products):
            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=i + 1
            )

        print(f"Создан тестовый заказ #{order.id}")

    print("\n" + "=" * 50)
    print("Тестовые данные успешно созданы!")
    print("=" * 50)
    print(f"Марок автомобилей: {CarBrand.objects.count()}")
    print(f"Моделей автомобилей: {CarModel.objects.count()}")
    print(f"Категорий: {Category.objects.count()}")
    print(f"Товаров: {Product.objects.count()}")
    print(f"Заказов: {Order.objects.count()}")
    print("\nДоступные учетные записи:")
    print("Админ: admin / admin123")
    print("Пользователь: testuser / test123")
    print("Админ-панель: http://127.0.0.1:8000/admin/")


if __name__ == '__main__':
    create_test_data()