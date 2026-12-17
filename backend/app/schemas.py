from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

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

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Project title must contain at least two non-space characters")
        return value

    @field_validator("brief")
    @classmethod
    def clean_brief(cls, value: str) -> str:
        return value.strip()

class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    brief: str | None = Field(default=None, max_length=10000)
    status: Literal["draft", "planning", "production", "review", "completed", "archived"] | None = None

    @model_validator(mode="after")
    def require_valid_change(self):
        if not self.model_fields_set:
            raise ValueError("At least one project field must be provided")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Project fields cannot be null")
        if "title" in self.model_fields_set and len(self.title.strip()) < 2:
            raise ValueError("Project title must contain at least two non-space characters")
        return self

    @field_validator("title")
    @classmethod
    def clean_optional_title(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value

    @field_validator("brief")
    @classmethod
    def clean_optional_brief(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value

class ProjectResponse(BaseModel):
    id: str
    workspace_id: str
    title: str
    brief: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ProductionOrderCreate(BaseModel):
    service_type: Literal["ready", "custom"]
    service_name: str = Field(min_length=2, max_length=160)
    brief: str = Field(min_length=5, max_length=12000)
    project_id: str | None = None
    customer_notes: str = Field(default="", max_length=4000)

    @field_validator("service_name", "brief", "customer_notes")
    @classmethod
    def trim_text(cls, value: str) -> str:
        return value.strip()

class ProductionOrderStatusUpdate(BaseModel):
    status: Literal["awaiting_review", "approved", "queued", "in_production", "quality_check", "ready", "delivered", "rejected", "cancelled"]

class ProductionOrderResponse(BaseModel):
    id: str
    workspace_id: str
    project_id: str | None
    service_type: str
    service_name: str
    brief: str
    status: str
    customer_notes: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
