from typing import List, Optional
from sqlalchemy.orm import Session
import redis
import json
import time

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas import ProductCreate, ProductUpdate


class ProductService:
    PRODUCTS_CACHE_KEY = "products:all"
    CACHE_TTL = 300

    def __init__(self, db: Session, redis_client: redis.Redis):
        self.repository = ProductRepository(db)
        self.redis_client = redis_client

    def get_all_products(self, bypass_cache: bool = False) -> List[Product]:
        start_time = time.perf_counter()

        # Try cache first (unless bypass_cache is True)
        if not bypass_cache:
            try:
                cached_products = self.redis_client.get(self.PRODUCTS_CACHE_KEY)
                if cached_products:
                    products_data = json.loads(cached_products)
                    elapsed = time.perf_counter() - start_time
                    print(
                        f"Fetched all products from cache in {elapsed:.4f} seconds")
                    return products_data
            except Exception as e:
                print(f"Redis error: {e}")

        # Get from database
        products = self.repository.get_all()

        # Cache the results (only if not bypassing cache)
        if not bypass_cache:
            self._cache_products_list(products)

        elapsed = time.perf_counter() - start_time
        source = "database (cache bypassed)" if bypass_cache else "database"
        print(f"Fetched all products from {source} in {elapsed:.4f} seconds")

        return products

    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        return self.repository.get_by_id(product_id)

    def create_product(self, product_data: ProductCreate) -> Product:
        product = Product(
            name=product_data.name,
            description=product_data.description,
            guaranteed=product_data.guaranteed
        )

        created_product = self.repository.create(product)

        self._invalidate_products_cache()

        return created_product

    def update_product(self, product_id: int, product_data: ProductUpdate) -> Optional[Product]:
        product = self.repository.get_by_id(product_id)

        if not product:
            return None

        # Update only provided fields
        if product_data.name is not None:
            product.name = product_data.name
        if product_data.description is not None:
            product.description = product_data.description
        if product_data.guaranteed is not None:
            product.guaranteed = product_data.guaranteed

        self.repository.update(product)

        # Invalidate cache
        self._invalidate_products_cache()

        return product

    def delete_product(self, product_id: int) -> Optional[Product]:
        """
        Delete a product and invalidate relevant caches.
        Returns the deleted product if found, None otherwise.
        """
        product = self.repository.delete(product_id)

        if product:
            # Invalidate cache
            self._invalidate_products_cache()

        return product

    #  helpers

    def _cache_products_list(self, products: List[Product]):
        try:
            products_dict = [
                {
                    "id": p.id,
                    "name": p.name,
                    "description": p.description,
                    "guaranteed": p.guaranteed
                }
                for p in products
            ]
            self.redis_client.setex(
                self.PRODUCTS_CACHE_KEY,
                self.CACHE_TTL,
                json.dumps(products_dict)
            )
        except Exception as e:
            print(f"Failed to cache products: {e}")

    def _invalidate_products_cache(self):
        try:
            self.redis_client.delete(self.PRODUCTS_CACHE_KEY)
        except Exception as e:
            print(f"Failed to invalidate products cache: {e}")
