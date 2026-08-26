from fastapi import Header, HTTPException, Depends
from app.security import decode_access_token 


def get_current_user(authorization: str = Header()):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = authorization.split(" ")[1]

    payload = decode_access_token(token)

    return payload 

def require_admin(current_user=Depends(get_current_user)):
    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access requried"
        )
    return current_user