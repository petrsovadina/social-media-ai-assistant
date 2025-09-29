"""
Databázové utility funkce
"""

from sqlalchemy.orm import sessionmaker
from models import engine

# Vytvoření session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency pro získání databázové session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

