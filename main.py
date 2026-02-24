from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from enum import IntEnum
import uuid

app = FastAPI()

class Priority(IntEnum):
  LOW = 1
  MEDIUM = 2
  HIGH = 3

class TodoBase(BaseModel):
  title: str = Field(..., min_length=3, max_length=512, description="Title of the TODO item")
  description: str = Field(..., description="Description of the TODO item")
  priority: Priority = Field(default=Priority.MEDIUM, description="Priority of the TODO item")
  completed: bool = Field(default=False, description="Completed or not")

class TodoCreate(TodoBase):
  pass

class TodoUpdate(BaseModel):
  title: Optional[str] = Field(None, min_length=3, max_length=512, description="Title of the TODO item")
  description: Optional[str] = Field(None, description="Description of the TODO item")
  priority: Optional[Priority] = Field(None, description="Priority of the TODO item")
  completed: Optional[bool] = Field(None, description="Completed or not")

class Todo(TodoBase):
  id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique identifier of the TODO item")

# Use a Dictionary for O(1) lookups
todos: Dict[str, Todo] = {}

@app.get("/")
def read_root():
  return {"TODO App": "Hello, welcome my simple TODO app!"}

@app.post("/todos/", response_model=Todo)
def create_todo(todo: TodoCreate):
  new_todo = Todo(**todo.model_dump())
  todos[new_todo.id] = new_todo
  return new_todo

@app.get("/todos/", response_model=List[Todo])
def read_todos(first_n: Optional[int] = None):
  # Convert dictionary values back to a list for the response
  todos_list = list(todos.values())
  if first_n is not None:
    return todos_list[:first_n]
  return todos_list

@app.get("/todos/{todo_id}", response_model=Todo)
def read_todo(todo_id: str):
  if todo_id not in todos:
    raise HTTPException(status_code=404, detail="TODO item not found")
  return todos[todo_id]

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: str, todo_update: TodoUpdate):
  if todo_id not in todos:
    raise HTTPException(status_code=404, detail="TODO item not found")
  
  existing_todo = todos[todo_id]
  update_data = todo_update.model_dump(exclude_unset=True)
  
  # Create a new updated model instance
  updated_todo = existing_todo.model_copy(update=update_data)
  todos[todo_id] = updated_todo
  
  return updated_todo

@app.delete("/todos/{todo_id}", response_model=Todo)
def delete_todo(todo_id: str):
  if todo_id not in todos:
    raise HTTPException(status_code=404, detail="TODO item not found")
  deleted_todo = todos.pop(todo_id)
  return deleted_todo