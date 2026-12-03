from fastapi import APIRouter, HTTPException
import logging
from sqlalchemy.exc import IntegrityError, OperationalError

router = APIRouter(prefix="/admin", tags=["Admin — synthetic error triggers"])
logger = logging.getLogger(__name__)

@router.post("/simulate-oom")
def simulate_oom():
    """
    Synthetic trigger for infra_config category.
    Real OOM-kills produce no stack trace at all (process is SIGKILL'd) —
    this raises MemoryError directly so the classifier/pipeline can be
    tested end-to-end without actually exhausting host memory.
    """
    logger.info("Simulating infra-level memory exhaustion")
    raise MemoryError("Simulated: container memory limit exceeded")


@router.post("/simulate-auth-failure")
def simulate_auth_failure(token: str = ""):
    """
    Synthetic trigger for security category.
    """
    logger.info(f"Validating admin token (synthetic check)")
    if token != "expected-admin-secret":
        raise PermissionError("Simulated: invalid admin credentials — access denied")
    return {"status": "authorized"}


@router.post("/simulate-duplicate-key")
def simulate_duplicate_key():
    """Synthetic trigger for Duplicate Key (IntegrityError)."""
    logger.info("Simulating duplicate key / integrity error")
    raise IntegrityError(
        statement="INSERT INTO users (email) VALUES ('test@example.com')",
        params={},
        orig=Exception("UNIQUE constraint failed: users.email")
    )


@router.post("/simulate-deadlock")
def simulate_deadlock():
    """Synthetic trigger for Deadlock."""
    logger.info("Simulating database deadlock")
    # raise OperationalError(
    #     statement="UPDATE accounts SET balance = balance - 100 WHERE id = 1",
    #     params={},
    #     orig=Exception("Deadlock found when trying to get lock; try restarting transaction")
    # )


@router.post("/simulate-operational-error")
def simulate_operational_error():
    """Synthetic trigger for general OperationalError (e.g. connection drop)."""
    logger.info("Simulating general database operational error")
    raise OperationalError(
        statement="SELECT * FROM large_table",
        params={},
        orig=Exception("server closed the connection unexpectedly")
    )