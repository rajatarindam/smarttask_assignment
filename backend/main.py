# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.users import router as users_router
from backend.routes.tasks import router as tasks_router
from backend.database import client, db, users_collection, tasks_collection

app = FastAPI(title="SmartTask Manager Backend")

# CORS settings (allow frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])

@app.on_event("startup")
async def startup_event():
    """Initialize database connection and create collections"""
    try:
        # Ping the database to verify connection
        await client.admin.command('ping')
        
        # Create collections by creating indexes (collections are created automatically)
        # This ensures they appear in MongoDB Compass
        try:
            # Create index on users collection (email should be unique)
            await users_collection.create_index("email", unique=True)
            print("✅ 'users' collection created with email index")
        except Exception as e:
            print(f"⚠️  Users collection index creation: {e}")
        
        try:
            # Create index on tasks collection for user_id (for faster queries)
            await tasks_collection.create_index("user_id")
            print("✅ 'tasks' collection created with user_id index")
        except Exception as e:
            print(f"⚠️  Tasks collection index creation: {e}")
        
        # Clean up the _init collection if it exists
        try:
            await db["_init"].drop()
        except:
            pass
        
        print(f"✅ Database '{db.name}' is ready with 'users' and 'tasks' collections!")
    except Exception as e:
        print(f"⚠️  Database initialization warning: {e}")

@app.get("/")
async def root():
    return {"message": "SmartTask Backend is running!"}