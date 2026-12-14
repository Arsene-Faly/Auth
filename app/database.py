from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# La base de données est un simple fichier : tasks.db
engine = create_engine("sqlite:///tasks.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Donne une connexion à la base pour chaque requête
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
