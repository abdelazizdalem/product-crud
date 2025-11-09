from contextlib import asynccontextmanager
from typing import Union
from fastapi import APIRouter, Depends, FastAPI
from sqlalchemy.orm import Session
from starlette.types import Lifespan
from app.database import Base, SessionLocal, engine, get_db
from app.models.product import Product, ProductVariant
from app.routers.product_variants_router import productVariantsRouter
from app.routers.products_router import productsRouter


@asynccontextmanager
async def ctx(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield
    pass


app = FastAPI(lifespan=ctx)


@app.get("/")
def HelloWorld():
    return {"hello": "world"}


app.include_router(productsRouter)
app.include_router(productVariantsRouter)


# populate with 10k products
def seed_database():
    import random
    import string

    db = SessionLocal()

    categories = [
        "T-Shirt", "Jeans", "Sneakers", "Jacket", "Hoodie",
        "Shorts", "Dress", "Sweater", "Boots", "Sandals",
        "Coat", "Skirt", "Blazer", "Polo", "Pants"
    ]

    adjectives = [
        "Classic", "Premium", "Vintage", "Modern", "Urban", "Casual", "Elegant",
        "Sport", "Luxury", "Basic", "Designer", "Trendy", "Comfortable", "Stylish"
    ]

    description_templates = [
        "High quality {} perfect for everyday wear. Made with premium materials.",
        "Stylish {} that combines comfort with modern design.",
        "Premium {} crafted with attention to detail. A must-have item.",
        "Versatile {} suitable for any occasion. Made to last.",
        "Contemporary {} with classic styling. Designed for comfort."
    ]

    colors = ["Red", "Blue", "Green", "Black", "White", "Navy",
              "Gray", "Pink", "Yellow", "Purple", "Orange", "Brown"]
    sizes = ["XS", "S", "M", "L", "XL", "XXL",
             "28", "30", "32", "34", "36", "38"]
    sample_images = [
        "",
    ]

    try:
        existing_products = db.query(Product).count()
        if existing_products >= 10000:
            print(
                f"Database already has {existing_products} products, skipping...")
            return

        print("Starting to seed database with 10,000 products...")
        batch_size = 500
        products_to_create = 10000

        for batch_num in range(0, products_to_create, batch_size):
            products = []
            variants = []

            # Create products in this batch
            for i in range(batch_size):
                if batch_num + i >= products_to_create:
                    break

                category = random.choice(categories)
                adjective = random.choice(adjectives)
                description = random.choice(
                    description_templates).format(category.lower())

                product = Product(
                    name=f"{adjective} {category}",
                    description=description,
                    guaranteed=random.choice([True, False])
                )
                products.append(product)

            # Add products to get IDs
            db.add_all(products)
            db.flush()

            # Create 1-5 variants per product
            for product in products:
                num_variants = random.randint(1, 5)
                used_combinations = set()

                for _ in range(num_variants):
                    # Ensure unique color/size combinations
                    attempts = 0
                    while attempts < 10:
                        color = random.choice(colors)
                        size = random.choice(sizes)
                        combo = (color, size)

                        if combo not in used_combinations:
                            used_combinations.add(combo)
                            break
                        attempts += 1
                    else:
                        continue  # Skip if can't find unique combo

                    variant = ProductVariant(
                        product_id=product.id,
                        color=color,
                        size=size,
                        image_url=random.choice(sample_images),
                        price=random.randint(999, 19999),  # $9.99 to $199.99
                        in_stock=random.choice(
                            [True, True, True, False])  # 75% in stock
                    )
                    variants.append(variant)

            # Add variants
            db.add_all(variants)
            db.commit()

            progress = min(batch_num + batch_size, products_to_create)
            print(
                f"Progress: {progress}/{products_to_create} products created")

        print(
            f"Database seeded successfully with {products_to_create} products!")

        # Print statistics
        total_products = db.query(Product).count()
        total_variants = db.query(ProductVariant).count()
        print(f"Total products: {total_products}")
        print(f"Total variants: {total_variants}")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()
