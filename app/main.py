from fastapi import FastAPI
from database import Base, engine

from routes import auth

# Crée la table au démarrage
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini App")

# Branche les routes des tâches
# Routes d'authentification
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "API en ligne"}
