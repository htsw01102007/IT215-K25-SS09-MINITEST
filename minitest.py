import re
from datetime import datetime, timezone
from typing import Any
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI()

tasks_db = [
    {
        "id": 1,
        "title": "Thiết kế cơ sở dữ liệu Shop AI",
        "description": "Xây dựng các lưu trữ bảng và stored procedure tối ưu hóa index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:50:00Z",
        "internal_notes": "Ghi chú nội bộ"
    }
]

class StandardResponse(BaseModel):
    statusCode: int
    message: str
    data: Any | None = None
    error: Any | None = None
    timestamp: str
    path: str

class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    description: str
    assignee: str = Field(..., min_length=2)
    priority: int = Field(..., ge=1, le=5)

class TaskUpdateSchema(TaskCreateSchema):
    status: str

class TaskPublicResponse(BaseModel):
    id: int
    title: str
    description: str
    assignee: str
    priority: int
    status: str
    created_at: str

def success_response(request: Request, data: Any, message: str = "Success", status_code: int = 200):
    response_content = StandardResponse(
        statusCode=status_code,
        message=message,
        data=data,
        timestamp=datetime.now(timezone.utc).isoformat(),
        path=request.url.path
    )
    return JSONResponse(status_code=status_code, content=response_content.model_dump())

def error_response(request: Request, status_code: int, message: str, error_code: str, detail: str):
    response_content = StandardResponse(
        statusCode=status_code,
        message=message,
        error=f"{error_code}: {detail}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        path=request.url.path
    )
    return JSONResponse(status_code=status_code, content=response_content.model_dump())

@app.post("/tasks", status_code=201)
async def create_task(request: Request, task_in: TaskCreateSchema):
    if any(t["title"] == task_in.title for t in tasks_db):
        return error_response(request, 400, "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!")
    
    new_task = {
        **task_in.model_dump(),
        "id": (max(t["id"] for t in tasks_db) if tasks_db else 0) + 1,
        "status": "todo",
        "created_at": datetime.now(timezone.utc).isoformat() + "Z",
        "internal_notes": "Secret"
    }
    tasks_db.append(new_task)
    return success_response(request, data=TaskPublicResponse(**new_task).model_dump(), message="Tạo mới công việc nhóm thành công!", status_code=201)
