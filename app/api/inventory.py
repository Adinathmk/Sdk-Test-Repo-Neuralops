from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging
from app.core.database import get_db
from app.services import inventory_service

router = APIRouter(prefix="/inventory", tags=["Inventory"])
logger = logging.getLogger(__name__)

@router.post("/transfer")
def transfer(db: Session = Depends(get_db), from_id: str = "", to_id: str = "", quantity: int = 1):
    inventory_service.transfer_stock_between_products(db, from_id, to_id, quantity)
    return {"status": "transferred"}

@router.get("/by-sku/{sku}")
def by_sku(sku: str, db: Session = Depends(get_db)):
    product = inventory_service.get_product_by_sku_or_crash(db, sku)
    return {"id": product.id, "name": product.name}

@router.post("/bulk-discount")
def bulk_discount(products: list, discount_map: dict = {}):
    return {"products": inventory_service.apply_bulk_discount(products, discount_map)}

@router.post("/manifest")
def manifest(manifest_json: str):
    return inventory_service.parse_warehouse_manifest(manifest_json)
