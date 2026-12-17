from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Membership, Project, User, Workspace
from app.schemas import AuthResponse, LoginRequest, ProjectCreate, ProjectResponse, ProjectUpdate, RegisterRequest, UserResponse, WorkspaceResponse
from app.security import create_access_token, hash_password, verify_password

router = APIRouter()
EDIT_ROLES = {"owner", "admin", "editor"}

def auth_payload(user: User, db: Session) -> AuthResponse:
    memberships = db.scalars(select(Membership).where(Membership.user_id == user.id)).all()
    workspaces = []
    for membership in memberships:
        workspace = db.get(Workspace, membership.workspace_id)
        if workspace:
            workspaces.append(WorkspaceResponse(id=workspace.id, name=workspace.name, role=membership.role))
    return AuthResponse(access_token=create_access_token(user.id), user=UserResponse.model_validate(user), workspaces=workspaces)

def require_workspace_membership(user: User, workspace_id: str, db: Session, *, edit: bool = False) -> Membership:
    membership = db.scalar(select(Membership).where(Membership.user_id == user.id, Membership.workspace_id == workspace_id))
    if membership is None or (edit and membership.role not in EDIT_ROLES):
        raise HTTPException(status_code=404, detail="Workspace not found")
    return membership

@router.post("/auth/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    email = str(payload.email).strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=email, full_name=payload.full_name.strip(), password_hash=hash_password(payload.password))
    workspace = Workspace(name=(payload.workspace_name or f"مساحة {payload.full_name}").strip())
    db.add_all([user, workspace])
    db.flush()
    db.add(Membership(user_id=user.id, workspace_id=workspace.id, role="owner"))
    db.commit()
    db.refresh(user)
    return auth_payload(user, db)

@router.post("/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    return auth_payload(user, db)

@router.get("/auth/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(user)

@router.get("/workspaces", response_model=list[WorkspaceResponse])
def list_workspaces(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[WorkspaceResponse]:
    memberships = db.scalars(select(Membership).where(Membership.user_id == user.id)).all()
    result = []
    for membership in memberships:
        workspace = db.get(Workspace, membership.workspace_id)
        if workspace:
            result.append(WorkspaceResponse(id=workspace.id, name=workspace.name, role=membership.role))
    return result

@router.post("/workspaces/{workspace_id}/projects", response_model=ProjectResponse, status_code=201)
def create_project(workspace_id: str, payload: ProjectCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ProjectResponse:
    require_workspace_membership(user, workspace_id, db, edit=True)
    project = Project(workspace_id=workspace_id, title=payload.title.strip(), brief=payload.brief.strip())
    db.add(project)
    db.commit()
    db.refresh(project)
    return ProjectResponse.model_validate(project)

@router.get("/workspaces/{workspace_id}/projects", response_model=list[ProjectResponse])
def list_projects(workspace_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[ProjectResponse]:
    require_workspace_membership(user, workspace_id, db)
    projects = db.scalars(select(Project).where(Project.workspace_id == workspace_id).order_by(Project.created_at.desc())).all()
    return [ProjectResponse.model_validate(project) for project in projects]

@router.patch("/workspaces/{workspace_id}/projects/{project_id}", response_model=ProjectResponse)
def update_project(workspace_id: str, project_id: str, payload: ProjectUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ProjectResponse:
    require_workspace_membership(user, workspace_id, db, edit=True)
    project = db.scalar(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value.strip() if isinstance(value, str) and field in {"title", "brief"} else value)
    db.commit()
    db.refresh(project)
    return ProjectResponse.model_validate(project)

@router.delete("/workspaces/{workspace_id}/projects/{project_id}", status_code=204)
def delete_project(workspace_id: str, project_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> None:
    require_workspace_membership(user, workspace_id, db, edit=True)
    project = db.scalar(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
