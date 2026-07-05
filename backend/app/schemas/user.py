from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: str = Field("farmer", pattern="^(farmer|admin)$")

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class UserProfile(BaseModel):
    id: str = Field(..., alias="_id")
    username: str
    email: str
    role: str
    created_at: str

    class Config:
        populate_by_name = True
