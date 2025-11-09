

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.types import Variant

from app.auth.auth import require_admin
from app.database import get_db
from app.models.product import ProductVariant
from app.repositories.product_variant_repository import ProductVariantRepository
from app.schemas import ProductVariantCreate, ProductVariantResponse, ProductVariantUpdate

# we can start the variants router from /products/{product_id}/variants
# but since the IDs of variants are unique, we should not need to always
# provide the product ID to perform read,update, delete operations


productVariantsRouter = APIRouter(prefix="/variants")


# probably not a much useful endpoint?
@productVariantsRouter.get("/", response_model=list[ProductVariantResponse])
def get_all_variants(db: Session = Depends(get_db)):
    return ProductVariantRepository(db).get_all()


@productVariantsRouter.get("/{variant_id}", response_model=ProductVariantResponse)
def get_variant(variant_id: int, db: Session = Depends(get_db)):
    variant = ProductVariantRepository(db).get_by_id(variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    return variant


@productVariantsRouter.post("/", response_model=ProductVariantResponse)
def create_variant(
    variant_data: ProductVariantCreate,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
):
    variant = ProductVariant(
        color=variant_data.color,
        size=variant_data.size,
        image_url=variant_data.image_url,
        price=variant_data.price,
        in_stock=variant_data.in_stock,
        product_id=variant_data.product_id
    )
    return ProductVariantRepository(db).create(variant=variant)


@productVariantsRouter.put("/{variant_id}", response_model=ProductVariantResponse)
def update_variant(
    variant_id: int,
    variant_data: ProductVariantUpdate,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
):
    repository = ProductVariantRepository(db)
    variant = repository.get_by_id(variant_id)
    
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    
    # Update only the fields that are provided
    if variant_data.color is not None:
        variant.color = variant_data.color
    if variant_data.size is not None:
        variant.size = variant_data.size
    if variant_data.image_url is not None:
        variant.image_url = variant_data.image_url
    if variant_data.price is not None:
        variant.price = variant_data.price
    if variant_data.in_stock is not None:
        variant.in_stock = variant_data.in_stock
    
    repository.update(variant)
    return variant


@productVariantsRouter.delete("/{variant_id}")
def delete_variant(
    variant_id: int,
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin),
):
    repository = ProductVariantRepository(db)
    variant = repository.delete(variant_id)
    
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    
    return {"message": "Product variant deleted successfully", "id": variant_id}
