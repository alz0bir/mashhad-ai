from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=10, max_length=128)
    workspace_name: str | None = Field(default=None, min_length=2, max_length=120)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    model_config = ConfigDict(from_attributes=True)

class WorkspaceResponse(BaseModel):
    id: str
    name: str
    role: str

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    workspaces: list[WorkspaceResponse]

class ProjectCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    brief: str = Field(default="", max_length=10000)

class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    brief: str | None = Field(default=None, max_length=10000)
    status: Literal["draft", "planning", "production", "review", "completed", "archived"] | None = None

    @model_validator(mode="after")
    def require_change(self):
        if not self.model_fields_set:
            raise ValueError("At least one project field must be provided")
        return self

class ProjectResponse(BaseModel):
    id: str
    workspace_id: str
    title: str
    brief: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
