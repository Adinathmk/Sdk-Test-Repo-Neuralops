import neuralops
import os
from dotenv import load_dotenv

# Load variables from .env into os.environ
load_dotenv()

from fastapi import FastAPI
import logging
from app.core.config import setup_logging
from app.api.orders import router as orders_router
from app.api.payments import router as payments_router
from app.api.inventory import router as inventory_router
from app.api.shipping import router as shipping_router
from app.api.admin import router as admin_router
from app.core.database import Base, engine
from app.models import db_models




# 1. Initialize standard logging FIRST so basicConfig runs successfully
setup_logging()
logger = logging.getLogger(__name__)

# 2. Initialize NeuralOps SECOND so it doesn't block basicConfig
neuralops.init(
    api_key=os.environ.get("NEURALOPS_API_KEY", "test-api-key"),
    ingest_url="http://localhost:8080/api/v1/ingest/logs", 
    service_name="fastapi-testbed",
    environment="development",
)

app = FastAPI(title="E-commerce Orders API", description="Testbed for observability SDK")

# Include routers
app.include_router(orders_router)
app.include_router(payments_router)
app.include_router(inventory_router)
app.include_router(shipping_router)
app.include_router(admin_router)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up the standard FastAPI service...")
    logger.info("Creating database tables if they do not exist...")
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {
        "message": "Welcome to the E-commerce Orders API testbed",
        "docs_url": "/docs",
        "health_check": "/health"
    }

@app.get("/health")
def health_check():
    logger.info("Health check endpoint hit")
    return {"status": "ok"}
