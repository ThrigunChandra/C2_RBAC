from sqlalchemy import String, Integer 
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    # Creates a table in PostgreSql
    __tablename__ = "users"

    # Id -> Integer Primary Key
    # Username -> Unique-text non-null
    # Email -> Unique-text non-null
    # Password_Hash -> Text non-null
    # role -> Text default(User)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="user")
