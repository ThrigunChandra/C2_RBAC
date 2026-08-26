from fastapi import FastAPI 
from app.database import engine 
from app.models import Base
from app.routes.auth import router as auth_router
from app.routes.admin import router as admin_router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(admin_router)

@app.get("/")
def home():
    return {"message":"Simple RBAC API"}

