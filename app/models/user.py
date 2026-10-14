from pydantic import BaseModel,Field
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import IdMixin, TimestampMixin
from app.db.session import Base
from sqlalchemy import String

class User(Base,IdMixin,TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(150))
    is_active: Mapped[bool] = mapped_column(defaultt=True)

    is_superuser: Mapped[bool] = mapped_column(default=False)

    
    