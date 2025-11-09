from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.models.product import ProductVariant
from app.repositories.product_variant_repository import ProductVariantRepository
from app.repositories.product_repository import ProductRepository
from app.schemas import ProductVariantCreate, ProductVariantUpdate


class ProductVariantService:
    
    def __init__(self, db: Session):
        self.repository = ProductVariantRepository(db)
        self.product_repository = ProductRepository(db)
        self.db = db
    
    def get_all_variants(self) -> List[ProductVariant]:
        return self.repository.get_all()
    
    def get_variant_by_id(self, variant_id: int) -> Optional[ProductVariant]:
        return self.repository.get_by_id(variant_id)
    
    def get_variants_by_product_id(self, product_id: int) -> List[ProductVariant]:
        return self.repository.get_by_product_id(product_id)
    
    def create_variant(self, variant_data: ProductVariantCreate) -> ProductVariant:
        product = self.product_repository.get_by_id(variant_data.product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Product with id {variant_data.product_id} not found")
        
        variant = ProductVariant(
            color=variant_data.color,
            size=variant_data.size,
            image_url=variant_data.image_url,
            price=variant_data.price,
            in_stock=variant_data.in_stock,
            product_id=variant_data.product_id
        )
        
        try:
            return self.repository.create(variant)
        except IntegrityError as e:
            self.db.rollback()
            if "UNIQUE constraint failed" in str(e) or "unique_product_attributes" in str(e):
                raise HTTPException(
                    status_code=409, 
                    detail=f"A variant with color '{variant_data.color}' and size '{variant_data.size}' already exists for this product"
                )
            raise HTTPException(status_code=500, detail=f"Database integrity error: {str(e)}")
    
    def update_variant(
        self, 
        variant_id: int, 
        variant_data: ProductVariantUpdate
    ) -> Optional[ProductVariant]:
        variant = self.repository.get_by_id(variant_id)
        
        if not variant:
            return None
        
        # upda te only provided fields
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
        
        self.repository.update(variant)
        
        return variant
    
    def delete_variant(self, variant_id: int) -> Optional[ProductVariant]:
        return self.repository.delete(variant_id)

