from fastapi import Depends
import uuid
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import AuthenticationBackend, BearerTransport, JWTStrategy
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from fastapi_users.exceptions import InvalidPasswordException
from fastapi_users.manager import BaseUserManager, UUIDIDMixin
from database import get_async_session
from models import User

import os
from dotenv import load_dotenv

load_dotenv()
SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    raise RuntimeError("SECRET_KEY is missing. Add it to backend/.env (see .env.example).")

async def get_user_db(session=Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)

class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    async def validate_password(self, password: str, user) -> None:
        """Password rule: at least 8 characters, one uppercase letter, one number.
        Runs on sign-up and on password reset. Login never calls it, so
        existing accounts with older passwords can still log in."""
        if len(password) < 8:
            raise InvalidPasswordException(
                reason="Password must be at least 8 characters."
            )
        if not any(c.isupper() for c in password):
            raise InvalidPasswordException(
                reason="Password must contain at least one uppercase letter."
            )
        if not any(c.isdigit() for c in password):
            raise InvalidPasswordException(
                reason="Password must contain at least one number."
            )

async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)

bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")

def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
name="jwt",
transport=bearer_transport,
get_strategy=get_jwt_strategy,
)

fastapi_users = FastAPIUsers[User, uuid.UUID](get_user_manager, [auth_backend])

current_active_user = fastapi_users.current_user(active=True)