from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserProfile
from app.auth.helpers import get_password_hash, verify_password, create_access_token, get_current_user
import app.database.connection as db_conn

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserRegister):
    # Check if username already exists
    existing_user = await db_conn.db["users"].find_one({"username": user_in.username})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
        
    # Check if email already exists
    existing_email = await db_conn.db["users"].find_one({"email": user_in.email})
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash the password and save
    hashed_password = get_password_hash(user_in.password)
    new_user = {
        "username": user_in.username,
        "email": user_in.email,
        "password_hash": hashed_password,
        "role": user_in.role.lower(),
        "created_at": datetime.utcnow().isoformat()
    }
    
    await db_conn.db["users"].insert_one(new_user)
    return {"message": "User registered successfully", "username": user_in.username}

@router.post("/login", response_model=TokenResponse)
async def login(user_in: UserLogin):
    # Support logging in via username or email address
    query_key = "email" if "@" in user_in.username else "username"
    user = await db_conn.db["users"].find_one({query_key: user_in.username})
    
    if not user or not verify_password(user_in.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
        
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"],
        "username": user["username"]
    }

@router.post("/swagger-login", response_model=TokenResponse, include_in_schema=False)
async def swagger_login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login fallback for Swagger UI Form submissions."""
    query_key = "email" if "@" in form_data.username else "username"
    user = await db_conn.db["users"].find_one({query_key: form_data.username})
    
    if not user or not verify_password(form_data.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
        
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"],
        "username": user["username"]
    }

@router.get("/me", response_model=UserProfile)
async def get_me(current_user: dict = Depends(get_current_user)):
    # Prepare serializable ID
    user_copy = current_user.copy()
    user_copy["_id"] = str(user_copy["_id"])
    return user_copy
