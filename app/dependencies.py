# ============================================================
# METHOD 1: Manual Header()
# ============================================================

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

# ============================================================
# METHOD 2: OAuth2PasswordBearer
# ============================================================

# from fastapi import Depends, HTTPException
# from fastapi.security import OAuth2PasswordBearer
# from app.security import decode_access_token

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# def get_current_user(
#     token: str = Depends(oauth2_scheme)
# ):
#     try:
#         payload = decode_access_token(token)
#     except Exception:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid or expired token"
#         )

#     return payload

# ============================================================
# METHOD 3: HTTPBearer
# ============================================================

# from fastapi import Depends, HTTPException
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from app.security import decode_access_token

# security = HTTPBearer()

# def get_current_user(
#     credentials: HTTPAuthorizationCredentials = Depends(security)
# ):
#     token = credentials.credentials

#     try:
#         payload = decode_access_token(token)
#     except Exception:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid or expired token"
#         )

#     return payload