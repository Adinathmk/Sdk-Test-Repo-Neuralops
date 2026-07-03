from fastapi import APIRouter
import logging
from app.services import payment_service

router = APIRouter(prefix="/payments", tags=["Payments"])
logger = logging.getLogger(__name__)

@router.post("/refund")
def refund(order_amount: float, refund_percentage: float):  # str is intentional — triggers TypeError bug
    return {"refund_amount": payment_service.refund_order(order_amount, refund_percentage)}

@router.post("/validate-cart")
def validate_cart(items: list):
    return {"first_price": payment_service.validate_cart_items(items)}
