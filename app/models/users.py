from sqlalchemy import Column, Integer, String, Enum
from database import Base
import enum

# Les rôles possibles
class UserRole(enum.Enum):
    admin = "admin"
    user = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(150), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)

    def __repr__(self):
        return f"<User {self.email}>"