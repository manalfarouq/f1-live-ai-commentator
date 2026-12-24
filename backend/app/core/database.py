from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class EncodingMapping(Base):
    __tablename__ = "encoding_mappings"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)  # 'driver', 'constructor', 'circuit'
    name = Column(String, index=True)
    code = Column(Integer)


def init_db():
    """Crée les tables manquantes"""
    from app import models  # noqa: F401  (enregistre Race et RacePosition)

    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
