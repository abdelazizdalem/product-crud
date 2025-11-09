from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import redis

from app.auth.auth import require_admin
from app.database import get_db
from app.redis_client import get_redis
from app.services.product_service import ProductService
from app.schemas import ProductResponse, ProductCreate, ProductUpdate

# I prefer to name files such as here
# products_router instead of products
# so that they are easier to recognize when using CTRL+P file search

productsRouter = APIRouter(prefix="/products")


def get_product_service(
    db: Session = Depends(get_db),
    redis_client: redis.Redis = Depends(get_redis)
) -> ProductService:
    return ProductService(db, redis_client)


@productsRouter.get("/", response_model=list[ProductResponse])
def get_products(
    bypass_cache: bool = False,
    service: ProductService = Depends(get_product_service)
):
    return service.get_all_products(bypass_cache=bypass_cache)


@productsRouter.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    product = service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@productsRouter.post("/", response_model=ProductResponse)
def create_product(
    product_data: ProductCreate,
    service: ProductService = Depends(get_product_service),
    token: dict = Depends(require_admin)
):
    return service.create_product(product_data)


@productsRouter.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    service: ProductService = Depends(get_product_service),
    token: dict = Depends(require_admin)
):
    product = service.update_product(product_id, product_data)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@productsRouter.delete("/{product_id}")
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    token: dict = Depends(require_admin)
):
    product = service.delete_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully", "id": product_id}
