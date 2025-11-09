from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.auth.auth import require_admin
from app.database import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas import ProductResponse

# I prefer to name files such as here
# products_router instead of products
# so that they are easier to recognize when using CTRL+P file search

productsRouter = APIRouter(prefix="/products")


@productsRouter.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    # for a store, we need an image
    # so we can create a view that attaches one of the variants images here
    # Also ofc this typically would also have filters and pagination
    return ProductRepository(db).get_all()


@productsRouter.get("/{product_id}", response_model=ProductResponse)
def get_product(db: Session = Depends(get_db)):
    return ""


@productsRouter.post("/")
def create_product(
    db: Session = Depends(get_db),
    token: dict = Depends(require_admin)
):

    return ""
