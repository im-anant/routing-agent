from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from router import route_task

app = FastAPI(title="Hybrid Routing Agent")


class TaskRequest(BaseModel):
    prompt: str
    task_id: str = "unnamed"
    expected_answer: Optional[str] = None


class TaskResponse(BaseModel):
    route: str
    answer: str
    tokens_used: int
    escalated: bool
    correct: Optional[bool]


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/solve", response_model=TaskResponse)
def solve(request: TaskRequest):
    result = route_task(
        prompt=request.prompt,
        task_id=request.task_id,
        expected_answer=request.expected_answer
    )
    return result