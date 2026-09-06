from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session 

from app.database import get_db
from app.models import User
from app.schemas import RoleUpdate, UserResponse 
from app.dependencies import require_admin 

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/")
def admin_dashboard(curr_user=Depends(require_admin)):
    return {
        "message":"Welcome admin",
        "user":curr_user
    }

@router.get("/users", response_model=list[UserResponse])
def get_all_users(
    db:Session = Depends(get_db),
    admin: User = Depends(require_admin) 
):
    users = db.query(User).all()
    return users 

@router.patch("/users/{user_id}/role")
def change_user_role(
    user_id:int, 
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if role_data.role not in ['user', 'admin']:
        raise HTTPException(
            status_code=400,
            detail="Role must be either 'user' or 'admin'"
        )

    user.role = role_data.role 
    db.commit()
    db.refresh(user)

    return {
        "message" : "User role updated",
        "user_id" : user.id,
        "role" : user.role 
    }

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session=Depends(get_db),
    admin: User=Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.delete(user)
    db.commit() 

    return {"message":"User deleted successfully"}