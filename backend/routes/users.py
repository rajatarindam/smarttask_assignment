# backend/routes/users.py
from fastapi import APIRouter, HTTPException
from backend.database import users_collection, user_helper
from backend.auth import hash_password, verify_password, create_access_token
from backend.models import RegisterModel, LoginModel
from bson import ObjectId

router = APIRouter()

# Get all users
@router.get("/", response_model=list[dict])
async def get_users():
    users = []
    cursor = users_collection.find({})
    async for user in cursor:
        users.append(user_helper(user))
    return users

# Signup endpoint
@router.post("/signup", response_model=dict)
async def signup(user: RegisterModel):
    # Check if user already exists
    existing_user = await users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password and create user
    hashed_password = hash_password(user.password)
    user_dict = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password
    }
    result = await users_collection.insert_one(user_dict)
    new_user = await users_collection.find_one({"_id": result.inserted_id})
    
    # Create access token
    access_token = create_access_token(data={"user_id": str(new_user["_id"])})
    
    return {
        "user": user_helper(new_user),
        "access_token": access_token,
        "token_type": "bearer"
    }

# Login endpoint
@router.post("/login", response_model=dict)
async def login(user: LoginModel):
    # Find user by email
    db_user = await users_collection.find_one({"email": user.email})
    if not db_user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Verify password
    if not verify_password(user.password, db_user.get("password", "")):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Create access token
    access_token = create_access_token(data={"user_id": str(db_user["_id"])})
    
    return {
        "user": user_helper(db_user),
        "access_token": access_token,
        "token_type": "bearer"
    }

# Create new user (legacy endpoint)
@router.post("/", response_model=dict)
async def create_user(user: RegisterModel):
    # Check if user already exists
    existing_user = await users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password and create user
    hashed_password = hash_password(user.password)
    user_dict = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password
    }
    result = await users_collection.insert_one(user_dict)
    new_user = await users_collection.find_one({"_id": result.inserted_id})
    return user_helper(new_user)