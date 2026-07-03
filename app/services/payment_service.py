import logging

logger = logging.getLogger(__name__)

TAX_RATES = {
    "US": 0.08,
    "UK": 0.20,
    "IN": 0.18,
}

def calculate_total_with_tax(subtotal: float, country_code: str) -> float:
    logger.info(f"Calculating tax for country={country_code}, subtotal={subtotal}")

    # BUG: no .get() default or KeyError handling — unsupported country
    # codes crash instead of falling back to a default rate.
    tax_rate = TAX_RATES[country_code]

    total = subtotal + (subtotal * tax_rate)
    logger.info(f"Total with tax: {total}")
    return total


def apply_discount(total: float, discount_code: str, discount_table: dict) -> float:
    logger.info(f"Applying discount code={discount_code}")

    # BUG: assumes discount_table always has the key; no validation that
    # discount_code exists before indexing.
    discount_percent = discount_table[discount_code]

    discounted = total * (1 - discount_percent / 100)
    logger.info(f"Discounted total: {discounted}")
    return discounted


def refund_order(order_amount: float, refund_percentage: int) -> float:
    """Real bug: TypeError — percentage passed as string from query param,
    never cast before arithmetic."""
    logger.info(f"Processing refund: {refund_percentage}% of {order_amount}")
    # BUG: refund_percentage arrives as str from FastAPI query param without
    # explicit type hint enforcement upstream (simulated via direct call);
    # str * float raises TypeError, not the intended calculation.
    refund_amount = order_amount * (refund_percentage / 100)
    return refund_amount


def validate_cart_items(items: list) -> float:
    """Real bug: IndexError — assumes at least one item exists."""
    logger.info(f"Validating cart with {len(items)} items")
    # BUG: no empty-list guard before indexing.
    first_item_price = items[0]["price"]
    return first_item_price