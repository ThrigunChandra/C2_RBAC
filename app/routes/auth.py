from fastapi import APIRouter, HTTPException
from app.schemas import UserRegister, UserLogin 
from app.database import SessionLocal 
from app.models import User
from app.security import hash_password, verify_password 
from app.security import create_access_token 
from fastapi import Depends 
from app.dependencies import get_current_user, require_admin


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register")
def register(data: UserRegister):
    db = SessionLocal()

    existing_user = db.query(User).filter(
        (User.email == data.email) | (User.username == data.username)
        ).first()
    
    if existing_user:
        db.close()
        raise HTTPException(status_code=400, detail="User already exists")

    user = User(
        username=data.username, 
        email=data.email,
        password_hash=hash_password(data.password),
        role="User"
    )

    db.add(user)
    db.commit() 
    db.refresh(user)
    db.close()

    return {
        "id": user.id,
        "username": user.username, 
        "email": user.email,
        "role": user.role
    }

@router.post("/login")
def login(data: UserLogin):
    db = SessionLocal()

    user = db.query(User).filter(User.email == data.email).first()

    if not user or not verify_password(data.password, user.password_hash):
        db.close()
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(user.id, user.role)
    db.close() 

    return {
        "access_token" : token,
        "token_type" : "bearer"
    }

@router.get("/me")
def get_me(curr_user = Depends(get_current_user)):
    return curr_user

@router.get("/admin")
def admin_only(current_user = Depends(require_admin)):
    return {
        "message": "Welcome admin",
        "user": current_user
    }
