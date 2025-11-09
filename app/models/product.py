from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    # name could also be a translation key for i18n
    description = Column(String)
    guaranteed = Column(Boolean, nullable=False)
    # relationship
    variants = relationship("ProductVariant", back_populates="product")

    def __init__(self, name: str, description: str | None = None, guaranteed: bool = False):
        self.name = name
        self.descriprtion = description
        self.guaranteed = guaranteed


class ProductVariant(Base):
    __tablename__ = "product_variants"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    # Possible to create dedicated tables for indiivdual attributes or to generialize attributes implementation
    color = Column(String, nullable=False)
    size = Column(String, nullable=False)
    image_url = Column(String)
    # possible to add images as its own database table to know if other variants reference same image,
    # this way we know exactly at which point we can delete an image from CDN
    price = Column(Integer)
    # price in cents, possible to use a numeric or have more careful consideration if multi currency/ coupons etc
    in_stock = Column(Boolean, nullable=False)

    def __init__(self, product_id: int,

                 color: str,
                 size: str,
                 image_url: str = None,
                 price: int = 0,
                 in_stock: bool = True
                 ):
        self.product_id = product_id
        self.color = color
        self.size = size
        self.image_url = image_url
        self.price = price
        self.in_stock = in_stock

    # relationships
    product = relationship("Product", back_populates="variants")
    # unique attribute + product
    __table_args__ = (UniqueConstraint("product_id", "color",
                      "size", name="unique_product_attributes"),)

# it is possible to add SKU or put guarantee at this level, but all this depends on the real acceptance criteria
