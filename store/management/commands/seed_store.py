from decimal import Decimal

from django.core.management.base import BaseCommand

from store.models import Category, Product


SAMPLE_CATEGORIES = [
    ("Electronics", "Audio gear, desk hardware, and everyday tech essentials."),
    ("Apparel", "Minimalist clothing and durable everyday basics."),
    ("Home & Desk", "Clean workspace accessories and ceramic essentials."),
    ("Bags & Carry", "Weatherproof backpacks, slings, and travel organizers."),
]

SAMPLE_PRODUCTS = [
    {
        "category": "Electronics",
        "name": "Mechanical Keyboard 75%",
        "sku": "EL-KB-075",
        "price": Decimal("899.00"),
        "stock": 18,
        "description": "Compact 75% hot-swappable mechanical keyboard with aluminum frame and PBT keycaps.",
    },
    {
        "category": "Electronics",
        "name": "Wireless ANC Headphones",
        "sku": "EL-HD-210",
        "price": Decimal("999.00"),
        "stock": 12,
        "description": "Over-ear active noise cancelling headphones with 35-hour battery life.",
    },
    {
        "category": "Electronics",
        "name": "USB-C GaN Charger 65W",
        "sku": "EL-CH-065",
        "price": Decimal("499.00"),
        "stock": 30,
        "description": "Dual-port compact 65W GaN fast charger for laptops, tablets, and phones.",
    },
    {
        "category": "Electronics",
        "name": "Ergonomic Wireless Mouse",
        "sku": "EL-MS-040",
        "price": Decimal("399.00"),
        "stock": 22,
        "description": "Sculpted matte graphite wireless mouse with multi-device Bluetooth and silent clicks.",
    },
    {
        "category": "Electronics",
        "name": "Portable Bluetooth Speaker",
        "sku": "EL-SP-010",
        "price": Decimal("749.00"),
        "stock": 19,
        "description": "Compact IPX5 splash-proof wireless speaker with 12-hour playtime and rich bass.",
    },
    {
        "category": "Electronics",
        "name": "Creator Prime Camera Lens",
        "sku": "EL-WC-030",
        "price": Decimal("899.00"),
        "stock": 14,
        "description": "Fast manual prime lens kit for crisp desk video calls, product photography, and streaming.",
    },
    {
        "category": "Apparel",
        "name": "Heavyweight Cotton Hoodie",
        "sku": "AP-HD-400",
        "price": Decimal("699.00"),
        "stock": 25,
        "description": "400gsm brushed organic cotton pullover hoodie in charcoal.",
    },
    {
        "category": "Apparel",
        "name": "Merino Crew Socks (3-Pack)",
        "sku": "AP-SK-003",
        "price": Decimal("199.00"),
        "stock": 40,
        "description": "Breathable cushioned merino wool crew socks for year-round comfort.",
    },
    {
        "category": "Apparel",
        "name": "Relaxed Supima Cotton Tee",
        "sku": "AP-TS-220",
        "price": Decimal("299.00"),
        "stock": 35,
        "description": "220gsm combed Supima cotton crew-neck t-shirt in sage green.",
    },
    {
        "category": "Apparel",
        "name": "Washed Twill Baseball Cap",
        "sku": "AP-CP-015",
        "price": Decimal("249.00"),
        "stock": 28,
        "description": "Garment-washed slate navy cotton twill 6-panel cap with brass strap clasp.",
    },
    {
        "category": "Apparel",
        "name": "Classic Denim Jacket",
        "sku": "AP-JN-310",
        "price": Decimal("999.00"),
        "stock": 11,
        "description": "Mid-weight indigo washed cotton denim trucker jacket with metal shank buttons.",
    },
    {
        "category": "Apparel",
        "name": "Heather Grey Snapback Cap",
        "sku": "AP-BG-090",
        "price": Decimal("299.00"),
        "stock": 34,
        "description": "Structured heather grey cotton-blend snapback cap with breathable back panels.",
    },
    {
        "category": "Home & Desk",
        "name": "Walnut Monitor Stand",
        "sku": "HD-MS-101",
        "price": Decimal("799.00"),
        "stock": 10,
        "description": "Solid American walnut desk shelf with under-stand storage clearance.",
    },
    {
        "category": "Home & Desk",
        "name": "Matte Ceramic Pour-Over Set",
        "sku": "HD-CF-012",
        "price": Decimal("449.00"),
        "stock": 15,
        "description": "Hand-glazed stoneware dripper and carafe for clean morning coffee.",
    },
    {
        "category": "Home & Desk",
        "name": "Minimalist LED Desk Lamp",
        "sku": "HD-LP-080",
        "price": Decimal("599.00"),
        "stock": 14,
        "description": "Anodized aluminum task lamp with stepless dimming and warm-to-daylight presets.",
    },
    {
        "category": "Home & Desk",
        "name": "Insulated Steel Tumbler 500ml",
        "sku": "HD-TM-050",
        "price": Decimal("349.00"),
        "stock": 32,
        "description": "Double-wall vacuum insulated matte slate travel tumbler keeps drinks hot for 8 hours.",
    },
    {
        "category": "Home & Desk",
        "name": "Hardcover Dotted Notebook",
        "sku": "HD-NB-120",
        "price": Decimal("249.00"),
        "stock": 45,
        "description": "A5 lay-flat 120gsm fountain-pen friendly dotted journal with ribbon bookmark.",
    },
    {
        "category": "Home & Desk",
        "name": "Ceramic Desk Planter Pot",
        "sku": "HD-PL-018",
        "price": Decimal("399.00"),
        "stock": 20,
        "description": "Minimalist stoneware planter pot with bamboo drainage saucer for succulents.",
    },
    {
        "category": "Bags & Carry",
        "name": "Commuter Backpack 24L",
        "sku": "BG-BP-024",
        "price": Decimal("849.00"),
        "stock": 16,
        "description": "Weatherproof ballistic nylon 24L backpack with suspended 16-inch laptop sleeve.",
    },
    {
        "category": "Bags & Carry",
        "name": "Everyday Crossbody Tech Sling",
        "sku": "BG-SL-006",
        "price": Decimal("499.00"),
        "stock": 20,
        "description": "Compact 6L water-resistant sling bag with quick-release magnetic buckle.",
    },
    {
        "category": "Bags & Carry",
        "name": "Structured Tech Organizer Pouch",
        "sku": "BG-PO-004",
        "price": Decimal("299.00"),
        "stock": 26,
        "description": "Clamshell tech kit with elastic loops and mesh pockets for chargers and SSDs.",
    },
    {
        "category": "Bags & Carry",
        "name": "Heavy Canvas Tote Bag",
        "sku": "BG-TT-016",
        "price": Decimal("399.00"),
        "stock": 30,
        "description": "16oz natural cotton canvas everyday carryall with reinforced webbing handles.",
    },
    {
        "category": "Bags & Carry",
        "name": "Padded 14-Inch Laptop Sleeve",
        "sku": "BG-LS-014",
        "price": Decimal("549.00"),
        "stock": 18,
        "description": "Water-repellent zippered laptop sleeve with soft fleece interior lining.",
    },
    {
        "category": "Bags & Carry",
        "name": "Minimalist Leather Bifold Wallet",
        "sku": "BG-WL-002",
        "price": Decimal("599.00"),
        "stock": 24,
        "description": "Slim full-grain leather bifold wallet with 6 card slots and RFID lining.",
    },
]


class Command(BaseCommand):
    """Populate sample categories and products idempotently."""

    help = "Seed the database with sample e-commerce categories and products."

    def add_arguments(self, parser):
        parser.add_argument(
            "--refresh",
            action="store_true",
            help="Update existing seeded products with the latest sample prices and descriptions.",
        )

    def handle(self, *args, **options):
        refresh = options.get("refresh", False)
        categories_by_name = {}
        for name, description in SAMPLE_CATEGORIES:
            category, _ = Category.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            categories_by_name[name] = category

        created_count = 0
        updated_count = 0
        for item in SAMPLE_PRODUCTS:
            defaults = {
                "category": categories_by_name[item["category"]],
                "name": item["name"],
                "price": item["price"],
                "stock": item["stock"],
                "description": item["description"],
                "is_active": True,
            }
            if refresh:
                _, created = Product.objects.update_or_create(
                    sku=item["sku"],
                    defaults=defaults,
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1
            else:
                _, created = Product.objects.get_or_create(
                    sku=item["sku"],
                    defaults=defaults,
                )
                if created:
                    created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {len(categories_by_name)} categories, {created_count} created, {updated_count} updated."
            )
        )
