from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.auth import require_admin
from app.database import get_db
from app.services.product_variant_service import ProductVariantService
from app.schemas import ProductVariantCreate, ProductVariantResponse, ProductVariantUpdate

# we can start the variants router from /products/{product_id}/variants
# but since the IDs of variants are unique, we should not need to always
# provide the product ID to perform read,update, delete operations


productVariantsRouter = APIRouter(prefix="/variants")


def get_variant_service(db: Session = Depends(get_db)) -> ProductVariantService:
    return ProductVariantService(db)


# probably not a much useful endpoint?
@productVariantsRouter.get("/", response_model=list[ProductVariantResponse])
def get_all_variants(service: ProductVariantService = Depends(get_variant_service)):
    return service.get_all_variants()


@productVariantsRouter.get("/{variant_id}", response_model=ProductVariantResponse)
def get_variant(
    variant_id: int,
    service: ProductVariantService = Depends(get_variant_service)
):
    variant = service.get_variant_by_id(variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    return variant


@productVariantsRouter.post("/", response_model=ProductVariantResponse)
def create_variant(
    variant_data: ProductVariantCreate,
    service: ProductVariantService = Depends(get_variant_service),
    token: dict = Depends(require_admin)
):
    return service.create_variant(variant_data)


@productVariantsRouter.put("/{variant_id}", response_model=ProductVariantResponse)
def update_variant(
    variant_id: int,
    variant_data: ProductVariantUpdate,
    service: ProductVariantService = Depends(get_variant_service),
    token: dict = Depends(require_admin)
):
    variant = service.update_variant(variant_id, variant_data)
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    return variant


@productVariantsRouter.delete("/{variant_id}")
def delete_variant(
    variant_id: int,
    service: ProductVariantService = Depends(get_variant_service),
    token: dict = Depends(require_admin)
):
    variant = service.delete_variant(variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    return {"message": "Product variant deleted successfully", "id": variant_id}
