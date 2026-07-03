import logging
import httpx

logger = logging.getLogger(__name__)

# Intentionally unreachable/invalid endpoint to simulate a real flaky
# third-party shipping rate API.
SHIPPING_API_URL = "https://shipping-rates-provider.invalid/api/v1/quote"

def get_shipping_quote(destination_zip: str, weight_kg: float) -> dict:
    logger.info(f"Requesting shipping quote for zip={destination_zip}, weight={weight_kg}kg")

    # BUG: no timeout configured, no try/except around the network call —
    # a real ConnectTimeout/ConnectError propagates straight up uncaught.
    response = httpx.get(
        SHIPPING_API_URL,
        params={"zip": destination_zip, "weight": weight_kg},
    )
    response.raise_for_status()

    logger.info("Shipping quote received")
    return response.json()


def get_shipping_quote_with_timeout(destination_zip: str, weight_kg: float) -> dict:
    """Real bug: explicit but too-short timeout against a slow real
    endpoint — genuine httpx.ReadTimeout, different failure mode than
    ConnectError above."""
    logger.info(f"Requesting quote (short timeout) for zip={destination_zip}")
    # httpbin's /delay/3 genuinely takes 3s; a 1s timeout genuinely trips
    # httpx.ReadTimeout — real network behavior, not simulated.
    response = httpx.get(
        "https://httpbin.org/delay/3",
        params={"zip": destination_zip, "weight": weight_kg},
        timeout=1.0,
    )
    return response.json()


def verify_address(address_line: str, postal_code: str) -> dict:
    """Real bug: no status-code check before .json() — a real 4xx/5xx from
    a live but failing endpoint raises httpx.HTTPStatusError via
    raise_for_status(), or json.JSONDecodeError if the body isn't JSON."""
    logger.info(f"Verifying address: {postal_code}")
    # httpbin's /status/503 genuinely returns 503 — real HTTP failure.
    response = httpx.get("https://httpbin.org/status/503")
    response.raise_for_status()  # genuinely raises HTTPStatusError
    return response.json()