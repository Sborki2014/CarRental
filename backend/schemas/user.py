from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# Схема для регистрации
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)

# Схема для логина
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Схема для ответа
class UserResponse(BaseModel):
    id: int
    email: str
    role_id: int

    class Config:
        from_attributes = True # Позволяет Pydantic читать данные из ORM объектов