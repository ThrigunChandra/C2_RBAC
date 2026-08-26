from fastapi import APIRouter, Depends 
from app.dependencies import require_admin 

router =APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/")
def admin_dashboard(curr_user=Depends(require_admin)):
    return {
        "message":"Welcome admin",
        "user":curr_user
    }