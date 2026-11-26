from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models
from users import fastapi_users, auth_backend, current_active_user
from schemas import UserRead, UserCreate
from models import User
from classify import router as classify_router
from google_auth_route import router as google_router
from history import router as history_router
from password_reset import router as password_reset_router
from classify import router as classify_router
from google_auth_route import router as google_router
from history import router as history_router
from password_reset import router as password_reset_router
from account import router as account_router
 
app = FastAPI()
app.include_router(google_router) 
app.include_router(history_router, prefix="/api", tags=["history"])
app.include_router(password_reset_router, prefix="/auth", tags=["auth"])
app.include_router(account_router, prefix="/auth", tags=["auth"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


app.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"]
)
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"]
)
app.include_router(classify_router, prefix="/api", tags=["classification"])
app.include_router(history_router, prefix="/api", tags=["history"])
app.include_router(password_reset_router, prefix="/auth", tags=["auth"])


@app.get("/")
def read_root():
    return {"message": "KapeCheck backend is running"}


@app.get("/protected")
def protected_route(user: User = Depends(current_active_user)):
    return {"message": f"Hello, {user.email}! You are authenticated."}