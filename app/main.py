from contextlib import asynccontextmanager
from typing import Union
from fastapi import APIRouter, Depends, FastAPI
from sqlalchemy.orm import Session
from starlette.types import Lifespan
from app.database import Base, SessionLocal, engine, get_db
from app.models.product import Product, ProductVariant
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


def seed_database():
    """Populate database with initial data"""
    db = SessionLocal()
    try:
        # Check if data already exists
        existing_products = db.query(Product).count()
        if existing_products > 0:
            print("Database already seeded, skipping...")
            return

        # Create sample products
        product1 = Product(
            name="Classic T-Shirt",
            description="Comfortable cotton t-shirt",
            guaranteed=True
        )
        product2 = Product(
            name="Denim Jeans",
            description="Classic fit denim jeans",
            guaranteed=False
        )

        db.add_all([product1, product2])
        db.flush()  # Get IDs for products

        # Create product variants
        variants = [
            ProductVariant(
                product_id=product1.id,
                color="Red",
                size="M",
                image_url="https://xcdn.next.co.uk/common/items/default/default/itemimages/3_4Ratio/product/lge/C83639s5.jpg?im=Resize,width=750",
                price=1999,  # $19.99
                in_stock=True
            ),
            ProductVariant(
                product_id=product1.id,
                color="Blue",
                size="L",
                image_url="https://xcdn.next.co.uk/common/items/default/default/itemimages/3_4Ratio/product/lge/C83639s5.jpg?im=Resize,width=750",
                price=1999,
                in_stock=True
            ),
            ProductVariant(
                product_id=product2.id,
                color="Dark Blue",
                size="32",
                image_url="https://xcdn.next.co.uk/common/items/default/default/itemimages/3_4Ratio/product/lge/C83639s5.jpg?im=Resize,width=750",
                price=4999,  # $49.99
                in_stock=False
            ),
        ]

        db.add_all(variants)
        db.commit()
        print("Database seeded successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()
