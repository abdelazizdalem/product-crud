from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.product import ProductVariant
from app.repositories.product_variant_repository import ProductVariantRepository
from app.schemas import ProductVariantCreate, ProductVariantUpdate


class ProductVariantService:
    
    def __init__(self, db: Session):
        self.repository = ProductVariantRepository(db)
    
    def get_all_variants(self) -> List[ProductVariant]:
        return self.repository.get_all()
    
    def get_variant_by_id(self, variant_id: int) -> Optional[ProductVariant]:
        return self.repository.get_by_id(variant_id)
    
    def get_variants_by_product_id(self, product_id: int) -> List[ProductVariant]:
        return self.repository.get_by_product_id(product_id)
    
    def create_variant(self, variant_data: ProductVariantCreate) -> ProductVariant:
        variant = ProductVariant(
            color=variant_data.color,
            size=variant_data.size,
            image_url=variant_data.image_url,
            price=variant_data.price,
            in_stock=variant_data.in_stock,
            product_id=variant_data.product_id
        )
        
        return self.repository.create(variant)
    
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

