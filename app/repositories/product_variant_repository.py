

from sqlalchemy.orm import Session

from app.models.product import ProductVariant

# products/ variants are a hotsppot for an ecommerce feature,
# so there definitely be more utily fetches or mutations present here


class ProductVariantRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self):
        return self.db.query(ProductVariant).all()

    def get_by_id(self, variant_id: int):
        return self.db.query(ProductVariant).filter(
            ProductVariant.id == variant_id).first()

    def get_by_product_id(self, product_id: int):
        return self.db.query(ProductVariant).filter(
            ProductVariant.product_id == product_id).all()

    def create(self, variant: ProductVariant):
        self.db.add(variant)
        self.db.commit()
        self.db.refresh(variant)
        return variant

    def update(self, variant: ProductVariant):
        self.db.merge(variant)
        self.db.commit()
        self.db.refresh(variant)
        return variant

    def delete(self, variant_id: int):
        variant = self.db.query(ProductVariant).filter(
            ProductVariant.id == variant_id).first()
        if variant:
            self.db.delete(variant)
            self.db.commit()
        return variant
