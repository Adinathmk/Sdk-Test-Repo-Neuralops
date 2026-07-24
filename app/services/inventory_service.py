import logging
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.db_models import Product, Order
import uuid

logger = logging.getLogger(__name__)

def reserve_stock(db: Session, product_id: str, quantity: int, customer_id: str) -> Order:
    logger.info(f"Reserving stock: product={product_id} qty={quantity}")

    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise ValueError(f"Product {product_id} not found")

    # BUG: no check that quantity <= product.stock_quantity before decrementing.
    # This lets stock go negative under concurrent/duplicate requests, and
    # crucially — creating two "pending" orders for the same customer+product
    # violates uq_active_order_per_product below (genuine IntegrityError).
    product.stock_quantity -= quantity

    order = Order(
        id=str(uuid.uuid4()),
        customer_id=customer_id,
        product_id=product_id,
        quantity=quantity,
        total_amount=product.price * quantity,
        status="pending",
    )
    db.add(order)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise  # re-raise so the SDK captures the real constraint violation

    db.refresh(order)
    logger.info(f"Stock reserved, order created: {order.id}")
    return order


def apply_bulk_discount(products: list, discount_map: dict) -> list:
    """Real bug: UnboundLocalError — variable only assigned inside a
    conditional branch that doesn't always execute."""
    logger.info(f"Applying bulk discount to {len(products)} products")
    for p in products:
        if p.get("category") == "electronics":
            adjusted_price = p["price"] * 0.9
        # BUG: no else branch — adjusted_price is undefined for
        # non-electronics products, raises UnboundLocalError on use below.
        p["final_price"] = adjusted_price
    return products


def parse_warehouse_manifest(manifest_json: str) -> dict:
    """Real bug: json.JSONDecodeError — no validation/try-except around
    externally-supplied JSON string."""
    import json
    logger.info("Parsing warehouse manifest")
    # BUG: malformed JSON (e.g. trailing comma, truncated upload) crashes
    # instead of returning a structured 400.
    return json.loads(manifest_json)

def transfer_stock_between_products(db: Session, from_id: str, to_id: str, quantity: int):
    """Real bug: no row lock / no existence check on the FK target before
    insert — raises a genuine FK violation (IntegrityError) if from_id or
    to_id doesn't exist, rather than a clean validation error."""
    logger.info(f"Transferring {quantity} units from {from_id} to {to_id}")

    from_product = db.query(Product).filter(Product.id == from_id).first()
    if from_product is None:
        raise ValueError(f"Source product {from_id} not found")

    # Add validation for to_product to prevent FK violation
    to_product = db.query(Product).filter(Product.id == to_id).first()
    if to_product is None:
        raise ValueError(f"Target product {to_id} not found")

    from_product.stock_quantity -= quantity

    # BUG: to_id is never validated to exist before this dependent write
    # touches related Order rows via FK — a bad to_id surfaces as a raw
    # IntegrityError deep in the commit, not a friendly 404.
    order = Order(
        id=str(uuid.uuid4()),
        customer_id="internal-transfer",
        product_id=to_id,   # FK violation if to_id doesn't exist
        quantity=quantity,
        total_amount=0.0,
        status="transfer",
    )
    db.add(order)
    db.commit()



def get_product_by_sku_or_crash(db: Session, sku: str) -> Product:
    """Real bug: uses .one() instead of .first()/.one_or_none() — raises
    sqlalchemy.orm.exc.NoResultFound OR MultipleResultsFound depending on
    data state, both genuine SQLAlchemy exceptions."""
    logger.info(f"Looking up product by SKU: {sku}")
    # BUG: .one() is strict — zero results or duplicate SKUs both crash
    # instead of being handled explicitly.
    return db.query(Product).filter(Product.sku == sku).one()