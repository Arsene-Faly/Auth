
from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from database import get_db
from models.users import User, UserRole
from schemas.users import UserCreate, UserLogin, UserResponse, TokenResponse


router = APIRouter(prefix="/auth", tags=["Authentification"])

# Configuration JWT
SECRET_KEY = "CHANGE_MOI_PAR_UNE_CLE_SECRETE_LONGUE"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# Hacher le mot de passe
def hash_password(password: str):
    return password_hash.hash(password)


# Vérifier le mot de passe
def verify_password(password: str, hashed_password: str):
    return password_hash.verify(password, hashed_password)


# Créer un token JWT
def create_access_token(data: dict):
    payload = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload.update({"exp": expire})

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# Inscription
@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Cet email existe déjà"
        )

    new_user = User(
        email=user.email,
        password=hash_password(user.password),
        role=UserRole.user
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# Connexion
@router.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user or not verify_password(
        user_data.password, user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect"
        )

    access_token = create_access_token({
        "sub": user.email,
        "role": user.role.value
    })

    return {
        "email": user.email,
        "role": user.role,
        "access_token": access_token,
        "token_type": "bearer"
    }


# Récupérer l'utilisateur connecté
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        if not email:
            raise HTTPException(
                status_code=401,
                detail="Token invalide"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Token invalide ou expiré"
        )

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Utilisateur introuvable"
        )

    return user


# Route administrateur
@router.get("/admin")
def admin_only(current_user: User = Depends(get_current_user)):

    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=403,
            detail="Accès réservé aux administrateurs"
        )

    return {"message": "Bienvenue administrateur"}


# Profil utilisateur connecté
@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
