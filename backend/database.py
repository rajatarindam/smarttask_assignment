# backend/database.py
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load environment variables from .env file
# Try loading from project root first, then from backend directory
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

# Use default values if not set (for local development)
if not MONGO_URI:
    MONGO_URI = "mongodb://localhost:27017"
    print("⚠️  MONGO_URI not found in .env, using default: mongodb://localhost:27017")

if not DB_NAME:
    DB_NAME = "smarttask"
    print("⚠️  DB_NAME not found in .env, using default: smarttask")

# Async MongoDB client
try:
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    print("✅ Async MongoDB client initialized!")
    print(f"   URI: {MONGO_URI}")
    print(f"   Database: {DB_NAME}")
    print("   Note: Connection will be tested on first database operation.")
except Exception as e:
    print(f"⚠️  MongoDB client initialization warning: {e}")
    print("   The server will start but database operations may fail.")
    raise

# Collections
users_collection = db["users"]
tasks_collection = db["tasks"]

# Helper functions
def user_helper(user) -> dict:
    if user is None:
        return None
    return {
        "id": str(user["_id"]),
        "name": user.get("name", ""),
        "email": user.get("email", "")
    }

def task_helper(task) -> dict:
    if task is None:
        return None
    return {
        "id": str(task["_id"]),
        "title": task.get("title", ""),
        "description": task.get("description", ""),
        "status": task.get("status", "pending"),
        "user_id": task.get("user_id", "")
    }