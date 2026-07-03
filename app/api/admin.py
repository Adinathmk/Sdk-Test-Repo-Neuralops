from fastapi import APIRouter, HTTPException
import logging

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