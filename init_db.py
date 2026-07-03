import logging
from app.core.database import Base, engine, SessionLocal
# Import models to register them on Base.metadata
from app.models.db_models import Customer, Product, Order

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully!")

    # Check if we already have data
    db = SessionLocal()
    try:
        if db.query(Product).first() is None:
            logger.info("Seeding initial product data...")
            p1 = Product(id="prod-1", sku="SKU-ELEC-1", name="Wireless Headphones", stock_quantity=50, price=99.99)
            p2 = Product(id="prod-2", sku="SKU-ELEC-2", name="Smart Watch", stock_quantity=30, price=199.99)
            p3 = Product(id="prod-3", sku="SKU-HOME-1", name="Coffee Maker", stock_quantity=15, price=49.99)
            db.add_all([p1, p2, p3])
            
        if db.query(Customer).first() is None:
            logger.info("Seeding initial customer data...")
            c1 = Customer(id="cust-1", email="john.doe@example.com", name="John Doe")
            c2 = Customer(id="cust-2", email="jane.smith@example.com", name="Jane Smith")
            db.add_all([c1, c2])

        db.commit()
        logger.info("Database seeded successfully!")
    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
