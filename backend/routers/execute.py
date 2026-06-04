"""
routers/execute.py
POST /api/execute  — run student code and return output
POST /api/validate — check an exercise answer
"""

from fastapi import APIRouter
from pydantic import BaseModel

from backend import executor

router = APIRouter()


class ExecuteRequest(BaseModel):
    code: str
    prelude: str = ""


class ExecuteResponse(BaseModel):
    stdout: str
    table: dict | None
    error: str | None


class ValidateRequest(BaseModel):
    code: str
    test_fn: str
    prelude: str = ""


class ValidateResponse(BaseModel):
    passed: bool
    message: str


@router.post("/execute", response_model=ExecuteResponse)
def execute_code(req: ExecuteRequest):
    return executor.execute_code(req.code, req.prelude)


@router.post("/validate", response_model=ValidateResponse)
def validate_exercise(req: ValidateRequest):
    return executor.validate_exercise(req.code, req.test_fn, req.prelude)
