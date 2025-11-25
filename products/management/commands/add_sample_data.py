from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Product, Category
from django.core.files.base import ContentFile
import os

User = get_user_model()


class Command(BaseCommand):
    help = 'Add sample products and sellers to the database'

    def handle(self, *args, **options):
        # First, create some categories
        categories_data = [
            {'name': 'Fruits', 'description': 'Fresh organic fruits', 'icon': 'fas fa-apple-alt'},
            {'name': 'Vegetables', 'description': 'Organic vegetables', 'icon': 'fas fa-carrot'},
            {'name': 'Dairy & Eggs', 'description': 'Fresh dairy products and eggs', 'icon': 'fas fa-egg'},
            {'name': 'Bakery', 'description': 'Fresh baked goods', 'icon': 'fas fa-bread-slice'},
            {'name': 'Pantry', 'description': 'Dry goods and staples', 'icon': 'fas fa-warehouse'},
            {'name': 'Beverages', 'description': 'Drinks and juices', 'icon': 'fas fa-wine-bottle'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'icon': cat_data['icon']
                }
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {cat_data["name"]}'))

        # Create sample sellers
        sellers_data = [
            {
                'username': 'organic_farms',
                'email': 'organic@example.com',
                'password': 'testpass123',
                'role': 'seller',
                'company': 'Organic Farms Inc.',
                'eco_points': 150,
                'carbon_saved': 25.5
            },
            {
                'username': 'eco_goods',
                'email': 'eco@example.com',
                'password': 'testpass123',
                'role': 'seller',
                'company': 'Eco Goods Co.',
                'eco_points': 200,
                'carbon_saved': 18.2
            },
            {
                'username': 'green_harvest',
                'email': 'green@example.com',
                'password': 'testpass123',
                'role': 'seller',
                'company': 'Green Harvest',
                'eco_points': 175,
                'carbon_saved': 32.7
            },
        ]

        created_sellers = []
        for seller_data in sellers_data:
            user, created = User.objects.get_or_create(
                username=seller_data['username'],
                defaults={
                    'email': seller_data['email'],
                    'role': seller_data['role'],
                    'eco_points': seller_data['eco_points'],
                    'carbon_saved': seller_data['carbon_saved'],
                    'is_staff': True
                }
            )
            if created:
                user.set_password(seller_data['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created seller: {seller_data["company"]}'))
            created_sellers.append(user)

        # Sample products data - updated to match your Product model
        sample_products = [
            {
                'title': 'Organic Apples',
                'description': 'Fresh organic apples from local farms. Crisp and delicious! Perfect for snacking or baking.',
                'price': 4.99,
                'category': categories['Fruits'],
                'seller': created_sellers[0],
                'eco_verified': True,
                'eco_score': 8.5,
                'carbon_footprint_saved': 2.3,
                'is_organic': True,
                'is_recycled': False,
                'is_biodegradable': True
            },
            {
                'title': 'Free Range Eggs',
                'description': 'Farm fresh free-range eggs from happy chickens. Rich in flavor and nutrients.',
                'price': 6.99,
                'category': categories['Dairy & Eggs'],
                'seller': created_sellers[0],
                'eco_verified': True,
                'eco_score': 9.0,
                'carbon_footprint_saved': 1.8,
                'is_organic': True,
                'is_recycled': False,
                'is_biodegradable': True
            },
            {
                'title': 'Organic Spinach',
                'description': 'Fresh organic spinach packed with nutrients. Great for salads and cooking.',
                'price': 3.49,
                'category': categories['Vegetables'],
                'seller': created_sellers[1],
                'eco_verified': True,
                'eco_score': 8.2,
                'carbon_footprint_saved': 1.5,
                'is_organic': True,
                'is_recycled': False,
                'is_biodegradable': True
            },
            {
                'title': 'Artisanal Sourdough Bread',
                'description': 'Handmade sourdough bread baked daily using traditional methods.',
                'price': 5.99,
                'category': categories['Bakery'],
                'seller': created_sellers[1],
                'eco_verified': True,
                'eco_score': 7.8,
                'carbon_footprint_saved': 1.2,
                'is_organic': True,
                'is_recycled': False,
                'is_biodegradable': True
            },
            {
                'title': 'Local Raw Honey',
                'description': 'Pure raw honey from local beekeepers. Unprocessed and full of natural enzymes.',
                'price': 12.99,
                'category': categories['Pantry'],
                'seller': created_sellers[2],
                'eco_verified': True,
                'eco_score': 9.2,
                'carbon_footprint_saved': 3.1,
                'is_organic': True,
                'is_recycled': True,
                'is_biodegradable': True
            },
            {
                'title': 'Organic Carrots',
                'description': 'Sweet organic carrots, perfect for cooking or snacking. Rich in beta-carotene.',
                'price': 2.99,
                'category': categories['Vegetables'],
                'seller': created_sellers[2],
                'eco_verified': True,
                'eco_score': 8.0,
                'carbon_footprint_saved': 1.4,
                'is_organic': True,
                'is_recycled': False,
                'is_biodegradable': True
            },
            {
                'title': 'Recycled Paper Notebook',
                'description': 'Eco-friendly notebook made from 100% recycled paper. Perfect for notes and sketches.',
                'price': 8.99,
                'category': categories['Pantry'],
                'seller': created_sellers[1],
                'eco_verified': True,
                'eco_score': 9.5,
                'carbon_footprint_saved': 4.2,
                'is_organic': False,
                'is_recycled': True,
                'is_biodegradable': True
            },
            {
                'title': 'Bamboo Toothbrush',
                'description': 'Sustainable bamboo toothbrush with biodegradable bristles. Plastic-free alternative.',
                'price': 3.49,
                'category': categories['Pantry'],
                'seller': created_sellers[2],
                'eco_verified': True,
                'eco_score': 9.8,
                'carbon_footprint_saved': 5.1,
                'is_organic': False,
                'is_recycled': False,
                'is_biodegradable': True
            }
        ]

        # Create products
        for product_data in sample_products:
            product, created = Product.objects.get_or_create(
                title=product_data['title'],
                seller=product_data['seller'],
                defaults=product_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created product: {product_data["title"]} - ${product_data["price"]}'))

        self.stdout.write(self.style.SUCCESS('Successfully added sample data!'))
        self.stdout.write(
            self.style.SUCCESS(f'Created {len(created_sellers)} sellers and {len(sample_products)} products'))