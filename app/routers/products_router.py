from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.auth.auth import require_admin
from app.database import get_db
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.routers.product_variants_router import productVariantsRouter
from app.schemas import ProductResponse
from app.schemas import ProductCreate, ProductUpdate
from app.redis_client import get_redis
import redis
import json

# I prefer to name files such as here
# products_router instead of products
# so that they are easier to recognize when using CTRL+P file search

productsRouter = APIRouter(prefix="/products")

PRODUCTS_CACHE_KEY = "products:all"

CACHE_TTL = 300


@productsRouter.get("/", response_model=list[ProductResponse])
def get_products(
    db: Session = Depends(get_db),
    redis_client: redis.Redis = Depends(get_redis)
):
    # try get from cache first
    try:
        cached_products = redis_client.get(PRODUCTS_CACHE_KEY)
        if cached_products:
            products_data = json.loads(cached_products)
            return [ProductResponse(**product) for product in products_data]
    except Exception as e:
        print(f"Redis error: {e}")

    # Get from database
    products = ProductRepository(db).get_all()

    # Cache the results
    try:
        # Convert SQLAlchemy objects to dicts for JSON serialization
        products_dict = [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "guaranteed": p.guaranteed
            }
            for p in products
        ]
        redis_client.setex(
            PRODUCTS_CACHE_KEY,
            CACHE_TTL,
            json.dumps(products_dict)
        )
    except Exception as e:
        print(f"Failed to cache products: {e}")

    return products


@productsRouter.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return ProductRepository(db).get_by_id(product_id)


@productsRouter.post("/", response_model=ProductResponse)
def create_product(
    product_data:  ProductCreate,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
    redis_client: redis.Redis = Depends(get_redis)
):
    product = Product(
        name=product_data.name,
        description=product_data.description,
        guaranteed=product_data.guaranteed
    )
    responseProduct = ProductRepository(db).create(product)

    # Invalidate cache
    try:
        redis_client.delete(PRODUCTS_CACHE_KEY)
    except Exception as e:
        print(f"Failed to invalidate cache: {e}")

    return responseProduct


@productsRouter.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
    redis_client: redis.Redis = Depends(get_redis)
):
    repository = ProductRepository(db)
    product = repository.get_by_id(product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Update only the fields that are provided
    if product_data.name is not None:
        product.name = product_data.name
    if product_data.description is not None:
        product.description = product_data.description
    if product_data.guaranteed is not None:
        product.guaranteed = product_data.guaranteed

    repository.update(product)

    # Invalidate cache
    try:
        redis_client.delete(PRODUCTS_CACHE_KEY)
    except Exception as e:
        print(f"Failed to invalidate cache: {e}")

    return product


@productsRouter.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
    redis_client: redis.Redis = Depends(get_redis)
):
    repository = ProductRepository(db)
    product = repository.delete(product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Invalidate cache
    try:
        redis_client.delete(PRODUCTS_CACHE_KEY)
    except Exception as e:
        print(f"Failed to invalidate cache: {e}")

    return {"message": "Product deleted successfully", "id": product_id}
