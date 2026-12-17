from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Membership, ProductionOrder, Project, User, Workspace
from app.schemas import AuthResponse, LoginRequest, ProductionOrderCreate, ProductionOrderResponse, ProductionOrderStatusUpdate, ProjectCreate, ProjectResponse, ProjectUpdate, RegisterRequest, UserResponse, WorkspaceResponse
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

ORDER_TRANSITIONS = {
    "awaiting_review": {"approved", "rejected", "cancelled"},
    "approved": {"queued", "cancelled"},
    "queued": {"in_production", "cancelled"},
    "in_production": {"quality_check", "cancelled"},
    "quality_check": {"in_production", "ready"},
    "ready": {"delivered"},
    "delivered": set(),
    "rejected": set(),
    "cancelled": set(),
}

@router.post("/workspaces/{workspace_id}/production-orders", response_model=ProductionOrderResponse, status_code=201)
def create_production_order(
    workspace_id: str,
    payload: ProductionOrderCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductionOrderResponse:
    require_workspace_membership(user, workspace_id, db)
    if payload.project_id:
        project = db.scalar(select(Project).where(Project.id == payload.project_id, Project.workspace_id == workspace_id))
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")
    order = ProductionOrder(
        workspace_id=workspace_id,
        project_id=payload.project_id,
        service_type=payload.service_type,
        service_name=payload.service_name,
        brief=payload.brief,
        customer_notes=payload.customer_notes,
        status="awaiting_review" if payload.service_type == "custom" else "queued",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return ProductionOrderResponse.model_validate(order)

@router.get("/workspaces/{workspace_id}/production-orders", response_model=list[ProductionOrderResponse])
def list_production_orders(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProductionOrderResponse]:
    require_workspace_membership(user, workspace_id, db)
    orders = db.scalars(
        select(ProductionOrder)
        .where(ProductionOrder.workspace_id == workspace_id)
        .order_by(ProductionOrder.created_at.desc())
    ).all()
    return [ProductionOrderResponse.model_validate(order) for order in orders]

@router.patch("/workspaces/{workspace_id}/production-orders/{order_id}", response_model=ProductionOrderResponse)
def update_production_order_status(
    workspace_id: str,
    order_id: str,
    payload: ProductionOrderStatusUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductionOrderResponse:
    require_workspace_membership(user, workspace_id, db, edit=True)
    order = db.scalar(select(ProductionOrder).where(
        ProductionOrder.id == order_id,
        ProductionOrder.workspace_id == workspace_id,
    ))
    if order is None:
        raise HTTPException(status_code=404, detail="Production order not found")
    allowed = ORDER_TRANSITIONS.get(order.status, set())
    if payload.status not in allowed:
        raise HTTPException(status_code=409, detail=f"Invalid order transition: {order.status} -> {payload.status}")
    order.status = payload.status
    db.commit()
    db.refresh(order)
    return ProductionOrderResponse.model_validate(order)
