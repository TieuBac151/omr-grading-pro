from app.models.main import Base

def init_db():
    # Create all tables
    Base.metadata.create_all(bind=engine)