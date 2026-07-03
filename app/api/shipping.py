from fastapi import APIRouter
import logging
from app.services import shipping_service

router = APIRouter(prefix="/shipping", tags=["Shipping"])
logger = logging.getLogger(__name__)

@router.get("/quote-slow")
def quote_slow(zip: str, weight: float):
    return shipping_service.get_shipping_quote_with_timeout(zip, weight)

@router.get("/verify-address")
def verify(address: str, postal_code: str):
    return shipping_service.verify_address(address, postal_code)
