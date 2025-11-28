from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from bson import ObjectId
from bson.errors import InvalidId

from backend.auth import get_current_user
from backend.database import tasks_collection, task_helper

router = APIRouter()

# --------------------
# Schemas
# --------------------
class TaskCreate(BaseModel):
    title: str
    description: str
    status: str = "pending"

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None

# --------------------
# Get all tasks for user
# --------------------
@router.get("/")
async def get_tasks(current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id") or current_user.get("_id")
    tasks_cursor = tasks_collection.find({"user_id": str(user_id)})
    tasks = []
    async for task in tasks_cursor:
        tasks.append(task_helper(task))
    return tasks

# --------------------
# Create task
# --------------------
@router.post("/")
async def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user)):
    user_id = current_user.get("id") or current_user.get("_id")
    new_task = await tasks_collection.insert_one({
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "user_id": str(user_id)
    })
    created_task = await tasks_collection.find_one({"_id": new_task.inserted_id})
    return task_helper(created_task)

# --------------------
# Update task
# --------------------
@router.put("/{task_id}")
async def update_task(task_id: str, task: TaskUpdate, current_user: dict = Depends(get_current_user)):
    try:
        task_object_id = ObjectId(task_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid task ID format")
    
    user_id = current_user.get("id") or current_user.get("_id")
    update_data = {k: v for k, v in task.dict().items() if v is not None}
    
    result = await tasks_collection.update_one(
        {"_id": task_object_id, "user_id": str(user_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if result.modified_count == 0:
        raise HTTPException(status_code=400, detail="No changes made")
    
    updated_task = await tasks_collection.find_one({"_id": task_object_id})
    return task_helper(updated_task)

# --------------------
# Delete task
# --------------------
@router.delete("/{task_id}")
async def delete_task(task_id: str, current_user: dict = Depends(get_current_user)):
    try:
        task_object_id = ObjectId(task_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid task ID format")
    
    user_id = current_user.get("id") or current_user.get("_id")
    result = await tasks_collection.delete_one(
        {"_id": task_object_id, "user_id": str(user_id)}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {"detail": "Task deleted successfully"}