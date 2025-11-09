from app.schemas.product_schema import ProductWithVariantsResponse
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional


class ProductVariantBase(BaseModel):
    # we can add validator logic to make sure color is a hex for example
    color: str = Field(..., min_length=1, max_length=7)
    size: str = Field(..., min_length=1, max_length=20)
    image_url: Optional[str] = Field(None, max_length=500)
    price: int = Field(..., gt=0)
    in_stock: bool = Field(...)


class ProductVariantCreate(ProductVariantBase):
    product_id: int = Field(..., gt=0)


class ProductVariantUpdate(BaseModel):
    color: Optional[str] = Field(None, min_length=1, max_length=50)
    size: Optional[str] = Field(None, min_length=1, max_length=20)
    image_url: Optional[str] = Field(None, max_length=500)
    price: Optional[int] = Field(None, gt=0)
    in_stock: Optional[bool] = None


class ProductVariantResponse(ProductVariantBase):
    id: int
    product_id: int

    model_config = ConfigDict(from_attributes=True)

