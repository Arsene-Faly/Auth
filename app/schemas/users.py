from pydantic import BaseModel, EmailStr, ConfigDict, Field, model_validator
from models.users import UserRole


# Inscription
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str

    @model_validator(mode="after")
    def check_password(self):
        if self.password != self.confirm_password:
            raise ValueError("Les mots de passe ne correspondent pas")
        return self


# Connexion
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Réponse utilisateur
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


# Réponse token
class TokenResponse(BaseModel):
    email: EmailStr
    role: UserRole
    access_token: str
    token_type: str