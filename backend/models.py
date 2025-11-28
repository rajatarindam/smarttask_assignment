from pydantic import BaseModel, Field
from typing import Optional

# -------------------------
# USER MODELS
# -------------------------

# class RegisterModel(BaseModel):
#     name: str = Field(..., example="John Doe")
#     email: str = Field(..., example="john@example.com")
#     password: str = Field(..., example="strongpassword")


# class LoginModel(BaseModel):
#     email: str = Field(..., example="john@example.com")
#     password: str = Field(..., example="strongpassword")

from pydantic import BaseModel, Field, EmailStr, validator

# -------------------------
# USER MODELS
# -------------------------

class RegisterModel(BaseModel):
    name: str = Field(..., example="John Doe")
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=6, max_length=72, example="mypassword")

    # Ensure password does not exceed 72 characters (bcrypt limit)
    @validator("password")
    def truncate_password(cls, v):
        return v[:72]


class LoginModel(BaseModel):
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=6, max_length=72, example="mypassword")


# -------------------------
# TASK MODELS
# -------------------------

class TaskModel(BaseModel):
    title: str = Field(..., example="Buy groceries")
    description: str = Field(..., example="Milk, eggs, bread")
    status: str = Field(default="pending", example="pending")


class UpdateTaskModel(BaseModel):
    title: Optional[str] = Field(None, example="Buy groceries")
    description: Optional[str] = Field(None, example="Milk, eggs, bread")
    status: Optional[str] = Field(None, example="completed")