from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.security import verify_password, hash_password, create_access_token, get_current_user
from ...models.models import User, Employee, AuditLog
from ...schemas.auth import TokenResponse, ChangePasswordRequest, UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(request: Request, db: Session = Depends(get_db)):
    content_type = (request.headers.get("content-type") or "").lower()
    if "application/json" in content_type:
        payload = await request.json()
        username = (payload.get("username") or payload.get("email") or "").strip()
        password = payload.get("password") or ""
    else:
        form = await request.form()
        username = (form.get("username") or form.get("email") or "").strip()
        password = form.get("password") or ""

    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required")

    user = (
        db.query(User)
        .outerjoin(Employee, Employee.user_id == User.id)
        .filter((User.email == username) | (Employee.employee_id == username))
        .first()
    )
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")

    token = create_access_token({"sub": user.id})

    emp = user.employee
    return TokenResponse(
        access_token=token,
        role=user.role,
        user_role=user.role,
        user_id=user.id,
        employee_id=emp.employee_id if emp else None,
        employee_db_id=emp.id if emp else None,
        full_name=emp.full_name if emp else user.email,
    )


@router.get("/login-history")
def login_history_probe():
    return {"status": "ok"}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/change-password")
def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    current_user.hashed_password = hash_password(body.new_password)
    db.commit()
    return {"message": "Password changed successfully"}
