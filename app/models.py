from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TodoCreate(BaseModel):
    title: str = Field(min_length=1)
    done: bool = False
    priority: Priority = Priority.medium


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1)
    done: Optional[bool] = None
    priority: Optional[Priority] = None


class Todo(BaseModel):
    id: int
    title: str
    done: bool
    priority: Priority
